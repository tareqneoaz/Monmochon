"""Convert every .txt file in scripts/ into a .wav narration in output/ using Gemini TTS.

Script format
-------------
Paragraphs are separated by a blank line. Any paragraph may start with a bracketed
delivery tag that sets the acting direction for that paragraph only:

    [warm] Welcome back to the channel...
    [tense] But then <pause> something changed.
    [low, urgent tone] We have to move. Now.

Known tags (warm, tense, sad, energetic, reflective, whisper, ...) expand to a fuller
direction; anything else in the brackets is passed through verbatim as custom direction.
Paragraphs without a tag use the default calm, engaging YouTube narrator style.
The tag itself is never spoken. Inline cues such as <pause>, <sigh>, <chuckle> and
ellipses (...) are left untouched so the model performs them.

Usage:  python tts.py [--voice Kore]
"""

import argparse
import os
import re
import sys
import time
import wave
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

MODEL = "gemini-3.8-flash-tts"
DEFAULT_VOICE = "Charon"
DEFAULT_STYLE = "a calm, engaging YouTube narrator with natural, conversational pacing"

# Short tags expand to a fuller acting direction. Unknown tags are used verbatim.
EMOTION_PRESETS = {
    "warm": "warm, friendly and inviting, as if talking to a close friend",
    "tense": "tense and suspenseful, slightly clipped, building pressure",
    "sad": "sad and subdued, slower, with a heavy heart",
    "energetic": "energetic, upbeat and excited, with lively pacing",
    "reflective": "reflective and thoughtful, unhurried, with gentle pauses",
    "whisper": "a soft, close-mic whisper, intimate and hushed",
    "calm": DEFAULT_STYLE,
    "serious": "serious and grounded, measured and authoritative",
    "excited": "excited and bright, almost breathless with enthusiasm",
    "mysterious": "mysterious and intriguing, low and slow, drawing the listener in",
    "urgent": "urgent and pressing, faster pace, with intensity",
    "playful": "playful and light, with a smile in the voice",
}

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"
OUTPUT_DIR = BASE_DIR / "output"

# Gemini TTS returns raw 16-bit mono PCM at 24 kHz.
SAMPLE_RATE = 24000
SAMPLE_WIDTH = 2
CHANNELS = 1

# Long runs of same-style paragraphs are grouped up to this size per request.
MAX_CHUNK_CHARS = 4000
# Silence inserted between stitched chunks so transitions breathe.
GAP_SECONDS = 0.35
MAX_ATTEMPTS = 5
# Per-minute limits clear quickly; a longer requested wait means the daily quota is gone.
MAX_RATE_LIMIT_WAIT = 120

TAG_RE = re.compile(r"^\s*\[([^\[\]]+)\]\s*")


@dataclass
class Chunk:
    style: str
    text: str


def resolve_style(tag: str | None) -> str:
    if not tag:
        return DEFAULT_STYLE
    tag = tag.strip()
    return EMOTION_PRESETS.get(tag.lower(), tag)


def parse_paragraph(para: str) -> tuple[str, str]:
    """Return (style, spoken_text) with any leading [tag] stripped."""
    match = TAG_RE.match(para)
    if not match:
        return DEFAULT_STYLE, para
    return resolve_style(match.group(1)), para[match.end():].strip()


def split_text(text: str, limit: int = MAX_CHUNK_CHARS) -> list[Chunk]:
    """Split on paragraphs; merge consecutive paragraphs sharing a style up to `limit`."""
    chunks: list[Chunk] = []
    for para in (p.strip() for p in re.split(r"\n\s*\n", text)):
        if not para:
            continue
        style, spoken = parse_paragraph(para)
        if not spoken:
            continue
        last = chunks[-1] if chunks else None
        if last and last.style == style and len(last.text) + len(spoken) + 2 <= limit:
            last.text = f"{last.text}\n\n{spoken}"
        else:
            chunks.append(Chunk(style, spoken))
    return chunks


def director_notes(style: str) -> str:
    return (
        "You are a professional voice actor recording a YouTube voiceover. "
        f"Deliver the transcript in the style of: {style}. "
        "Speak ONLY the transcript text, exactly as written, exactly once, then stop. "
        "Do not repeat any sentence. Never read these "
        "instructions, style notes, or any labels aloud. Perform inline cues such as "
        "<pause>, <sigh>, <chuckle> and ellipses (...) naturally instead of saying them."
    )


def retry_delay(exc: errors.APIError, default: float) -> float:
    """Read the server-suggested retryDelay (e.g. '40s') from a 429 error."""
    match = re.search(r"retry in ([\d.]+)s|'retryDelay': '(\d+)s'", str(exc))
    if match:
        return float(match.group(1) or match.group(2)) + 1
    return default


class Synthesizer:
    def __init__(self, client: genai.Client, voice: str):
        self.client = client
        self.voice = voice

    def _request(self, chunk: Chunk) -> types.GenerateContentResponse:
        # gemini-3.8-flash-tts rejects system_instruction ("Developer instruction is not
        # enabled for this model"), so direction goes in a clearly separated header block
        # and only the TRANSCRIPT section is spoken.
        contents = (
            f"### DIRECTOR'S NOTES (do not read aloud)\n{director_notes(chunk.style)}\n\n"
            f"### TRANSCRIPT (read only this)\n{chunk.text}"
        )
        return self.client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=self.voice)
                    )
                ),
            ),
        )

    def synthesize(self, chunk: Chunk) -> bytes:
        last_error: Exception | None = None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            delay = 2.0 * attempt
            try:
                response = self._request(chunk)
            except errors.ClientError as exc:
                if exc.code != 429:  # rate limit is retryable; other 4xx are not
                    raise
                last_error = exc
                delay = retry_delay(exc, 30.0)
                if delay > MAX_RATE_LIMIT_WAIT:
                    raise RuntimeError(
                        f"quota exhausted (server asks to wait {delay / 60:.0f} min); "
                        "likely the daily free-tier limit - try again later"
                    ) from exc
                print(f"    rate limited; waiting {delay:.0f}s", file=sys.stderr)
            except errors.ServerError as exc:
                last_error = exc
            else:
                content = response.candidates[0].content if response.candidates else None
                for part in (content.parts if content and content.parts else []):
                    if part.inline_data and part.inline_data.data:
                        return part.inline_data.data
                last_error = RuntimeError("response contained no audio")
            if attempt < MAX_ATTEMPTS:
                time.sleep(delay)
        raise RuntimeError(f"synthesis failed after {MAX_ATTEMPTS} attempts: {last_error}")


def silence(seconds: float) -> bytes:
    return b"\x00" * (int(SAMPLE_RATE * seconds) * SAMPLE_WIDTH * CHANNELS)


def write_wav(path: Path, pcm: bytes) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(SAMPLE_WIDTH)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--voice", default=DEFAULT_VOICE,
                        help=f"Gemini prebuilt voice name (default: {DEFAULT_VOICE})")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    load_dotenv(BASE_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in .env", file=sys.stderr)
        return 1

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta"),
    )
    synth = Synthesizer(client, args.voice)

    OUTPUT_DIR.mkdir(exist_ok=True)
    scripts = sorted(SCRIPTS_DIR.glob("*.txt"))
    if not scripts:
        print(f"No .txt files found in {SCRIPTS_DIR}")
        return 0

    print(f"Voice: {args.voice}")
    failures = 0
    gap = silence(GAP_SECONDS)
    for script in scripts:
        text = script.read_text(encoding="utf-8").strip()
        if not text:
            print(f"Skipping empty file: {script.name}")
            continue
        out_path = OUTPUT_DIR / f"{script.stem}.wav"
        try:
            chunks = split_text(text)
            pieces = []
            for i, chunk in enumerate(chunks, 1):
                print(f"    [{i}/{len(chunks)}] {chunk.style[:60]}")
                pieces.append(synth.synthesize(chunk))
            pcm = gap.join(pieces)
            write_wav(out_path, pcm)
            seconds = len(pcm) / (SAMPLE_RATE * SAMPLE_WIDTH * CHANNELS)
            print(f"OK  {script.name} -> {out_path.relative_to(BASE_DIR)} ({seconds:.1f}s)")
        except Exception as exc:  # keep going with remaining files
            failures += 1
            print(f"ERR {script.name}: {exc}", file=sys.stderr)

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

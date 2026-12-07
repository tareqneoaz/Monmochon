# নিখুঁত পাপ — finished video

| File | What it is |
|---|---|
| `story_1080p.mp4` | The film with burned-in Bengali captions. 1920×1080, 30 fps, H.264 High (CRF 15, preset slow), yuv420p, bt709, AAC 256 kb/s 48 kHz, `+faststart`. |
| `story_1080p_nocaptions.mp4` | The same film without captions (for re-captioning or other languages). |
| `captions.srt` | The caption timings as SubRip, for platforms that take a separate caption file. |
| `thumbnail_1.jpg`, `thumbnail_2.jpg` | 1280×720 thumbnails: the hook letter (S001) and the closing street lamps (S339). |
| `credits.txt` | Font, software and source credits. |
| `story_1080p_report.json` | Measured resolution, duration, A/V difference, size and render time. |

The video files are not in git (too large); everything needed to rebuild them is.

## How it is built

```
input/script.txt + final/nikhut_paap_final_v3.wav        (never modified)
  -> video/captions/captions.json                       captions (word timing, moods, emphasis)
  -> video/shot_list.json                               342 shots, one per story beat
  -> tools/render_layers.py   -> layers/<shot>/          lit 16-bit layers per shot (cached)
  -> tools/build_video.py     -> build/picture/*.mov     ProRes 422 LT captionless picture (cached per segment)
                              -> final/*.mp4             captions strip + audio, x264
```

Rebuild everything (only what changed is re-rendered):

```
python tools/render_layers.py --jobs 4
python tools/build_video.py --jobs 4
python tools/thumbnails.py
```

## Revisions (step 10)

Change only `shot_list.json`, `style_bible.md` or `captions/captions.json`, bump the version
(`meta.version`: v1, v2, …) and run the two commands above. A shot is re-rendered only when its entry
changed; a picture segment only when one of its shots or the compositor changed; a caption clip only
when its caption changed.

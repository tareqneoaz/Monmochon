#!/bin/bash
# Join render_cache segments and mux the -15 LUFS mix; pad audio with silence to the video length (end hold).
set -e
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D"
ls render_cache/seg_*.mp4 | sort | sed "s|^|file '$D/|;s|$|'|" > render_cache/list.txt
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i render_cache/list.txt -i final_audio_-15LUFS.wav \
  -map 0:v -map 1:a -c:v copy -af apad -c:a aac -b:a 192k -shortest -movflags +faststart video.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4

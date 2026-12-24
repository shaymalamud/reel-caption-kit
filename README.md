# reel-caption-kit

Turn a short script into timed captions for reels, shorts and TikToks —
SRT, WebVTT, or ASS with big burned-in style. English and Hebrew.
No dependencies, Python 3.10+.

Captions are timed by reading speed (words per minute), so you get a
solid first draft you can nudge in any editor instead of timing by hand.

## Quick start

```bash
pip install .
reel-caption-kit examples/script-en.txt -o captions.srt
reel-caption-kit examples/script-he.txt -f ass -o captions.ass
echo "Hello world. Captions in seconds!" | reel-caption-kit -
```

Options: `--wpm 150` (reading speed), `--max-chars 42` (line length),
`-f srt|vtt|ass`.

## Python API

```python
from reel_caption_kit import make_cues, to_srt

cues = make_cues("Hello world. This is timed automatically.", wpm=150)
print(to_srt(cues))
```

## Burn captions into a vertical video (ffmpeg)

```bash
ffmpeg -i reel.mp4 -vf "ass=captions.ass" -c:a copy reel-captioned.mp4
```

## עברית

כלי קטן שהופך תסריט קצר לכתוביות מתוזמנות לרילסים: SRT, ‏VTT או ASS
עם סגנון גדול לצריבה. התזמון לפי מהירות קריאה, עובד בעברית ובאנגלית,
בלי תלויות חיצוניות.

```bash
reel-caption-kit examples/script-he.txt -o captions.srt
```

## Contributing

Issues and PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT

"""Core caption timing and rendering. Standard library only."""
from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass


@dataclass(frozen=True)
class Cue:
    start: float  # seconds
    end: float
    text: str


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?…])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _chunks(sentence: str, max_chars: int) -> list[str]:
    if len(sentence) <= max_chars:
        return [sentence]
    return textwrap.wrap(sentence, width=max_chars, break_long_words=False,
                         break_on_hyphens=False) or [sentence]


def make_cues(text: str, *, wpm: float = 150.0, max_chars: int = 42,
              min_seconds: float = 1.2, gap: float = 0.08) -> list[Cue]:
    """Estimate cue timings from reading speed (words per minute).

    Works for Hebrew and English; timing is an estimate you can nudge in
    any editor. Each cue holds at most ``max_chars`` characters.
    """
    if wpm <= 0:
        raise ValueError("wpm must be positive")
    cues: list[Cue] = []
    t = 0.0
    for sentence in _sentences(text):
        for chunk in _chunks(sentence, max_chars):
            words = max(1, len(chunk.split()))
            dur = max(min_seconds, words / wpm * 60.0)
            cues.append(Cue(round(t, 3), round(t + dur, 3), chunk))
            t += dur + gap
    return cues


def _ts(seconds: float, sep: str) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def to_srt(cues: list[Cue]) -> str:
    blocks = [f"{i}\n{_ts(c.start, ',')} --> {_ts(c.end, ',')}\n{c.text}"
              for i, c in enumerate(cues, 1)]
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def to_vtt(cues: list[Cue]) -> str:
    blocks = [f"{_ts(c.start, '.')} --> {_ts(c.end, '.')}\n{c.text}" for c in cues]
    return "WEBVTT\n\n" + "\n\n".join(blocks) + ("\n" if blocks else "")


def to_ass(cues: list[Cue], *, font_size: int = 64) -> str:
    """ASS with big burned-in style captions, good for vertical reels."""
    def ats(sec: float) -> str:
        cs = int(round(sec * 100))
        h, cs = divmod(cs, 360_000)
        m, cs = divmod(cs, 6_000)
        s, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, "
        "BorderStyle, Outline, Alignment, MarginV\n"
        f"Style: Default,Arial,{font_size},&H00FFFFFF,&H00000000,1,4,2,220\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Text\n"
    )
    lines = [f"Dialogue: 0,{ats(c.start)},{ats(c.end)},Default,"
             + c.text.replace("\n", r"\N") for c in cues]
    return header + "\n".join(lines) + "\n"

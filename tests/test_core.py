import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from reel_caption_kit import make_cues, to_ass, to_srt, to_vtt
from reel_caption_kit.cli import main


class TestCues(unittest.TestCase):
    def test_english_sentences(self):
        cues = make_cues("Hello world. This is a test!")
        self.assertEqual(len(cues), 2)
        self.assertLess(cues[0].start, cues[0].end)
        self.assertGreaterEqual(cues[1].start, cues[0].end)

    def test_hebrew(self):
        cues = make_cues("שלום עולם. זה מבחן כתוביות בעברית!")
        self.assertEqual(len(cues), 2)
        self.assertIn("שלום", to_srt(cues))

    def test_max_chars(self):
        cues = make_cues("word " * 40, max_chars=20)
        self.assertTrue(all(len(c.text) <= 20 for c in cues))

    def test_empty(self):
        self.assertEqual(make_cues("  "), [])
        self.assertEqual(to_srt([]), "")

    def test_formats(self):
        cues = make_cues("One line here.")
        self.assertIn("00:00:00,000 -->", to_srt(cues))
        self.assertTrue(to_vtt(cues).startswith("WEBVTT"))
        self.assertIn("Dialogue: 0,", to_ass(cues))

    def test_bad_wpm(self):
        with self.assertRaises(ValueError):
            make_cues("hi", wpm=0)

    def test_cli_stdin(self):
        import io
        from unittest.mock import patch
        with patch("sys.stdin", io.StringIO("Hello there.")), \
             patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(main(["-"]), 0)
        self.assertIn("Hello there.", out.getvalue())


if __name__ == "__main__":
    unittest.main()

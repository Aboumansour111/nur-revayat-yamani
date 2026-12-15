#!/usr/bin/env python3
"""Unit tests for tools/extract_burhan_virtues.py (stdlib only, no network).

Usage: python3 tools/test_extract_virtues.py   (exit code 0 = passed)
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_burhan_virtues as ev  # noqa: E402


def parse(lines):
    return ev.parse_section(ev.body_lines(lines), 0)


class ParseSection(unittest.TestCase):
    def test_page_break_footnotes_and_refs(self):
        items = parse([
            "8883/ 1- ابن بابويه: بإسناده عن أبي بصير، قال: «إن لكل شي‏ء قلبا، فمن قرأها قبل أن يمسي‏ «1» كان في",
            "1- ثواب الأعمال: 110.",
            "______________________________",
            "(1) في المصدر: يمشي.",
            "البرهان في تفسير القرآن، ج‏4، ص: 562",
            "نهاره من المحفوظين».",
            "8884/ 2- و",
            "عنه، قال: حدثني محمد بن الحسن، عن جابر الجعفي، 2- ثواب الأعمال: 111.",
            "عن أبي جعفر (عليه السلام) قال: «من قرأ سورة يس في عمره مرة».",
            "قوله تعالى:",
            "8889/ 1- سعد بن عبد الله، عن إبراهيم بن هاشم.",
        ])
        self.assertEqual([i["num_global"] for i in items], [8883, 8884])
        a, b = items
        self.assertEqual(a["marker"], "8883/ 1-")
        self.assertEqual(a["text"], "ابن بابويه: بإسناده عن أبي بصير، قال: «إن لكل شيء قلبا، "
                                    "فمن قرأها قبل أن يمسي كان في نهاره من المحفوظين».")
        self.assertEqual(a["ref"], "ثواب الأعمال: 110.")
        self.assertEqual(b["ref"], "ثواب الأعمال: 111.")
        self.assertTrue(b["text"].startswith("و عنه، قال:"))
        self.assertIn("جابر الجعفي، عن أبي جعفر", b["text"])   # page-broken sentence re-joined
        self.assertNotIn("ثواب الأعمال", b["text"])

    def test_stops_when_local_numbering_restarts(self):
        items = parse([
            "2062/ 1- العياشي: عن زر بن حبيش، قال: «من قرأ سورة النساء في كل جمعة».",
            "2063/ 1- عن الشيباني في (نهج البيان): سئل الصادق.",
        ])
        self.assertEqual(len(items), 1)

    def test_stops_at_verse_heading(self):
        items = parse([
            "5668/ 4- وقال الصادق (عليه السلام): «من كتبها».",
            "قوله تعالي:",
            "الر كِتابٌ أَنْزَلْناهُ [1]",
        ])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["text"], "وقال الصادق (عليه السلام): «من كتبها».")

    def test_inline_toc_page_header(self):
        lines = ev.body_lines(["… فإن الله يكفيه البرهان في تفسير القرآن ج5 391 فضلها", "شره»."])
        self.assertEqual(lines, ["… فإن الله يكفيه", None, "شره»."])


if __name__ == "__main__":
    unittest.main()

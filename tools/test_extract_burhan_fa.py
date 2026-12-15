#!/usr/bin/env python3
"""Checks tools/data/burhan_fa.json (output of extract_burhan_fa.py)."""
import json, os, re, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "burhan_fa.json")
d = json.load(open(p, encoding="utf-8"))
rows = d["rows"]
assert d["source"]["url"].startswith("https://www.ghaemiyeh.com/"), "source credit missing"
assert rows, "no rows"
seen = set()
for r in rows:
    k = (r["surah"], r["block_index"], r["num_global"], r["num_local"], r.get("pos"))
    assert k not in seen, f"duplicate {k}"
    seen.add(k)
    t = r["text"]
    assert t and t == t.strip(), k
    assert not re.search(r"<[^>]+>", t), f"html left {k}"
    assert not re.search(r"\(\s*\d+\s*\)", t), f"footnote mark left {k}"
    assert not re.match(r"^\s*\d+\s*\)\s*\[", t), f"footnote line {k}"
# al-Fatiha: every Arabic narration has its translation (checked by hand: 51/51)
assert d["stats"]["1"]["aligned"] == d["stats"]["1"]["arabic"] == 51, d["stats"]["1"]
f1 = [r for r in rows if r["surah"] == 1]
assert f1[0]["num_global"] == 256 and f1[0]["text"].startswith("علی بن ابراهیم بن هاشم"), f1[0]["text"][:40]
assert f1[12]["num_global"] == 268 and f1[12]["text"].startswith("محمد بن یعقوب"), f1[12]["text"][:40]
# volumes 2-9: positional alignment for blocks without numbers (surah 4 on)
assert len(rows) >= 3900, len(rows)
assert {r["surah"] for r in rows} >= set(range(1, 10)), "volumes 2-3 surahs missing"
assert all(1 <= r["surah"] <= 114 for r in rows)
assert all(r["num_global"] is not None or r["num_local"] >= 1 for r in rows)
# vol 9 fix (2026-12-14): sub-chapter titles not glued to a narration; checked by hand:
# surah 97 narr. 1-15 (Arabic data stops at 15 of 32) and surah 98 (one «11-» line)
assert not any(r["surah"] >= 88 and re.search(r"فصلی (?:در|درباره) ", r["text"]) for r in rows)
assert d["stats"]["97"]["aligned"] == 15 and d["stats"]["98"]["aligned"] == 25, (d["stats"]["97"], d["stats"]["98"])
s114 = {r["num_local"]: r["text"] for r in rows if r["surah"] == 114}
assert s114[5].startswith("محمّد بن یعقوب، از محمّد بن یحیی") and "داود بن فرقد" in s114[5], s114.get(5, "")[:60]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_burhan_fa as E  # noqa: E402
assert E.NUM_PAREN.match("11- ابن فارسی در روضة الواعظین") and not E.NUM_PAREN.match("1) [1] - امالی")
assert E.SUB_CHAPTER.match("فصلی درباره حسد و معنای آن")
# V2 additive parse (docs/review/burhan_parser_diag/): footnotes «n) n- …», «1(» run start
assert E.V2_FOOT_LINE.match("3) 3- تفسیر عیاشی، ج 1") and E.V2_FOOT_LINE.match("2) 2ـ اختصاص ص 274.")
assert not E.V2_FOOT_LINE.match("2) شیبانی در نهج‌البیان")
assert E.V2_NUM1_PAREN.match("1(  محمد بن عباس از حسین بن عامر")
# a block with some numbers: «g/ [l]-» fixes the numbers around it (4:1, 2080/[4] and 2087/[11])
it = lambda g=None, l=None: {"num_global": g, "num_local": l}
mixed = [it() for _ in range(17)] + [it(2080, 4)] + [it() for _ in range(6)] + [it(2087, 11)]
assert E.infer_mixed(mixed) == list(range(1, 15)) + list(range(1, 12))
assert E.infer_mixed([it(), it(10, 2), it(12, 3)]) is None  # global numbers disagree
assert E.infer_mixed([it(10, 1), it(), it(12, 4)]) is None  # «[1]», ?, «[4]»: numbers contradict
assert E.infer_mixed([it(), it(), it(10, 2)]) == [1, 1, 2]  # a 1-narration heading, then «[1]», «[2]»
# old rows keep their keys; V2 rows with «pos» point only at unnumbered narrations
pos_rows = [r for r in rows if "pos" in r]
assert pos_rows and all(r["num_global"] is None for r in pos_rows)
print("burhan_fa ok:", len(rows), "rows;", json.dumps(d["stats"], ensure_ascii=False))

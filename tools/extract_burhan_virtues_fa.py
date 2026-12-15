#!/usr/bin/env python3
"""Persian translation of al-Burhan's «فضلها» (virtues of each surah) from the
Ghaemiyeh HTML of ترجمه تفسیر روایی البرهان (vols 2–9), section
«فضیلت و ثواب قرائت سوره X», attached to the Arabic rows of
tools/data/burhan_virtues.json.

Text policy: word for word. Only removed: HTML, page-footnote lines «n) …»,
footnote marks «(n)», the site line, and page breaks (a paragraph cut by a page
break is joined back with one space). Nothing is translated or generated.

Alignment (no guessing): the translation prints one paragraph per narration,
often numbered. A surah is used only when its section has exactly as many
paragraphs as the Arabic «فضلها» has narrations (paragraph k = narration k),
or (2026-12-14) when its numbered paragraphs are exactly 1..k, or when the only
extra paragraph is a leading cross-reference note; see narration_paras().
Every other surah is written to the log. build_db.py then runs a content check
per row (names/quoted words shared with its own narration at least as much as
with any other narration of the same surah).

Usage:
  python3 tools/extract_burhan_virtues_fa.py --html V2.html … --html V9.html \
      --out tools/data/burhan_virtues_fa.json
Standard library only.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_db  # noqa: E402
import extract_burhan_fa as burhan  # noqa: E402

# «فضلیت» is a misprint of «فضیلت» in the headings of vols 5, 6 and 8 (surahs 15, 18,
# 19, 22, 23, 25, 26, 42); before 2026-12-14 those sections were not found.
FADL = re.compile(r"^(?:فضیلت|فضلیت)\s+و\s+ثواب\s+قرائت\s+سوره\s+(.+?)\s*$")
# numbered paragraph «n. …», «n) …» or «n- …» (footnote lines «n) [n] …» are removed before)
PARA_NUM = re.compile(r"^\s*(\d+)\s*[.)\-\u2013]\s*(?!\[)\S")
# a short editor's cross-reference instead of narrations («پیشتر در سوره فلق آمد.»)
XREF_NOTE = re.compile(r"(?:ذکر شد|ذکر گردید|بیان شد|مذکور افتاد|آمد|گذشت)\.?$")
SENT_END = tuple(".!?؟:»)]…")
ALIASES = {"محمد صلی الله علیه و اله و سلم": 47}


def fadl_surah(line):
    m = FADL.match(line.replace("\xa0", " "))
    if not m or "....." in line:
        return None
    name = re.sub(r"\s+و\s+فضیلت\s+آیه.*$", "", m.group(1)).strip()  # «حمد و فضیلت آیه بسم الله…»
    if burhan.norm_name(name) in ALIASES:
        return ALIASES[burhan.norm_name(name)]
    return burhan.surah_number(name, build_db.NAMES_FA)


def sections(lines, log):
    out = {}
    i = 0
    while i < len(lines):
        s = fadl_surah(lines[i])
        if s is None:
            if FADL.match(lines[i].replace("\xa0", " ")) and "....." not in lines[i]:
                log.append(f"fa: unknown virtues heading «{lines[i][:60]}»")
            i += 1
            continue
        paras, j, brk = [], i + 1, False
        while j < len(lines) and not burhan.TAFSIR_HEAD.match(lines[j]) and not FADL.match(lines[j].replace("\xa0", " ")):
            x = lines[j]
            if burhan.FOOT_LINE.match(x) or x == "ghaemiyeh.com":
                brk = True
            elif brk and paras and not paras[-1].endswith(SENT_END):
                paras[-1] += " " + x
                brk = False
            else:
                paras.append(x)
                brk = False
            j += 1
        paras = [re.sub(r"[ \t]{2,}", " ", burhan.FOOT_REF.sub("", p)).strip() for p in paras]
        paras = [p for p in paras if p]
        if paras:
            out.setdefault(s, []).append(paras)
        i = j
    return out


def narration_paras(paras, k):
    """Persian paragraphs → one text per Arabic narration, or (None, "") when
    that cannot be done without guessing.
      * same count: paragraph i = narration i (the original rule);
      * the paragraphs carry numbers 1..k exactly (k = Arabic count), in order:
        every unnumbered paragraph after number n is the continuation of
        narration n (a narration printed in several paragraphs) and is joined
        with one space; unnumbered paragraphs before «1» are editor's notes and
        are not used;
      * no numbers, one paragraph more, and the first one is a short
        cross-reference note («پیشتر در سوره فلق آمد.»): the note is not used."""
    if len(paras) == k:
        return paras, ""
    nums = [PARA_NUM.match(p) for p in paras]
    seq = [int(m.group(1)) for m in nums if m]
    if seq == list(range(1, k + 1)):
        out = []
        for p, m in zip(paras, nums):
            if m:
                out.append(p)
            elif out:
                out[-1] += " " + p
        return out, "numbered 1..%d, continuations joined" % k
    if not seq and len(paras) == k + 1 and len(paras[0]) < 80 and XREF_NOTE.search(paras[0]):
        return paras[1:], "leading cross-reference note left out"
    return None, ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", action="append", required=True)
    ap.add_argument("--virtues", default=build_db.VIRTUES_JSON)
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", default=None)
    a = ap.parse_args(argv)
    vj = json.load(open(a.virtues, encoding="utf-8"))["surahs"]
    log, secs = [], {}
    for h in a.html:
        for s, v in sections(burhan.html_to_lines(h), log).items():
            secs.setdefault(s, []).extend(v)
    rows = []
    for s in range(1, 115):
        items = vj.get(str(s), {}).get("items", [])
        got = secs.get(s, [])
        if not items:
            continue
        if len(got) != 1:
            log.append(f"{s}: {len(got)} virtues sections in the translation; left out")
            continue
        paras, how = narration_paras(got[0], len(items))
        if paras is None:
            log.append(f"{s}: {len(got[0])} Persian paragraphs vs {len(items)} Arabic narrations; left out")
            continue
        if how:
            log.append(f"{s}: {len(got[0])} Persian paragraphs → {len(items)} narrations ({how})")
        for k, (it, p) in enumerate(zip(items, paras)):
            rows.append({"surah": s, "seq": k, "num_global": it.get("num_global"), "text": p})
    doc = {"source": "ترجمه تفسیر روایی البرهان (ناظمیان، گنجیان، خورشا)، بخش «فضیلت و ثواب قرائت سوره…»؛ "
                     "کتابخانه دیجیتال قائمیه (ghaemiyeh.com)", "rows": rows}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=0)
    with open(a.log or os.path.splitext(a.out)[0] + "_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
    print("rows", len(rows), "surahs", len({r["surah"] for r in rows}), "log", len(log))


if __name__ == "__main__":
    main()

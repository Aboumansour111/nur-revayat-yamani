#!/usr/bin/env python3
"""Extract the Persian translation of al-Burhan (ترجمه تفسیر روایی البرهان,
tr. Reza Nazemian, Ali Ganjian, Sadegh Khorsha; Ketab-e Sobh / Nahad-e
Ketabkhaneha-ye Omumi, 1388-1389) from the Ghaemiyeh HTML export and align
each Persian narration with an Arabic narration of ar.burhan (ThaqalaynTafsirData).

Text policy: the translation is copied word for word. Only removed: HTML,
page-footnote lines « n) [n] - …» (translator/editor references), the
footnote reference marks «(n)» (ASCII digits) inside the text, and page
breaks (a narration cut by a page break is joined back with one space).
Nothing is translated, summarised or generated.

Alignment (no guessing):
  * The translation numbers narrations from 1 under every verse heading,
    exactly like the local number «[n]» of the Arabic marker «268/ [1]-».
  * Both sides are cut into runs (a run starts where the number goes back to 1).
  * Runs are aligned per surah with difflib on their sequence of lengths;
    a matched run is kept only when both sides are numbered 1..k (same k). A run is also rejected when the
    known transmitter names at the start of its narrations disagree.
  * Everything not matched is written to the log (tools/data/burhan_fa_log.txt).

Usage:
  python3 tools/extract_burhan_fa.py --html V2.html [--html V3.html ...] \
      --burhan-cache tools/.cache/ar.burhan --out tools/data/burhan_fa.json
Volume HTML: https://www.ghaemiyeh.com/show-book/502512 (vol 2) … «نسخه دیجیتالی HTML».
Standard library only.
"""
import argparse
import difflib
import html as htmlmod
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_db  # noqa: E402  (block_paragraphs, split_numbered, split_inline_heading, is_heading)

# Persian surah titles used in the translation → surah number.
FA_ALIASES = {"حمد": 1, "فاتحه": 1, "فاتحة الکتاب": 1,
              "محمد صلی الله علیه و آله و سلم": 47, "رحمن": 55, "انشراح": 94, "زلزال": 99}

NUM_LINE = re.compile(r"^\s*(\d+)\s*\.\s+(.*)$")
# vol 9: the first narration under a verse heading is often written «1) …» (not «1. …»);
# a page footnote is always «n) [n] - …», so «1)» followed by text (not «[») is narration 1.
NUM1_PAREN = re.compile(r"^\s*1\s*\)\s+(?!\[)(\S.*)$")
# vol 9, from about surah 88 on, EVERY narration is written «n) …» (sometimes «n( …»).
# Footnotes stay «n) [n] - …» (FOOT_LINE, checked first), so «n)»/«n(» + text = narration n.
# Applied only from surah 88 (al-Ghashiya) on: earlier volumes keep their checked output
# (allowing it everywhere moved some already-verified rows, so it was not done).
PAREN_FROM_SURAH = 88
# 2026-12-14 (after e997110): surahs 21 and 37-39 (vols 5-6) are numbered «n)» too, so the
# «n.»-only parser merged most of their narrations into one item. For these surahs the
# «n)» parse runs IN ADDITION to the old one and only adds rows (merge_paren_rows):
# every earlier row stays byte for byte and in order, except an earlier row whose text
# the new parse shows to be the narration followed by further, swallowed narrations
# (new text = a strict prefix of the old text): that row is cut to its own narration.
PAREN_SURAHS = (21, 37, 38, 39)
# Surah 98 also has one «11- …» (dash) in the middle of a «n)» run: same rule.
NUM_PAREN = re.compile(r"^\s*(\d+)\s*[)(\-\u2013]\s+(?!\[)(\S.*)$")
# vol 9 ends with «فصل‌های پایانی کتاب» (closing chapters, not commentary on any surah):
# before this fix those narrations were attached to surah 114.
BOOK_END = re.compile(r"^فصل[\u200c\u00ad ]?های پایانی کتاب")
# vol 9 sub-chapter titles inside a surah (113: «فصلی درباره حسد و معنای آن»,
# 114: «فصلی در این که معوّذتان از قرآن هستند»): they were glued to the narration before.
SUB_CHAPTER = re.compile(r"^فصلی\s+(?:در|درباره)\s")
FOOT_LINE = re.compile(r"^\s*\d+\s*\)\s*\[\s*\d+\s*\]")
# --- additive second parse (2026-12-14, after b749f6d; docs/review/burhan_parser_diag/) ----
# The «n.» parser above loses narrations in three recurring shapes, seen most in surahs
# 2, 3, 4, 6, 18, 20, 21, 25, 26, 40 (vols 2-7):
#   * a narration numbered «n)» / «n(» inside a «n.» run (e.g. 4: «1. …», «2) شیبانی …», «3. …»):
#     only surah 88 on and PAREN_SURAHS accepted it, elsewhere it was glued to narration n-1;
#   * a run that starts «1(» (surah 18: «1(  محمد بن عباس …»): only «1)» started a run;
#   * a page footnote written «n) n- …» / «n) nـ …» (no «[n]»; e.g. 2: «3) 3- تفسیر عیاشی…»).
# And on the Arabic side ThaqalaynTafsirData has blocks with only SOME numbers (surahs 3, 4,
# 6: «2080/ [4]-» and «2087/ [11]-» among 23 «- …» narrations in 4:1): such a block was not
# numbered by position, so its unnumbered narrations were never aligned (see infer_mixed).
# The second parse (V2) runs in ADDITION to the old one and only adds rows (merge_v2_rows):
# every earlier row stays byte for byte and in the same order; a new row is appended after
# the old rows of its surah only for a narration no old row covers and with a Persian text
# no old row uses. build_db's content check judges every row as before.
V2_FOOT_LINE = re.compile(r"^\s*\d+\s*[)(]\s*\d+\s*[-\u0640\u2013]")
V2_NUM1_PAREN = re.compile(r"^\s*1\s*[)(]\s+(?!\[)(\S.*)$")
FOOT_REF = re.compile(r"\(\s*\d+\s*\)")
TAFSIR_HEAD = re.compile(r"^تفسیر\s+سوره(?:\s+های)?\s+(.+?)\s*$")
# «فضلیت» is a printing typo for «فضیلت» in vols 5, 6 and 8 (surahs 15, 18, 19, 22, 23, 25, 26, 42);
# recognised with the owner's approval (2026-12-14): +21 rows, no existing row changed.
FADL_HEAD_MAX = 120
FADL_HEAD = re.compile(r"^(?:فضیلت|فضیلت و ثواب|فضلیت)")
ARABIC_MARKS = re.compile(r"[\u064B-\u0652\u0670]")


# Owner's permission 2026-12-14 23:01: these old rows (docs/review/burhan_parser_diag/
# old_rows_swallowing.tsv) end with the next narration's translation or a footnote line
# «n) n- …». Each is replaced by the V2 row of the SAME narration, only if the V2 text is a
# strict prefix of the old text (the swallowed tail is cut, nothing else changes) and the old
# text still has the listed SHA-256 prefix; otherwise the extraction stops.
# Key: (surah, block_index, num_global, num_local, sha16 of the old text). Review:
# docs/review/swallowing_fix/.
SWALLOW_CUTS = {
    (3, 29, 1722, 6, "33e1d2a40746baa1"),  # narration 1530
    (4, 53, None, 7, "c68477d220846a30"),  # narration 2501 (in DB)
    (5, 16, None, 1, "4198f13efed91fb0"),  # narration 2848 (in DB)
    (9, 25, None, 20, "c2683059c63f464d"),  # narration 4485 (in DB)
    (10, 5, 4850, 3, "8f983da7dbd37105"),  # narration 4767
    (17, 46, 6566, 1, "baa9ae9ee4c509f7"),  # narration 6483 (in DB)
    (18, 10, 6697, 1, "6780150e06bcee89"),  # narration 6613 (in DB)
    (18, 10, 6700, 4, "b745a5c6b6db9ab9"),  # narration 6616 (in DB)
    (18, 14, 6724, 18, "8c371657a4e5ba0a"),  # narration 6643
    (18, 15, 6753, 5, "4436ae7d795233a6"),  # narration 6652 (in DB)
    (18, 19, 6813, 2, "32f5e61afd9ca350"),  # narration 6687 (in DB)
    (19, 1, 6847, 12, "284621cae13ced3f"),  # narration 6720
    (20, 25, 7062, 2, "3be0151fb0b0f860"),  # narration 6940 (in DB)
    (20, 26, 7065, 2, "8abf200debd68cce"),  # narration 6944
    (20, 28, 7093, 11, "f566c622c0c9701f"),  # narration 6974
    (26, 1, 7876, 5, "e7ad024c700303cd"),  # narration 7837
    (26, 20, 7967, 2, "9463b1f995e9fa23"),  # narration 7936 (in DB)
    (29, 11, 8310, 8, "2f5d06fffc83cb4b"),  # narration 8289 (in DB)
}


def html_to_lines(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h\d>|</li>", "\n", s)
    t = htmlmod.unescape(re.sub(r"<[^>]+>", "", s))
    return [ln.strip() for ln in t.split("\n") if ln.strip()]


def norm_name(s):
    s = s.replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    return re.sub(r"\s+", " ", ARABIC_MARKS.sub("", s)).strip()


def surah_number(title, names_fa):
    title = norm_name(re.sub(r"\(.*?\)", "", title))
    if title in FA_ALIASES:
        return FA_ALIASES[title]
    for i, n in enumerate(names_fa, 1):
        if norm_name(n) == title:
            return i
    return None


def is_verse_heading(line, nxt):
    if line.startswith("[") and line.endswith("]"):
        return True
    if line == "اشاره":
        return True
    marks = len(ARABIC_MARKS.findall(line))
    if nxt is not None and nxt.startswith("[") and marks >= 3:
        return True
    return False


def abridged_heading(ln, lines, i):
    """An abridged verse heading «…...…» (≥3 Arabic marks) whose next non-footnote line is a verse
    heading. persian_runs does not see it as a heading, so it is glued to the end of the narration
    before it; cut_glued_headings removes it from that tail (owner's permission 2026-12-15 00:00)."""
    if ("..." not in ln and "\u2026" not in ln) or len(ARABIC_MARKS.findall(ln)) < 3:
        return False
    rest = [x for x in lines[i + 1:i + 8] if not FOOT_LINE.match(x)]
    return len(rest) >= 1 and is_verse_heading(rest[0], rest[1] if len(rest) > 1 else None)


def glued_headings(lines):
    """Cleaned texts of the abridged verse headings of one volume."""
    return {clean_fa(ln) for i, ln in enumerate(lines) if abridged_heading(ln, lines, i) and clean_fa(ln)}


def cut_glued_headings(rows, heads, log):
    """Tail pass, after every other pass: a row whose text ends with an abridged verse heading of
    its volume loses that heading (and the space before it). Only shortens rows; order, keys and
    alignment are unchanged."""
    out = []
    for r in rows:
        t = r["text"]
        h = max((h for h in heads if t.endswith(h) and len(t) > len(h)), key=len, default=None)
        if h is None:
            out.append(r)
            continue
        nt = t[:-len(h)].rstrip()
        # 2026-12-15 (owner-approved): the heading's footnote mark «n)» that sat just before it
        # is a page artifact, not narration text (one row: surah 18, global 6691).
        nt = re.sub(r"\s*\d+\s*\)$", "", nt)
        if not nt:
            out.append(r)
            continue
        log.append(f'{r["surah"]}: glued heading cut {r["num_global"]}/{r["num_local"]} ({len(t)} -> {len(nt)} chars)')
        out.append(dict(r, text=nt))
    return out


def persian_runs(lines, names_fa, log, paren=(), v2=False):
    """→ {surah: [run, …]}, run = [{"n": int, "text": str}, …].
    v2: the additive second parse (see V2_FOOT_LINE): «n)» everywhere, «1(» starts a run,
    «n) n- …» footnotes dropped."""
    out = {}
    surah = None
    in_fadl = False
    run, cur = None, None
    body_started = False
    for i, ln in enumerate(lines):
        m = TAFSIR_HEAD.match(ln)
        if m and "....." not in ln:
            num = surah_number(m.group(1), names_fa)
            if num is None:
                log.append(f"fa: unknown surah heading «{ln}»")
                surah = None
            else:
                surah = num
                out.setdefault(surah, [])
            run, cur, in_fadl, body_started = None, None, False, True
            continue
        if not body_started:
            continue
        if ln.startswith("سوره ") and len(ln) < 40 and "....." not in ln:
            # next surah title page; stop attaching continuations
            run, cur = None, None
            continue
        if BOOK_END.match(ln):
            surah, run, cur, body_started = None, None, None, False
            continue
        if FADL_HEAD.match(ln) and len(ln) < FADL_HEAD_MAX and surah is not None and "سوره" not in ln:
            # a virtue heading of a verse inside the commentary (V2: «فضیلت آیة الکرسی», surah 2
            # after 2:255-257), not a surah's virtue section («فضیلت و ثواب قرائت سوره …»): it used
            # to end surah 2 and drop the rest of its narrations; now it only ends the narration
            cur = None
            continue
        if FADL_HEAD.match(ln) and len(ln) < FADL_HEAD_MAX:
            # a heading is a short line; V5 has a body line «فضیلت، همانند یکدیگریم …»
            # (surah 13) that used to end the surah and drop the rest of its narrations
            in_fadl, surah = True, None
            run, cur = None, None
            continue
        if surah is None or FOOT_LINE.match(ln) or ln == "ghaemiyeh.com":
            continue
        if v2 and V2_FOOT_LINE.match(ln):
            continue
        m = NUM_LINE.match(ln)
        m1 = None if m else (V2_NUM1_PAREN if v2 else NUM1_PAREN).match(ln)
        if not m and not m1:
            mp = NUM_PAREN.match(ln)
            if mp and (v2 or surah >= PAREN_FROM_SURAH or surah in paren) and run is not None and int(mp.group(1)) == len(run) + 1:
                # «n)» continues the current run only with the next number (no guessing)
                cur = {"n": int(mp.group(1)), "parts": [mp.group(2)]}
                run.append(cur)
                continue
        if m1:
            run = []
            out[surah].append(run)
            cur = {"n": 1, "parts": [m1.group(1)]}
            run.append(cur)
            continue
        if m:
            n = int(m.group(1))
            if n == 1 or run is None:
                run = []
                out[surah].append(run)
            cur = {"n": n, "parts": [m.group(2)]}
            run.append(cur)
            continue
        if surah >= PAREN_FROM_SURAH and SUB_CHAPTER.match(ln):
            cur = None  # vol 9 sub-chapter title («فصلی درباره حسد …»): not part of a narration
            continue
        nxt = next((x for x in lines[i + 1:i + 6] if not FOOT_LINE.match(x)), None)
        if is_verse_heading(ln, nxt):
            cur = None  # a heading ends the narration; the run continues
            continue
        if cur is not None:
            cur["parts"].append(ln)  # continuation after a page break
    res = {}
    for s, runs in out.items():
        rr = []
        for r in runs:
            rr.append([{"n": it["n"], "text": clean_fa(" ".join(it["parts"]))} for it in r])
        res[s] = rr
    return res


def clean_fa(t):
    t = FOOT_REF.sub("", t)
    return re.sub(r"[ \t]{2,}", " ", t).strip()


def infer_mixed(items):
    """V2 only. Local numbers for a block that has SOME numbered narrations: each numbered
    narration «g/ [l]-» fixes the numbers around it (l-1, l-2 … back to 1, and l+1, l+2 …
    forward up to the next restart); narrations before the first restart are 1..k (a block
    starts at a verse heading, as for blocks without numbers). Accepted only when every
    numbered narration agrees: global minus position constant (no narration lost or split
    in the Arabic data) and no two numbers contradict. → list of numbers or None."""
    m = len(items)
    q = [(p, it) for p, it in enumerate(items) if it["num_local"] is not None]
    if not q or len(q) == m or any(it["num_global"] is None for _, it in q):
        return None
    if len({it["num_global"] - p for p, it in q}) != 1:
        return None
    lab = [None] * m
    for p, it in q:
        lab[p] = it["num_local"]
    for p, it in q:  # backward to 1
        l, k = it["num_local"] - 1, p - 1
        while l >= 1 and k >= 0:
            if lab[k] is not None and lab[k] != l:
                return None
            lab[k] = l
            l, k = l - 1, k - 1
    for p, it in q:  # forward up to the next filled position
        l, k = it["num_local"] + 1, p + 1
        while k < m and lab[k] is None:
            lab[k] = l
            l, k = l + 1, k + 1
        if k < m and lab[k] not in (l, 1):
            return None
    k = 0
    while k < m and lab[k] is None:
        k += 1
    if k:
        if lab[k] != 1:
            return None
        lab[:k] = list(range(1, k + 1))
    for a, b in zip(lab, lab[1:]):
        if b != 1 and b != a + 1:
            return None
    return lab


def arabic_runs(cache, surah, v2=False):
    with open(os.path.join(cache, f"{surah}.json"), encoding="utf-8") as f:
        d = json.load(f)
    refs = {r["block"] for r in d["ayahs"]}
    runs, run = [], None
    for bi, bhtml in enumerate(d["blocks"]):
        paras = build_db.block_paragraphs(bhtml)
        if not paras or bi not in refs:
            continue
        items = build_db.split_inline_heading(build_db.split_numbered(paras))
        # From surah 4 on, ThaqalaynTafsirData drops the numbers («- العياشي…»).
        # A block with no numbers at all is one verse heading of the book, so its
        # narrations are numbered 1..k by position (the translation restarts at 1
        # under each heading too). Blocks with some numbers keep the strict rule.
        unnumbered_block = all(it["num_local"] is None for it in items if it["marker"] is not None)
        lab = infer_mixed([it for it in items if it["marker"] is not None]) if v2 else None
        if unnumbered_block or lab:
            run = None
        pos = 0
        for it in items:
            if it["marker"] is None:
                continue  # headings / unnumbered text: never aligned
            n = it["num_local"]
            if lab:
                pos += 1
                if n is None:
                    n = lab[pos - 1]
                    if n == 1 or run is None:
                        run = []
                        runs.append(run)
                    # «pos» = place among the block's numbered/«-» narrations (build_db key)
                    run.append({"n": n, "block_index": bi, "num_global": None, "text": it["text"],
                                "positional": True, "inferred": True, "pos": pos})
                    continue
            if n is None and unnumbered_block:
                pos += 1
                n = pos
            if n is None:
                run = None  # number missing → break the run
                continue
            if n == 1 or run is None:
                run = []
                runs.append(run)
            run.append({"n": n, "block_index": bi, "num_global": it["num_global"],
                        "text": it["text"], "positional": unnumbered_block or bool(lab)})
    return runs


# transmitter names that start many narrations: Arabic form → Persian form
NAMES = [("محمد بن يعقوب", "محمد بن یعقوب"), ("العياشي", "عیاشی"),
         ("علي بن إبراهيم", "علی بن ابراهیم"), ("ابن بابويه", "ابن بابویه"),
         ("الطبرسي", "طبرسی"), ("الشيخ", "شیخ"), ("سعد بن عبد الله", "سعد بن عبد الله")]


def names_match(ar, fa):
    """True when the Arabic and the Persian both start with the same known name."""
    a = ar[:40]
    f = norm_name(fa[:60]).replace("محمّد", "محمد")
    ka = next((p for x, p in NAMES if x in a), None)
    kf = next((p for _, p in NAMES if p in f), None)
    return bool(ka and ka == kf)


def names_agree(ar, fa):
    """False only when the Arabic starts with a known name and the Persian
    clearly starts with a different known name."""
    a = ar[:40]
    f = norm_name(fa[:60]).replace("محمّد", "محمد")
    ka = next((p for x, p in NAMES if x in a), None)
    kf = next((p for _, p in NAMES if p in f), None)
    if ka and kf and ka != kf:
        return False
    return True


def names_agree_earliest(ar, fa):
    """Like names_agree, but each side's known name is the one that comes first in
    the text (not the first in NAMES): «ابن بابویه، از پدرش، از علی بن ابراهیم…»
    is «ابن بابویه». Used only by the vol-9 content alignment (surah 88 on)."""
    a = ar[:40]
    f = norm_name(fa[:60]).replace("محمّد", "محمد")

    def first(t, forms):
        hits = [(t.find(x), p) for x, p in forms if x in t]
        return min(hits)[1] if hits else None
    ka = first(a, [(x, p) for x, p in NAMES])
    kf = first(f, [(p, p) for _, p in NAMES])
    return not (ka and kf and ka != kf)


def numbering_ok(ra):
    """Arabic run numbered 1..k; a single typo in a local number (e.g. «297»
    for 30 in al-Fatiha, really a swapped «3/297]») is accepted only when the global numbers around it
    are consecutive."""
    for j, it in enumerate(ra):
        if it["n"] == j + 1:
            continue
        prev = ra[j - 1]["num_global"] if j > 0 else None
        nxt = ra[j + 1]["num_global"] if j + 1 < len(ra) else None
        if prev is None:
            return False
        g = prev + 1
        # the source sometimes swaps the two numbers («297/ [3]» → read as 3/297)
        if g not in (it["num_global"], it["n"]) or (nxt is not None and nxt != g + 1):
            return False
    return True


def align(ar_runs, fa_runs, surah, log):
    sig = lambda runs: [len(r) for r in runs]
    sa, sf = sig(ar_runs), sig(fa_runs)
    sm = difflib.SequenceMatcher(a=sa, b=sf, autojunk=False)
    out, matched, accepted = [], set(), []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            ra, rf = ar_runs[blk.a + k], fa_runs[blk.b + k]
            ok_seq = numbering_ok(ra) and [i["n"] for i in rf] == list(range(1, len(rf) + 1))
            bad = [j for j, (x, y) in enumerate(zip(ra, rf)) if not names_agree(x["text"], y["text"])]
            # positional runs (no numbers in the Arabic source) need positive
            # evidence: at least one narration starting with the same known name
            weak = any(x.get("positional") for x in ra) and not any(
                names_match(x["text"], y["text"]) for x, y in zip(ra, rf))
            if not ok_seq or bad or weak:
                why = ("numbering" if not ok_seq else
                       "names differ at " + str(bad) if bad else "positional run without a matching name")
                log.append(f"{surah}: run ar#{blk.a + k}/fa#{blk.b + k} rejected ({why})")
                continue
            matched.add(blk.a + k)
            accepted.append((blk.a + k, blk.b + k))
            for j, (x, y) in enumerate(zip(ra, rf)):
                # global number as stored by build_db (marker read as written)
                g = x["num_global"]
                out.append({"surah": surah, "block_index": x["block_index"],
                            "num_global": g, "num_local": j + 1, "text": y["text"]})
                if x.get("inferred"):
                    out[-1]["pos"] = x["pos"]
    if surah >= CONTENT_FROM_SURAH:
        out += content_align(ar_runs, fa_runs, surah, accepted, matched, log)
    for i, r in enumerate(ar_runs):
        if i not in matched:
            log.append(f"{surah}: arabic run #{i} ({len(r)} narr., global "
                       f"{r[0]['num_global']}…{r[-1]['num_global']}) has no reliable translation")
    return out


# --- vol 9 (surah 88 on): narration-level alignment by content -------------
# In the last surahs the run lengths of the two sides often differ although the
# narrations are the same: ThaqalaynTafsirData lacks some narrations of the book
# (e.g. surah 97 stops after 15 of 32, surah 110 lacks Ibn Shahrashub and Umm
# Salama), the translation restarts its numbering under sub-chapters
# («فصلی در …») while the Arabic block does not, or the Arabic block has more.
# For an Arabic run that no whole run matched, the narrations of the unmatched
# Persian runs between the same accepted neighbours are aligned one by one:
#   1. anchors = pairs that are each other's strict best by shared content
#      words (build_db._content_tokens: names, quoted Arabic, terms) with
#      overlap >= ANCHOR_MIN, a margin >= ANCHOR_MARGIN over the second best on
#      both sides, >= ANCHOR_WORDS shared words; kept only in increasing order;
#   2. between two consecutive anchors (or the start of the gap) narrations
#      are paired by position only when both sides have the same count;
#   3. every pair (anchors included) must also pass names_agree() and a
#      length ratio (Persian/Arabic characters) within RATIO_BAND, which
#      rejects a Persian item that swallowed further narrations; when the
#      Arabic ends with «:» its body is missing in ThaqalaynTafsirData, so a
#      longer translation is allowed (up to RATIO_TRUNCATED_MAX).
# build_db's content check still runs on every row afterwards.
# 2026-12-14 (after 0.3.4): extended to every surah (CONTENT_FROM_SURAH 88 -> 1).
# It only fills Arabic runs that no whole run matched, so every row the run
# alignment produced stays byte for byte and in the same order. Before surah 88
# a pair whose Arabic body is missing («… قال:») must in addition share
# >= EARLY_TRUNC_NAMES chain names at the head (_head_names): the length ratio
# cannot vouch for it there (e.g. 2:… «علي بن إبراهيم: …» was paired with an
# Imam al-Askari narration). Surah 88 on is unchanged.
CONTENT_FROM_SURAH = 1
EARLY_TRUNC_NAMES = 2
ANCHOR_MIN, ANCHOR_MARGIN, ANCHOR_WORDS = 0.25, 0.08, 4
RATIO_BAND = (0.7, 2.5)
RATIO_TRUNCATED_MAX = 15.0


def content_align(ar_runs, fa_runs, surah, accepted, matched, log):
    acc = sorted(accepted)
    bounds = [(-1, -1)] + acc + [(len(ar_runs), len(fa_runs))]
    out = []
    for (a0, f0), (a1, f1) in zip(bounds, bounds[1:]):
        ai = [i for i in range(a0 + 1, a1) if i not in matched]
        if not ai or f1 - f0 <= 1:
            continue
        A = [x for i in ai for x in ar_runs[i]]
        F = [y for j in range(f0 + 1, f1) for y in fa_runs[j]]
        pairs = _content_pairs(A, F)
        if surah < PAREN_FROM_SURAH:
            pairs = [(i, j, how) for i, j, how in pairs if _early_ok(A[i], F[j], surah, log)]
        for i, j, how in pairs:
            x, y = A[i], F[j]
            out.append({"surah": surah, "block_index": x["block_index"],
                        "num_global": x["num_global"], "num_local": x["n"], "text": y["text"]})
            if x.get("inferred"):
                out[-1]["pos"] = x["pos"]
            log.append(f"{surah}: content-aligned ar block {x['block_index']} narr. {x['n']}"
                       f" ↔ fa item {j + 1} of gap ({how})")
        done = {i for i, _, _ in pairs}
        for i in ai:
            if all(k in done for k in range(len(A)) if A[k] in ar_runs[i]):
                matched.add(i)
            else:
                miss = [A[k]["n"] for k in range(len(A)) if A[k] in ar_runs[i] and k not in done]
                log.append(f"{surah}: arabic run #{i}: narr. {miss} have no reliable translation")
                matched.add(i)
    return out


def _early_ok(x, y, surah, log):
    """Surahs before 88: a pair with a body-less Arabic needs shared chain names."""
    if not x["text"].rstrip().endswith(":"):
        return True
    shared = _head_names(x["text"], _AR_HEAD_END) & _head_names(y["text"], _FA_HEAD_END)
    if len(shared) >= EARLY_TRUNC_NAMES:
        return True
    log.append(f"{surah}: content pair ar block {x['block_index']} narr. {x['n']} dropped "
               f"(Arabic without body, {len(shared)} shared chain names)")
    return False


def _ratio_ok(x, y):
    r = len(y["text"]) / max(1, len(x["text"]))
    hi = RATIO_BAND[1]
    if x["text"].rstrip().endswith(":"):
        hi = RATIO_TRUNCATED_MAX  # Arabic body missing in the source data («… قال:»)
    return RATIO_BAND[0] <= r <= hi


def _pair_ok(x, y):
    return names_agree_earliest(x["text"], y["text"]) and _ratio_ok(x, y)


# chain-name anchors (vol 9, only inside a stretch the content anchors left
# unpaired because the two counts differ): the names of the chain / source at
# the head of each narration (Arabic up to the first quote or «يقول/سألت/قلت»,
# Persian up to «فرمود/گفت/روایت/نقل/پرسید/شنیدم» or a quote), compared as
# build_db content words. A pair is an anchor when it shares >= NAME_MIN such
# words and beats every other pair of its row and of its column by >= NAME_MARGIN;
# anchors are kept in increasing order and must pass _pair_ok; between them
# narrations are paired by position only when both counts are equal.
# NAME_MIN 3 -> 2 (2026-12-14, after 0.3.2): short chains such as «الطبرسي: عن عبد الله بن مسعود»
# or «و عن عقبة بن عامر» carry only two names; the row/column margin and _pair_ok still apply.
NAME_MIN, NAME_MARGIN = 2, 2
_AR_HEAD_END = re.compile(r"[\"“«{]|يقول|سألت|قلت")
_FA_HEAD_END = re.compile(r"فرمود|گفت|روایت|نقل|پرسید|شنیدم|«|\"")
_PUNCT = re.compile(r"[^\w\u0600-\u06ff\s]|[\d_\u060c\u061b\u061f\u066a-\u066d\u06d4\u0660-\u0669\u06f0-\u06f9]")


def _head_names(t, end):
    head = " ".join(t.split()[:60])
    m = end.search(head, 12)
    return build_db._content_tokens(_PUNCT.sub(" ", head[:m.start()] if m else " ".join(t.split()[:25])))


def _name_pairs(A, F, i0, j0, i1, j1):
    """Positional + chain-name pairs strictly inside (i0, i1) x (j0, j1)."""
    ii, jj = list(range(i0 + 1, i1)), list(range(j0 + 1, j1))
    if not ii or not jj:
        return []
    ha = {i: _head_names(A[i]["text"], _AR_HEAD_END) for i in ii}
    hf = {j: _head_names(F[j]["text"], _FA_HEAD_END) for j in jj}
    S = {(i, j): len(ha[i] & hf[j]) for i in ii for j in jj}
    cand = []
    for i in ii:
        j = max(jj, key=lambda j: S[(i, j)])
        s = S[(i, j)]
        row2 = max([S[(i, k)] for k in jj if k != j], default=0)
        col2 = max([S[(k, j)] for k in ii if k != i], default=0)
        if s >= NAME_MIN and s - row2 >= NAME_MARGIN and s - col2 >= NAME_MARGIN and _pair_ok(A[i], F[j]):
            cand.append((i, j))
    best = []
    for k, (i, j) in enumerate(cand):
        prev = max((best[m] for m in range(k) if cand[m][1] < j), key=len, default=[])
        best.append(prev + [(i, j)])
    anchors = max(best, key=len, default=[])
    pairs = []
    for (a0, b0), (a1, b1) in zip([(i0, j0)] + anchors, anchors + [(i1, j1)]):
        if a1 - a0 == b1 - b0:
            for d in range(1, a1 - a0):
                pairs.append((a0 + d, b0 + d, "position between name anchors"))
        if (a1, b1) != (i1, j1):
            pairs.append((a1, b1, "chain-name anchor"))
    return pairs


def _content_pairs(A, F):
    ta = [build_db._content_tokens(x["text"]) for x in A]
    tf = [build_db._content_tokens(y["text"]) for y in F]
    S = [[build_db._overlap(tf[j], ta[i]) for j in range(len(F))] for i in range(len(A))]

    def second(vals, k):
        return max([v for n, v in enumerate(vals) if n != k], default=0.0)

    cand = []
    for i in range(len(A)):
        j = max(range(len(F)), key=lambda j: S[i][j])
        col = [S[k][j] for k in range(len(A))]
        s = S[i][j]
        if (s >= ANCHOR_MIN and s - second(S[i], j) >= ANCHOR_MARGIN and s - second(col, i) >= ANCHOR_MARGIN
                and len(ta[i] & tf[j]) >= ANCHOR_WORDS and _pair_ok(A[i], F[j])):
            cand.append((i, j))
    # longest chain increasing on both sides
    best = []
    for k, (i, j) in enumerate(cand):
        prev = max((best[m] for m in range(k) if cand[m][1] < j), key=len, default=[])
        best.append(prev + [(i, j)])
    anchors = max(best, key=len, default=[])
    pairs = []
    for (i0, j0), (i1, j1) in zip([(-1, -1)] + anchors, anchors + [(len(A), len(F))]):
        if i1 - i0 == j1 - j0:
            for d in range(1, i1 - i0):
                pairs.append((i0 + d, j0 + d, "position between anchors"))
        else:
            # unequal counts: no positional pairing; chain-name anchors only
            pairs += _name_pairs(A, F, i0, j0, i1, j1)
        if (i1, j1) != (len(A), len(F)):
            pairs.append((i1, j1, "anchor"))
    return sorted((i, j, how) for i, j, how in pairs if _pair_ok(A[i], F[j]))


# --- V3 (additive): run groups with equal totals --------------------------
# Between two runs that align() accepted, the book and the data sometimes cut the same
# narrations into runs differently: one Arabic run (a block numbered by position) is
# several Persian runs under consecutive verse headings (surah 28: Arabic 1..12 = Persian
# 3 + 5 + 4), or one Persian run spans several Arabic blocks (27: Persian 16 = Arabic
# 15 + 1). Where the running totals of both sides meet again, the narrations in between are
# paired one to one, but only when one side of the group is a single run, the group has at
# least two narrations, EVERY pair passes _pair_ok (names + length ratio) and at least one
# pair starts with the same known name; a Persian item that ends with a glued verse heading
# (_trailing_heading) is left out. These rows only fill narrations that no earlier row
# covers (merge_v2_rows); build_db's content check still judges each one.


def _trailing_heading(t):
    """The Persian ends inside a quoted verse with an elision «…...…»: the next verse
    heading of the book glued to the narration (the short-heading case of is_verse_heading)."""
    k = t.rfind("«")
    return k >= 0 and "..." in t[k:] and len(t) - k < 400


def accepted_pairs(ar_runs, fa_runs):
    """The (Arabic run, Persian run) pairs align() accepts, without building rows."""
    sm = difflib.SequenceMatcher(a=[len(r) for r in ar_runs], b=[len(r) for r in fa_runs], autojunk=False)
    acc = []
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            ra, rf = ar_runs[blk.a + k], fa_runs[blk.b + k]
            ok_seq = numbering_ok(ra) and [i["n"] for i in rf] == list(range(1, len(rf) + 1))
            bad = any(not names_agree(x["text"], y["text"]) for x, y in zip(ra, rf))
            weak = any(x.get("positional") for x in ra) and not any(
                names_match(x["text"], y["text"]) for x, y in zip(ra, rf))
            if ok_seq and not bad and not weak:
                acc.append((blk.a + k, blk.b + k))
    return acc


def group_align(ar_runs, fa_runs, surah, log):
    bounds = [(-1, -1)] + sorted(accepted_pairs(ar_runs, fa_runs)) + [(len(ar_runs), len(fa_runs))]
    out = []
    for (a0, f0), (a1, f1) in zip(bounds, bounds[1:]):
        ai, fj = list(range(a0 + 1, a1)), list(range(f0 + 1, f1))
        if not ai or not fj:
            continue
        pa, pf = [0], [0]
        for i in ai:
            pa.append(pa[-1] + len(ar_runs[i]))
        for j in fj:
            pf.append(pf[-1] + len(fa_runs[j]))
        common = [(x, pf.index(v)) for x, v in enumerate(pa) if v in pf]
        for (x0, y0), (x1, y1) in zip(common, common[1:]):
            ga, gf = ai[x0:x1], fj[y0:y1]
            if not ga or not gf or (len(ga) > 1 and len(gf) > 1) or (len(ga) == 1 and len(gf) == 1):
                continue
            A = [x for i in ga for x in ar_runs[i]]
            F = [y for j in gf for y in fa_runs[j]]
            if len(A) < 2 or not all(_pair_ok(x, y) and names_agree(x["text"], y["text"]) for x, y in zip(A, F)):
                continue
            if not any(names_match(x["text"], y["text"]) for x, y in zip(A, F)):
                continue
            log.append(f"{surah}: v3 group ar runs {ga} ({[len(ar_runs[i]) for i in ga]}) = "
                       f"fa runs {gf} ({[len(fa_runs[j]) for j in gf]})")
            for x, y in zip(A, F):
                if _trailing_heading(y["text"]):
                    log.append(f"{surah}: v3 pair ar block {x['block_index']} narr. {x['n']} skipped (glued verse heading)")
                    continue
                out.append({"surah": surah, "block_index": x["block_index"],
                            "num_global": x["num_global"], "num_local": x["n"], "text": y["text"]})
                if x.get("inferred"):
                    out[-1]["pos"] = x["pos"]
    return out


def merge_paren_rows(old, new, log):
    """Rows of one surah: old = «n.» parse, new = «n.» + «n)» parse (see PAREN_SURAHS)."""
    key = lambda r: (r["block_index"], r["num_global"], r["num_local"])
    by_new = {key(r): r for r in new}
    out = []
    for r in old:
        n = by_new.get(key(r))
        if n and n["text"] != r["text"] and r["text"].startswith(n["text"]) and len(n["text"]) < len(r["text"]):
            log.append(f'{r["surah"]}: paren cut {r["num_global"]} ({len(r["text"])} -> {len(n["text"])} chars)')
            out.append(n)
        else:
            out.append(r)
    seen = {key(r) for r in old}
    out += [r for r in new if key(r) not in seen]  # build_db's content check judges every row
    return out


def block_keys(cache, surah):
    """{block_index: [(num_global, num_local), …]} of the narrations build_db can match
    (marker present), in order; the place in the list (1-based) is the row's «pos»."""
    with open(os.path.join(cache, f"{surah}.json"), encoding="utf-8") as f:
        d = json.load(f)
    refs = {r["block"] for r in d["ayahs"]}
    out = {}
    for bi, bhtml in enumerate(d["blocks"]):
        paras = build_db.block_paragraphs(bhtml)
        if not paras or bi not in refs:
            continue
        items = build_db.split_inline_heading(build_db.split_numbered(paras))
        out[bi] = [(it["num_global"], it["num_local"]) for it in items if it["marker"] is not None]
        out[("sha", bi)] = [build_db._sha16(it["text"]) for it in items if it["marker"] is not None]
    return out


def manual_pair_keys(path=build_db.MANUAL_PAIRS_JSON):
    """(surah, Arabic sha16) and Persian sha16 of tools/data/manual_pairs.json: those narrations
    and texts already have a reviewed verbatim pairing, so the V2 parse never touches them."""
    rows = build_db.load_manual_pairs(path)
    return ({(r["surah"], r["arabic_sha256_16"]) for r in rows if r["source"] == "burhan"},
            {r["persian_sha256_16"] for r in rows if r["source"] == "burhan"})


def row_pos(r, keys):
    """Narration a row goes to, as build_db matches it: (block_index, pos) or None."""
    c = keys.get(r["block_index"], [])
    if r.get("pos"):
        p = r["pos"]
        return (r["block_index"], p) if 1 <= p <= len(c) and c[p - 1] == (None, None) else None
    if r["num_global"] is not None:
        hit = [k for k, (g, _) in enumerate(c, 1) if g == r["num_global"]]
        return (r["block_index"], hit[0]) if len(hit) == 1 else None
    if c and all(g is None and l is None for g, l in c):
        k = r["num_local"]
        return (r["block_index"], k) if 1 <= k <= len(c) else None
    loc = [k for k, (g, l) in enumerate(c, 1) if l == r["num_local"] and g is None]
    return (r["block_index"], loc[0]) if loc else None


def merge_v2_rows(old, new, keys, log, manual=(set(), set())):
    """Rows of one surah: old = final rows of the old parse (kept byte for byte, in order);
    new = rows of the V2 parse. A new row is appended only if it maps to a narration, that
    narration has no old row and no manual pair, and its Persian text is neither the text
    of an old row nor of a manual pair."""
    taken = {row_pos(r, keys) for r in old} - {None}
    texts = {r["text"] for r in old}
    out = list(old)
    for r in new:
        p = row_pos(r, keys)
        if p is None or p in taken or r["text"] in texts:
            continue
        if ((r["surah"], keys[("sha", p[0])][p[1] - 1]) in manual[0]
                or build_db._sha16(r["text"].strip()) in manual[1]):
            continue
        taken.add(p)
        texts.add(r["text"])
        out.append(r)
        log.append(f'{r["surah"]}: v2 added block {r["block_index"]} narr. pos {p[1]}'
                   f' (global {r["num_global"]}, local {r["num_local"]})')
    return out


def apply_swallow_cuts(rows, v2, keys, log, hits):
    """Cut the listed old rows (SWALLOW_CUTS) to the V2 text of the same narration."""
    out = []
    for r in rows:
        k = (r["surah"], r["block_index"], r["num_global"], r["num_local"], build_db._sha16(r["text"]))
        if k not in SWALLOW_CUTS:
            out.append(r)
            continue
        p = row_pos(r, keys)
        cand = [n for n in v2 if p is not None and row_pos(n, keys) == p]
        if len(cand) != 1 or not (r["text"].startswith(cand[0]["text"]) and len(cand[0]["text"]) < len(r["text"])):
            raise SystemExit(f"swallow cut {k}: no V2 prefix")
        hits.add(k)
        log.append(f'{r["surah"]}: swallow cut {r["num_global"]}/{r["num_local"]} ({len(r["text"])} -> {len(cand[0]["text"])} chars)')
        out.append(dict(r, text=cand[0]["text"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", action="append", required=True)
    ap.add_argument("--burhan-cache", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", default=None)
    a = ap.parse_args(argv)
    log, rows, stats = [], [], {}
    manual = manual_pair_keys()
    cut_hits = set()
    for h in a.html:
        lines = html_to_lines(h)
        heads = glued_headings(lines)
        fa = persian_runs(lines, build_db.NAMES_FA, log)
        fa_p = fa_v2 = None
        for s in sorted(fa):
            ar = arabic_runs(a.burhan_cache, s)
            got = align(ar, fa[s], s, log)
            if s in PAREN_SURAHS:
                if fa_p is None:
                    fa_p = persian_runs(lines, build_db.NAMES_FA, [], paren=PAREN_SURAHS)
                got = merge_paren_rows(got, align(ar, fa_p[s], s, log), log)
            if fa_v2 is None:
                fa_v2 = persian_runs(lines, build_db.NAMES_FA, [], v2=True)
            if s in fa_v2:
                ar2 = arabic_runs(a.burhan_cache, s, v2=True)
                v2rows, keys = align(ar2, fa_v2[s], s, []), block_keys(a.burhan_cache, s)
                got = apply_swallow_cuts(got, v2rows, keys, log, cut_hits)
                got = merge_v2_rows(got, v2rows, keys, log, manual)
                got = merge_v2_rows(got, group_align(ar2, fa_v2[s], s, log), keys, log, manual)
            got = cut_glued_headings(got, heads, log)
            rows += got
            stats[s] = {"arabic": sum(len(r) for r in ar), "persian": sum(len(r) for r in fa[s]),
                        "aligned": len(got)}
    if cut_hits != SWALLOW_CUTS:
        raise SystemExit(f"swallow cuts not applied: {sorted(SWALLOW_CUTS - cut_hits, key=str)}")
    # keep source order (already surah → run → narration); no re-sorting
    doc = {"source": {
        "title_fa": "ترجمه تفسیر روایی البرهان",
        "translators_fa": "رضا ناظمیان، علی گنجیان، صادق خورشا",
        "publisher_fa": "کتاب صبح / نهاد کتابخانه‌های عمومی کشور، تهران، ۱۳۸۸–۱۳۸۹",
        "via": "کتابخانه دیجیتال قائمیه (ghaemiyeh.com)",
        "url": "https://www.ghaemiyeh.com/show-book/502511"},
        "stats": stats, "rows": rows}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=0)
    with open(a.log or os.path.splitext(a.out)[0] + "_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
    print(json.dumps(stats, ensure_ascii=False), "rows", len(rows), "log", len(log))


if __name__ == "__main__":
    main()

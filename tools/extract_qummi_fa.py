#!/usr/bin/env python3
"""Extract the Persian translation of Tafsir al-Qummi (ترجمه تفسیر قمی,
tr. Jaber Rezvani, Bani al-Zahra, Qom, 1388, 5 vols) from the Ghaemiyeh HTML
export and attach each part to a block of ar.qummi (ThaqalaynTafsirData).

Text policy: copied word for word. Only removed: HTML, page-footnote lines
«n) …» (translator/editor references), footnote marks «(n)» inside the prose,
the verse-heading lines (Arabic Quran text, already shown on the Arabic card and
shown in the app only in the Quran font), the site line «ghaemiyeh.com»,
and page breaks (a sentence cut by a page break is joined back with one space).
Nothing is translated, summarised or generated.

Alignment (verse headings, no guessing):
  * Inside «تفسیر سوره X» the translation prints the verses it explains as
    stand-alone Arabic lines ending with the verse number «… (2)», followed by
    their Persian translation «2- …» and the commentary.
  * A line counts as a verse heading only when every «(n)»-separated piece of
    it matches the Tanzil text of verse n of that surah (≥ 60 % of its words)
    and the verse numbers go forward. A heading group (consecutive heading
    lines) starts a section; the section runs to the next heading group.
  * ar.qummi blocks cover verse ranges (ayah_from..ayah_to), often only the
    first verse they quote. A section is attached to the one block whose range
    touches its verses; several sections of one block are joined in book order.
    A section touching no block or two blocks is left out and logged.
  * build_db.py runs the same content check as for al-Burhan.

Usage:
  python3 tools/extract_qummi_fa.py --html Q1.html … --html Q5.html \
      --qummi-cache tools/.cache/ar.qummi --tanzil tools/.cache/quran-simple-clean.txt \
      --out tools/data/qummi_fa.json
Volume HTML: https://ghaemiyeh.com/fa/library/front/507274 (vol 1; vols 2–5:
507283, 507293, 507302, 507312), second «library/download/…» link = HTML.
Standard library only.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_db  # noqa: E402
import extract_burhan_fa as burhan  # noqa: E402  (html_to_lines, surah_number, TAFSIR_HEAD)

FOOT_LINE = re.compile(r"^\s*\d+\s*\)")
FOOT_REF = re.compile(r"\(\s*\d+\s*\)")
VERSE_NUM = re.compile(r"\(\s*(\d+)\s*\)")
SURAH_INTRO = re.compile(r"^\s*(\d+)?\s*-?\s*سور(?:ه|ۀ|ة)\s.*(?:نازل|آیه)")
SENT_END = tuple(".!?؟:»)]…")
MIN_MATCH = 0.6
HARAKAT = re.compile(r"[\u064B-\u0652]")
VERSE_TR = re.compile(r"^\s*(\d+)\s*-")
HEAD = re.compile(r"^تفسیر\s+سور(?:ه|ۀ)\s+(.+?)\s*$")
# surah titles in this translation that differ from build_db.NAMES_FA
QUMMI_ALIASES = {"بنی اسرائیل": 17, "انبیا": 21, "سبا": 34, "الذاریات": 51, "لهب": 111,
                 "حمد": 1, "فاتحه": 1, "فاتحه الکتاب": 1, "الرحمن": 55, "رحمن": 55,
                 "مؤمن": 40, "حم سجده": 41, "الحاقه": 69, "دهر": 76}


def norm_head(s):
    return s.replace("ي", "ی").replace("ك", "ک").replace("ة", "ه").replace("\u200c", " ").strip()


def surah_number(title, names_fa):
    t = burhan.norm_name(re.sub(r"\(.*?\)", "", norm_head(title)))
    if t in QUMMI_ALIASES:
        return QUMMI_ALIASES[t]
    return burhan.surah_number(t, names_fa)


def tanzil_words(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            s, a, t = line.rstrip("\n").split("|", 2)
            out[(int(s), int(a))] = set(_words(t))
    return out


def _words(t):
    return [re.sub(r"^(?:وال|بال|فال|ال)(?=..)", "", w) for w in build_db.normalize_search(t).split()]


def _in_verse(w, ref):
    # «وَ»/«فَ» is often printed as a separate word in the translation while Tanzil
    # attaches it («وَ اسْتَعينُوا» / «واستعينوا»): the word also counts when و+w or ف+w
    # is a word of the verse.
    return w in ref or ("و" + w) in ref or ("ف" + w) in ref


def verse_heading(line, surah, last_verse, tz, next_line=None):
    """→ list of verse numbers when the line is a verse heading of this surah, else None.
    A vocalised Arabic line without «(n)» counts as the heading of verse n only when
    the very next line is its translation «n- …» (same ≥ 60 % word check)."""
    if not re.search(r"\(\s*\d+\s*\)\s*$", line):
        m = VERSE_TR.match(next_line or "")
        if not m or not HARAKAT.search(line) or VERSE_NUM.search(line):
            return None
        line = line + " (" + m.group(1) + ")"
    pieces = VERSE_NUM.split(line)
    nums, ok = [], True
    for k in range(1, len(pieces), 2):
        txt, n = pieces[k - 1], int(pieces[k])
        ws = [w for w in _words(txt.replace("...", " ")) if len(w) > 1]
        ref = tz.get((surah, n))
        if ref is None or not ws:
            ok = False
            break
        if sum(1 for w in ws if _in_verse(w, ref)) / len(ws) < MIN_MATCH:
            ok = False
            break
        nums.append(n)
    if not ok or not nums or nums != sorted(nums) or nums[0] <= last_verse:
        return None
    return nums


def sections(lines, names_fa, tz, log):
    """→ {surah: [{"verses": [..], "lines": [(text, after_break)]}]}"""
    out = {}
    surah, cur, last_verse = None, None, 0
    page_break = False
    for i, ln in enumerate(lines):
        m = HEAD.match(norm_head(ln))
        if m:
            num = surah_number(m.group(1), names_fa)
            near = lines[i + 1:i + 5]
            intro = [x for x in near if SURAH_INTRO.match(x) and "..." not in x]
            if intro:
                g = SURAH_INTRO.match(intro[0]).group(1)
                inum = int(g) if g else num
                if inum is None:
                    log.append(f"fa: surah heading «{ln}» not understood")
                    surah, cur = None, None
                    continue
                if num != inum:
                    # the intro line «n - سوره …» carries the number; verse headings are
                    # checked against Tanzil text of that surah, so a wrong number attaches nothing
                    log.append(f"fa: surah heading «{ln}» / intro «{intro[0][:40]}»: using {inum}")
                    num = inum
                surah, cur, last_verse = num, None, 0
                out.setdefault(surah, [])
                continue
        if surah is None:
            continue
        if ln == "ghaemiyeh.com":
            continue
        if FOOT_LINE.match(ln):
            page_break = True
            continue
        vs = verse_heading(ln, surah, last_verse, tz, lines[i + 1] if i + 1 < len(lines) else None)
        if vs:
            if cur is None or cur["lines"]:  # a new heading group
                cur = {"verses": [], "lines": []}
                out[surah].append(cur)
            cur["verses"] += vs
            cur["heads"] = cur.get("heads", []) + [ln]
            last_verse = vs[-1]
            page_break = False
            continue
        if cur is None:
            continue  # surah intro before the first verse heading
        cur["lines"].append((FOOT_REF.sub("", ln).strip(), page_break))
        page_break = False
    return out


def section_text(sec):
    # the verse-heading lines themselves (Arabic Quran text) are not stored: the Arabic
    # card above already shows the verse, and Quran text is shown only in its own font.
    parts = []
    for t, after_break in sec["lines"]:
        if not t:
            continue
        if after_break and parts and not parts[-1].endswith(SENT_END):
            parts[-1] = parts[-1] + " " + t  # sentence cut by a page break
        else:
            parts.append(t)
    return "\n".join(re.sub(r"[ \t]{2,}", " ", p).strip() for p in parts)


def quoted_verses(text, surah, verses, tz):
    """Verses (of [verses]) quoted in [text]: runs of 3+ vocalised Arabic words whose
    words are ≥ 60 % in the Tanzil verse. In order of appearance."""
    out, run = [], []
    toks = text.split() + [""]
    for t in toks:
        if HARAKAT.search(t):
            run.append(t)
            continue
        if len(run) >= 3:
            ws = [w for w in _words(" ".join(run)) if len(w) > 1]
            best = None
            for v in verses:
                ref = tz.get((surah, v), set())
                sc = sum(1 for w in ws if w in ref) / len(ws) if ws else 0
                if sc >= MIN_MATCH and (best is None or sc > best[0]):
                    best = (sc, v)
            if best:
                out.append(best[1])
        run = []
    return out


def split_section(sec, hit, surah, tz):
    """Split one section among the blocks [hit] (sorted by verse). Verse lines go to the
    block of their verse; «n- …» translation lines to the block of n; a commentary
    paragraph to the block of the first verse it quotes, else of the paragraph before
    (never going back to an earlier verse). Every block must get commentary, otherwise
    the split is not trusted (None)."""
    verses = sec["verses"]
    block_of = {}
    for v in verses:
        b = [h[0] for h in hit if h[1] <= v <= h[2]]
        block_of[v] = b[0] if b else None
    def blk(v):
        # verse with no block of its own: the nearest block before it in this section
        while v >= verses[0] and block_of.get(v) is None:
            v -= 1
        return block_of.get(v)
    pieces = {}
    order = []
    def add(b, t):
        if b is None:
            return False
        if b not in pieces:
            pieces[b] = []
            order.append(b)
        pieces[b].append(t)
        return True
    cur_v = verses[0]
    commented = set()
    for t, _br in _joined(sec["lines"]):
        m = VERSE_TR.match(t)
        if m and int(m.group(1)) in block_of:
            add(blk(int(m.group(1))), t)
            continue
        q = [v for v in quoted_verses(t, surah, verses, tz) if v >= cur_v]
        if q:
            cur_v = q[0]
        b = blk(cur_v)
        add(b, t)
        commented.add(b)
    if any(h[0] not in commented for h in hit):
        return None
    return [(b, "\n".join(pieces[b])) for b in order]


def _joined(lines):
    """Lines with page-break continuations joined (same rule as section_text)."""
    out = []
    for t, after_break in lines:
        if not t:
            continue
        if after_break and out and not out[-1][0].endswith(SENT_END):
            out[-1] = (out[-1][0] + " " + t, out[-1][1])
        else:
            out.append((t, after_break))
    return [(re.sub(r"[ \t]{2,}", " ", t).strip(), b) for t, b in out]


def qummi_blocks(cache, surah):
    with open(os.path.join(cache, f"{surah}.json"), encoding="utf-8") as f:
        d = json.load(f)
    refs = {}
    for r in d["ayahs"]:
        refs.setdefault(r["block"], set()).add(r["ayah"])
    out = []
    for bi, bhtml in enumerate(d["blocks"]):
        if bi in refs and build_db.block_paragraphs(bhtml):
            a = sorted(refs[bi])
            out.append((bi, a[0], a[-1]))
    return out


def attach(blocks, secs, surah, log, tz=None):
    rows, by_block = [], {}
    for sec in secs:
        v0, v1 = sec["verses"][0], sec["verses"][-1]
        # ThaqalaynTafsirData often ties a block only to the first verse it quotes, while the
        # translation groups several verses: attach when exactly one block touches the verses.
        hit = [b for b in blocks if b[1] <= v1 and v0 <= b[2]]
        if len(hit) == 1:
            by_block.setdefault(hit[0][0], []).append(section_text(sec))
            continue
        if not hit:
            log.append(f"{surah}: verses {v0}-{v1} touch no ar.qummi block; left out")
            continue
        # one translation section for several blocks: split it by the verses it quotes
        parts = split_section(sec, hit, surah, tz)
        if parts is None:
            log.append(f"{surah}: verses {v0}-{v1} touch {len(hit)} blocks and could not be split; left out")
            continue
        for bi, txt in parts:
            by_block.setdefault(bi, []).append(txt)
    for bi, a0, a1 in blocks:
        if bi in by_block:
            rows.append({"surah": surah, "block_index": bi, "num_global": None, "num_local": 1,
                         "text": "\n".join(by_block[bi])})
        else:
            log.append(f"{surah}: block {bi} (verses {a0}-{a1}) has no translation section")
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", action="append", required=True)
    ap.add_argument("--qummi-cache", required=True)
    ap.add_argument("--tanzil", required=True, help="Tanzil simple-clean txt (sura|aya|text)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--log", default=None)
    a = ap.parse_args(argv)
    tz = tanzil_words(a.tanzil)
    log, rows, stats = [], [], {}
    for h in a.html:
        secs = sections(burhan.html_to_lines(h), build_db.NAMES_FA, tz, log)
        for s in sorted(secs):
            blocks = qummi_blocks(a.qummi_cache, s)
            got = attach(blocks, secs[s], s, log, tz)
            rows += got
            stats[s] = {"blocks": len(blocks), "sections": len(secs[s]), "attached": len(got)}
    doc = {"source": {
        "title_fa": "ترجمه تفسیر قمی",
        "translators_fa": "جابر رضوانی",
        "publisher_fa": "انتشارات بنی الزهراء، قم، ۱۳۸۸",
        "via": "کتابخانه دیجیتال قائمیه (ghaemiyeh.com)",
        "url": "https://ghaemiyeh.com/fa/library/front/507274"},
        "stats": stats, "rows": rows}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=0)
    with open(a.log or os.path.splitext(a.out)[0] + "_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
    print("surahs", len(stats), "rows", len(rows), "blocks", sum(v["blocks"] for v in stats.values()), "log", len(log))


if __name__ == "__main__":
    main()

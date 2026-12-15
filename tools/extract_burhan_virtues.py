#!/usr/bin/env python3
"""Extract the «فضلها» (virtues of the surah) sections of al-Burhan.

Why: ThaqalaynTafsirData (ar.burhan) starts every surah at the first
verse-commentary narration; the opening «فضلها» section of each surah
(narrations «من قرأ هذه السورة…») is missing there. The missing global
numbers are exactly these narrations (e.g. Yasin 8883–8888).

Source: the same edition (al-Burhan fi tafsir al-Quran, Mu'assasat al-Bi'tha,
Qum, 5 vols, identical global/local numbering) as a Word-HTML export:
  http://www.gadir.free.fr/tefsir/al-burhan/0{1..5}.htm
(see docs/DATA_SOURCES.md). Python 3 standard library only.

Narration text is NOT edited or summarised. Only page furniture is removed:
HTML, running page headers («البرهان في تفسير القرآن، ج 4، ص: 562»),
the editor's footnote blocks (after «____») and footnote reference marks
(«1»), invisible direction marks (U+200E/U+200F), and lines broken by the
page layout are re-joined. The editor's source reference for each narration
(«ثواب الأعمال: 111.») is kept in its own field `ref`.

Output (committed, small): tools/data/burhan_virtues.json
  {"source":…, "surahs": {"36": {"heading": "فضلها",
      "items": [{"marker":"8883/ 1-", "num_global":8883, "num_local":1,
                 "text":"…", "ref":"ثواب الأعمال: 111."}, …]}, …}}

Usage: python3 tools/extract_burhan_virtues.py [--cache DIR] [--out FILE]
"""
import argparse
import html
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CACHE = os.path.join(ROOT, "tools", ".cache", "burhan-html")
DEFAULT_OUT = os.path.join(ROOT, "tools", "data", "burhan_virtues.json")
URL = "http://www.gadir.free.fr/tefsir/al-burhan/{:02d}.htm"
VOLUMES = range(1, 6)

# «البرهان في تفسير القرآن، ج 4، ص: 562» and the TOC-style variant
# «البرهان في تفسير القرآن ج4 163 فضلها»
PAGE_HEADER = re.compile(r"^البرهان في تفسير القرآن[،,]?\s*ج\s*\d+(?:[،,]?\s*ص\s*:\s*\d+|\s+\d+(?:\s+.{0,80})?)$")
PAGE_HEADER_INLINE = re.compile(r"\s*البرهان في تفسير القرآن(?:[،,]\s*ج\s*\d+[،,]\s*ص\s*:\s*\d+|\s*ج\s*\d+\s+\d+\s+[^«»\"]{0,60}$)\s*")
# the first source-reference line of a page sometimes sticks to the end of the
# last paragraph of the page: «… عن جابر الجعفي، 1- ثواب الأعمال: 110.»
TRAIL_REF = re.compile(r"\s+(?P<l>\d{1,2})\s*-\s+(?P<rest>[^«»\"\n]{2,80}?\d+\s*\.?)$")
FOOT_SEP = re.compile(r"^_{5,}$")
NARR_START = re.compile(r"^(?P<marker>(?P<g>\d+)\s*/\s*(?P<l>\d+)\s*-)\s*(?P<rest>.*)$")
REF_LINE = re.compile(r"^(?P<l>\d+)\s*-\s*(?P<rest>.*)$")
SURAH_HEAD = re.compile(r"^سورة\s+(?P<name>[^\d:.]{1,40}?)\s*(?:مكية|مدنية)?\s*(?P<v>فضلها\s*:?)?$")
VIRTUE_HEAD = re.compile(r"^(?:سورة\s+[^\d:.]{1,40}?\s+)?فضلها\s*:?$|^ثواب فاتحة الكتاب")
STOP = re.compile(r"^(?:قوله تعال[ىي]|قوله عز وجل|سورة\s|المستدرك|بسم الله الرحمن الرحيم\s*\()")
VERSE_HEAD = re.compile(r"\[\s*\d+(?:\s*-\s*\d+)?\s*\]\s*$")
FOOTMARK = re.compile(r"\s*«\s*\d+\s*»")
DIRMARK = re.compile("[\u200e\u200f]")
TERMINAL = tuple(".»:!؟?\"”)")


def fetch(url, path, tries=3):
    if os.path.exists(path) and os.path.getsize(path) > 1_000_000:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "tafsir-rivai-build/1"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
            return path
        except Exception as e:  # noqa
            last = e
            time.sleep(3 * (i + 1))
    raise SystemExit(f"download failed: {url}: {last}")


def html_lines(path):
    """Word HTML (cp1252 header, Arabic as entities) -> list of text paragraphs."""
    s = open(path, "rb").read().decode("cp1252", errors="replace")
    s = re.sub(r"<style.*?</style>|<!--.*?-->", "", s, flags=re.S)
    s = s.replace("\r\n", " ").replace("\n", " ")
    s = re.sub(r"</p>|<br[^>]*>|</h\d>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    out = []
    for ln in s.split("\n"):
        ln = DIRMARK.sub("", re.sub(r"\s+", " ", ln)).strip()
        if ln:
            out.append(ln)
    return out


def body_lines(lines):
    """Drop page headers and footnote blocks; mark page breaks with None."""
    out = []
    in_foot = False
    split = []
    for ln in lines:
        parts = PAGE_HEADER_INLINE.split(DIRMARK.sub("", ln))
        for k, part in enumerate(parts):
            if k:
                split.append("البرهان في تفسير القرآن، ج 0، ص: 0")
            if part.strip():
                split.append(part.strip())
    for ln in split:
        if PAGE_HEADER.match(ln):
            in_foot = False
            out.append(None)
            continue
        if FOOT_SEP.match(ln):
            in_foot = True
            continue
        if not in_foot:
            out.append(ln)
    return out


def surah_name_key(name):
    return re.sub(r"\s+", " ", name.replace("فضلها", "")).strip(" :")


def parse_section(lines, i):
    """Parse narrations from lines[i:] (just after the virtue heading)."""
    items, refs = [], {}
    cur = None
    after_break = False
    last_local = 0
    while i < len(lines):
        ln = lines[i]
        i += 1
        if ln is None:
            after_break = True
            continue
        broke = False
        t = TRAIL_REF.search(ln)
        if t and not NARR_START.match(ln[t.start():].strip()):
            refs.setdefault(int(t.group("l")), t.group("rest").strip())
            ln, broke = ln[:t.start()].rstrip(), True
        m = NARR_START.match(ln)
        if m:
            loc = int(m.group("l"))
            if items and loc <= last_local:   # numbering restarts: verse commentary begins
                break
            cur = {"marker": m.group("marker").replace(" ", "").replace("/", "/ "),
                   "num_global": int(m.group("g")), "num_local": loc,
                   "paras": [m.group("rest")] if m.group("rest") else []}
            items.append(cur)
            last_local = loc
            after_break = broke
            continue
        r = REF_LINE.match(ln)
        if r and items and len(ln) < 160:
            refs[int(r.group("l"))] = r.group("rest").strip()
            continue
        if STOP.match(ln) or (VERSE_HEAD.search(ln) and not items) or not items:
            if items or STOP.match(ln):
                break
            continue
        if VERSE_HEAD.search(ln) and "«" not in ln and '"' not in ln:
            break
        # continuation of the current narration
        if re.fullmatch(r"[-–—*]+", ln):
            continue                              # stray separator line
        if not cur["paras"]:
            cur["paras"].append(ln)
        elif after_break and not cur["paras"][-1].endswith(TERMINAL):
            cur["paras"][-1] += " " + ln          # sentence broken by a page break
        elif len(cur["paras"]) == 1 and len(cur["paras"][0]) <= 3:
            cur["paras"][-1] += " " + ln          # «8884/ 2- و» + «عنه، قال: …»
        else:
            cur["paras"].append(ln)
        after_break = broke
    out = []
    for it in items:
        text = "\n".join(FOOTMARK.sub("", p).strip() for p in it["paras"]).strip()
        out.append({"marker": it["marker"], "num_global": it["num_global"],
                    "num_local": it["num_local"], "text": text,
                    "ref": FOOTMARK.sub("", refs.get(it["num_local"], "")).strip() or None})
    return out


def extract(cache):
    surahs = []          # [(name, heading, items)]
    for v in VOLUMES:
        path = fetch(URL.format(v), os.path.join(cache, f"{v:02d}.htm"))
        lines = body_lines(html_lines(path))
        i = 0
        while i < len(lines):
            ln = lines[i]
            m = SURAH_HEAD.match(ln) if ln else None
            if m and "ص :" not in ln:
                key = surah_name_key(m.group("name"))
                # find a virtue heading within the next few non-empty lines
                j, heading, start = i, None, None
                if m.group("v"):
                    heading, start = "فضلها", i + 1
                else:
                    k, seen = i + 1, 0
                    while k < len(lines) and seen < 4:
                        x = lines[k]
                        if x is not None:
                            seen += 1
                            if VIRTUE_HEAD.match(x):
                                heading, start = x.split("سورة")[-1] if x.startswith("سورة") else x, k + 1
                                if heading.startswith("سورة") or x.startswith("سورة"):
                                    heading = "فضلها"
                                break
                            if NARR_START.match(x):
                                break
                        k += 1
                if heading is not None:
                    items = parse_section(lines, start)
                    if not surahs or surahs[-1][0] != key:
                        surahs.append((key, heading.strip(" :"), items))
                    elif not surahs[-1][2]:
                        surahs[-1] = (key, heading.strip(" :"), items)
                    i = start
                    continue
                if not surahs or surahs[-1][0] != key:
                    surahs.append((key, None, []))
            i += 1
    # collapse duplicate title-page headings of the same surah
    merged = []
    for s in surahs:
        if merged and merged[-1][0] == s[0]:
            if s[2] or not merged[-1][2]:
                merged[-1] = s
            continue
        merged.append(s)
    return merged


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=DEFAULT_CACHE)
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    merged = extract(a.cache)
    if len(merged) != 114:
        for k, s in enumerate(merged, 1):
            print(k, s[0], len(s[2]), file=sys.stderr)
        raise SystemExit(f"expected 114 surah headings, found {len(merged)}")
    data = {
        "source": "al-Burhan fi tafsir al-Quran (Mu'assasat al-Bi'tha ed.), "
                  "Word-HTML export at gadir.free.fr/tefsir/al-burhan/01..05.htm",
        "note": "narration text unedited; page headers, footnotes, footnote marks removed",
        "surahs": {str(n): {"name": s[0], "heading": s[1], "items": s[2]}
                   for n, s in enumerate(merged, 1) if s[2]},
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    n_items = sum(len(s["items"]) for s in data["surahs"].values())
    print(f"surahs with virtues: {len(data['surahs'])}/114, narrations: {n_items}")
    print("wrote", a.out, os.path.getsize(a.out), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

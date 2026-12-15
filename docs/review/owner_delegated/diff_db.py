"""Compare two quran.db builds table by table (read-only).

    python3 docs/review/owner_delegated/diff_db.py OLD.db NEW.db [whitelist.tsv] [out.tsv]

Every regular table is compared row by row (FTS shadow tables and meta.built_utc are skipped).
Exit 1 if any row changed or disappeared, or if an added translation row is not in the whitelist,
or if a non-translation table gained rows."""
import sqlite3, sys, csv
old, new = sqlite3.connect(sys.argv[1]), sqlite3.connect(sys.argv[2])
wlp = sys.argv[3] if len(sys.argv) > 3 else "tools/data/review_whitelist.tsv"
out = sys.argv[4] if len(sys.argv) > 4 else None
wl = set()
for ln in open(wlp, encoding="utf-8"):
    if ln.startswith("#") or ln.startswith("source\t") or not ln.strip():
        continue
    src, i = ln.split("\t")[:2]
    wl.add((src, int(i)))
KEY = {"narration_translation": ("burhan", 0), "surah_virtue_translation": ("fadail", 0)}
tabs = [r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE type='table' AND sql NOT LIKE '%VIRTUAL%' ORDER BY name")]
tabs = [t for t in tabs if not any(t.startswith(f + "_") for f in
        [r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE sql LIKE '%VIRTUAL%'")])]
bad, added_rows = 0, []
for t in tabs:
    q = f"SELECT * FROM {t}"
    a = set(old.execute(q).fetchall()); b = set(new.execute(q).fetchall())
    if t == "meta":
        a = {r for r in a if r[0] != "built_utc"}; b = {r for r in b if r[0] != "built_utc"}
    gone, add = a - b, b - a
    if t in ("narration_translation", "surah_virtue_translation", "translation_source"):
        pass
    if t == "translation_source":
        # only narration_count may change (it counts the admitted rows)
        a2 = {r[:-1] for r in a}; b2 = {r[:-1] for r in b}
        ok = a2 == b2
        print(f"{t}: counts {sorted((r[1], r[-1]) for r in a)} -> {sorted((r[1], r[-1]) for r in b)}; other columns same={ok}")
        bad += 0 if ok else 1
        continue
    if t == "meta" or t not in KEY:
        if gone or add:
            # surah/tafsir counters must not change either
            print(f"{t}: CHANGED -{len(gone)} +{len(add)}"); bad += 1
        else:
            print(f"{t}: identical ({len(a)} rows)")
        continue
    src = KEY[t][0]
    keys_a = {r[0] for r in a}
    changed = [r for r in add if r[0] in keys_a]
    notwl = [r for r in add if r[0] not in keys_a and (src, r[0]) not in wl]
    print(f"{t}: {len(a)} -> {len(b)}; gone={len(gone)} changed={len(changed)} added={len(add)} added_not_in_whitelist={len(notwl)}")
    bad += len(gone) + len(changed) + len(notwl)
    added_rows += [(src, r[0]) for r in add]
missing = wl - set(added_rows)
print("whitelist entries not added:", len(missing), sorted(missing)[:20])
if out:
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("source\tid\n")
        for s, i in sorted(added_rows): fh.write(f"{s}\t{i}\n")
print("RESULT:", "OK" if bad == 0 else f"FAIL ({bad})")
sys.exit(1 if bad else 0)

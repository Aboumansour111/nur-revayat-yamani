#!/usr/bin/env python3
"""List narrations with no Persian translation yet (read-only).

    python3 tools/mt/pending.py <quran.db> [--source qummi|burhan] [--limit N] [--max-chars N] > batch.jsonl
One JSON object per line: id, source, surah, ayah_from, ayah_to, arabic. Shortest first.
"""
import argparse, json, sqlite3, sys
ap = argparse.ArgumentParser()
ap.add_argument("db"); ap.add_argument("--source", default="qummi")
ap.add_argument("--limit", type=int, default=40); ap.add_argument("--max-chars", type=int, default=100000)
a = ap.parse_args()
db = sqlite3.connect(a.db)
rows = db.execute("""SELECT n.id, b.surah_id, b.ayah_from, b.ayah_to, n.text FROM narration n
    JOIN tafsir_block b ON b.id=n.block_id JOIN tafsir_source s ON s.id=b.source_id
    WHERE s.code=? AND n.kind='narration' AND n.id NOT IN (SELECT narration_id FROM narration_translation)
    ORDER BY LENGTH(n.text), n.id""", ("ar." + a.source,)).fetchall()
for nid, su, fr, to, t in [r for r in rows if len(r[4]) <= a.max_chars][:a.limit]:
    print(json.dumps(dict(id=nid, source=a.source, surah=su, ayah_from=fr, ayah_to=to, arabic=t), ensure_ascii=False))
print(f"{len(rows)} pending in ar.{a.source}", file=sys.stderr)

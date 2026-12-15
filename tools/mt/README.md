# Machine translations (owner's decision 2026-12-15 09:47)

Narrations with no printed Persian translation get a machine (AI) translation, labelled
«ترجمه‌ی ماشینی (هوش مصنوعی)» under the narration in the app and described in the Sources screen.
Data: `tools/data/machine_translations.json` → build_db.py → translation_source 3 (fa.mt.burhan) / 4 (fa.mt.qummi).

Rules
- Meaning-level Persian of the whole Arabic narration (isnad names may be shortened to «… از امام صادق علیه السلام»),
  nothing added beyond the Arabic, nothing invented. Short glosses stay short.
- Quran quotes are never retyped: write «{1}», «{2}» … for the 1st, 2nd … «{ … }» quote of the Arabic;
  add.py replaces them with the quote exactly as the Arabic has it.
- Narration 8459 is not translated (owner's open decision). Printed translations are never replaced.

Workflow
1. `python3 tools/build_db.py /tmp/q.db --cache <cache> --offline`
2. `python3 tools/mt/pending.py /tmp/q.db --source qummi --limit 60 > batch.jsonl` (shortest first; also `--source burhan`)
3. Write `t.json` = {"<id>": "<Persian with {n}>", …}
4. `python3 tools/mt/add.py /tmp/q.db qummi t.json`
5. Rebuild, `python3 tools/test_build_db.py /tmp/q.db --cache <cache>` → ALL CHECKS PASSED; DB diff must be only
   added narration_translation rows (+ the counters in translation_source / meta); delete app/src/main/assets/quran.db;
   commit, push, check CI (android, build-db).

Parallel work (no merge conflicts): each worker writes its own file `tools/data/machine_translations_<name>.json`
(`python3 tools/mt/add.py /tmp/q.db burhan t.json tools/data/machine_translations_burhan.json`). build_db.py and
test_build_db.py read machine_translations.json plus every machine_translations_*.json. al-Qummi: Hark (main file);
al-Burhan: second worker (machine_translations_burhan.json).

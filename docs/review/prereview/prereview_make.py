"""Write docs/review/prereview_*.tsv (new files; the source TSVs and the DB are not changed).

    QURAN_DB=path/to/quran.db python3 docs/review/prereview/prereview_make.py [out_dir]
"""
import csv, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prereview_burhan, prereview_fadail, prereview_long
from prereview_signals import REV
OUT = sys.argv[1] if len(sys.argv) > 1 else REV

def fmt(x):
    return ("%.2f" % x) if isinstance(x, float) else ("" if x is None else str(x))

def write(name, head, rows):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as fh:
        fh.write("\t".join(head) + "\n")
        for r in rows:
            fh.write("\t".join(fmt(x).replace("\t", " ").replace("\n", " ") for x in r) + "\n")

SIG = ["fa_ar_ratio", "chain_names_own", "chain_names_best_nb", "chain_best_nb_id", "uniq_words_own", "uniq_words_best_nb",
       "uniq_best_nb_id", "arabic_cut", "trailing_verse"]

def sigs(f):
    return [f["ratio"], f["chain_shared_own"], f["chainbest_shared"], f["chainbest_id"], f["uniq_own"], f["uniqmax_nb"],
            f["uniqmax_id"], "yes" if f["ar_trunc"] else "", "yes" if f["trail_q"] else ""]

b = prereview_burhan.run(); v = prereview_fadail.run(); l = prereview_long.run()
write("prereview_burhan_rejected.tsv",
      ["row", "surah", "block_index", "num_global", "num_local", "narration_id", "overlap_own", "overlap_best_neighbour",
       "best_neighbour_id", "suggestion", "signal", "reason"] + SIG,
      [[k + 2] + r[:8] + list(c) + sigs(f) for k, (r, f, c) in enumerate(b)])
def vfix(s):
    return (s.replace("سند هیچ همسایه‌ای", "سند هیچ روایت دیگر فضایل این سوره").replace("روایت همسایه ", "روایت فضیلت seq=")
             .replace("در همسایه", "در روایت‌های دیگر فضایل").replace("بهترین همسایه", "بهترین روایت دیگر"))
write("prereview_fadail_rejected.tsv",
      ["row", "surah", "seq", "overlap_own", "overlap_best_other", "best_other_seq", "suggestion", "signal", "reason"] + SIG,
      [[k + 2] + r[:5] + [c[0], c[1], vfix(c[2])] + sigs(f) for k, (r, f, c) in enumerate(v)])
write("prereview_long_accepted.tsv",
      ["row", "surah", "block_index", "num_global", "num_local", "narration_id", "fa_ar_ratio_src", "suggestion", "signal", "reason"] + SIG,
      [[k + 2] + r[:6] + list(c) + sigs(f) for k, (r, f, c) in enumerate(l)])
for name, d in (("burhan", b), ("fadail", v), ("long", l)):
    print(name, len(d), collections.Counter(x[2][0] for x in d), collections.Counter((x[2][0], x[2][1]) for x in d).most_common())

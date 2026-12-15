# fa.qummi round 5: gap pairs (2026-12-15, owner said «آره» to going over the al-Qummi gaps)

q5.py (QURAN_DB = post-4264496 build): for every al-Qummi block without a row, the unused paragraphs of the
same translation section whose leading Arabic verse quote holds >= 80 % of the block's {…} quote words.
Kept only when exactly one paragraph qualifies for the block and no other rowless block claims that paragraph
(94). The 57 with length ratio 0.7–2.3 were read by hand (q5_read.txt); 45 accepted, 12 rejected
(12611, 12704, 12826, 13101, 13233, 13294, 13316, 13887, 14041, 14255, 14293, 14472: something missing or extra).
From gap5.py / chk5.py (contiguous spans of unused paragraphs): 6 more read by hand and accepted
(14299 paras 31–32, 14463, 14473, 14484, 14514, 14567 one paragraph each); the rest of cands.txt rejected.
Most accepted rows are a verse quote plus a short gloss: review.py's body-overlap test cannot score them
(shared body words 0), so the decision rests on the hand reading. The 37 with ratio outside 0.7–2.3 were not read.
51 rows added to tools/data/manual_pairs.json; no paragraph is split or edited; one paragraph per narration.

Part 2 (owner: «اره، درست کن کار تموم شه»): the 37 ratio outliers and the 12 earlier rejects re-read by hand.
6 accepted (12199, 12757, 13692, 13973, 14366, 14486: verse + its own translation/gloss, nothing from another
verse); the rest rejected: the paragraph also carries the next verse(s) or misses part of the Arabic
(a second narration, an isnad, «قال علي بن إبراهيم …» with a different gloss). Blocks with several candidate
spans in gap5.py stay open: no single one-to-one span can be chosen without splitting a paragraph.

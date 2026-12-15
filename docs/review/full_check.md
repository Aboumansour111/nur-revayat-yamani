# Full translation check — step 2 suspect pairings (2026-12-15)

Review round step 2 checked every manual pairing (3,088 rows: burhan 2,325, qummi 622, virtue 141):

1. **Verbatim check (automated):** every pairing text is a literal substring of the printed book (Burhan: Ghaemiyeh 502511–502519 items; Qummi: Ghaemiyeh 507274 sections; virtues: burhan_virtues_fa rows). Two documented exceptions pass line-by-line: qummi 13296 (lines joined in Arabic narration order, reverse of book order) and qummi 14533–14538 (printed under the surah-97 heading in the book).

2. **Identity + boundary check:** 1,069 pre-existing pairings reviewed in full; 2,019 pairings added in this round boundary-audited. Result: 3,009 ok, **79 suspect** below. No pairing was changed in this round; each suspect lists the reason and a proposed fix for the owner to approve.

## Group A — wrong narration, or printed speaker/narrator differs from the Arabic (31)

The printed text names a different Imam/narrator than the Arabic, or the pairing belongs to another narration. Because printed text is kept verbatim, the fix is normally to revert the narration to machine translation (or, where stated, to pair it with the correct printed item).

### burhan 1093 (surah 2)
- **Reason:** Speaker mismatch: Arabic is Ayyashi from Zurara from Abu Ja'far (Imam al-Baqir), but pair_text opens 'Ayyashi, az Zurara, az Imam Sadiq alayhi al-salam naql shode ast'. Content otherwise matches, but the Imam named in Persian is wrong.
- **Proposed fix:** Correct the opening attribution from 'az Imam Sadiq alayhi al-salam' to 'az Imam Baqir alayhi al-salam (Abu Ja'far)', keeping the remainder from 'naql shode ast: az Imam porsidam: dar mored-e namaz-e muwafaqa...' unchanged; if the printed slice cannot be edited, revert this item to machine translation.

### burhan 1113 (surah 2)
- **Reason:** Speaker differs: Arabic has Hamran ibn A'yan from Abu Ja'far (al-Baqir) in both the narration and the closing Sa'd ibn Abd Allah line, but pair_text names Imam al-Sadiq in both places.
- **Proposed fix:** Revert to machine translation: printed text names Imam al-Sadiq in both the narration and the closing Sa'd ibn Abd Allah line while the Arabic has Abu Ja'far (al-Baqir); the printed attribution cannot be edited under the verbatim rule.

### burhan 1183 (surah 2)
- **Reason:** Speaker mismatch: Arabic has the man hearing Abu al-Hasan (عليه السلام) speak («سمع أبا الحسن يقول»), but pair_text says he heard Abu Abd Allah (Imam Sadiq). Abu al-Hasan is Imam Kazim/Reza, not Imam Sadiq, so the stored pairing misattributes the narration's speaker.
- **Proposed fix:** Keep the same slice (the whole printed item, context idx 1127; boundaries are otherwise exact) but correct «ابو عبد الله علیه السلام» to «ابو الحسن علیه السلام» in pair_text. If the printed text may not be edited, revert this item to machine translation.

### burhan 1571 (surah 3)
- **Reason:** Narrator chain differs: Arabic is al-Sakuni from Ja'far b. Muhammad (Imam al-Sadiq) from his father (Imam al-Baqir), but pair_text renders it as al-Sakuni from Imam Muhammad al-Baqir from his father Imam Zayn al-Abidin — the chain is shifted one generation, so the named narrators are different persons. Matn and boundaries otherwise match.
- **Proposed fix:** Correct the isnad rendering to 'Sakuni, from Ja'far b. Muhammad (Imam al-Sadiq), from his father (Imam al-Baqir)' keeping the matn slice as is; if the printed pairing cannot be emended, revert this item to machine translation.

### burhan 2282 (surah 4)
- **Reason:** Speaker differs: Arabic isnad ends «عن زرارة أو بريد، عن أبي جعفر» (Imam al-Baqir), but pair_text (printed idx461) says «امام صادق علیه السلام فرمود» and inserts «گفتم: در کجای قرآن؟», which is not in the Arabic. Content otherwise matches, but the speaking Imam is wrong.
- **Proposed fix:** Revert id 2282 to machine translation; if the printed text is retained, correct «امام صادق» to «امام باقر (ابوجعفر)» and remove the inserted question «گفتم: در کجای قرآن؟». No boundary change to the printed slice can fix the speaker.

### burhan 2414 (surah 4)
- **Reason:** Printed text identifies «أحدهما» as «امام حسن یا امام حسین»; in this isnad (Ibn Abi Umayr ← one of his companions ← أحدهما) the two are al-Baqir or al-Sadiq. Speaker misidentified in print.
- **Proposed fix:** Revert to machine translation (printed wording cannot be edited).

### burhan 2478 (surah 4)
- **Reason:** Speaker differs and content is altered: Arabic is Zurara and Muhammad ibn Muslim from Abu Ja'far (al-Baqir) opening with the general fear prayer ('idha hadarat al-salat fi al-khawf'), but pair_text attributes it to Imam al-Sadiq and opens with Maghrib specifically ('وقت نماز مغرب فرا رسد'). In the second (Maghrib) section pair_text also drops the second group's two solo rak'as after the imam's salam ('fa-salla rak'a fa-shafa'aha billati salla ma'a al-imam, thumma qama fa-salla rak'a laysa fiha qira'a') and attaches 'no qira'a' to the imam's rak'a instead. Pair_text matches printed item 646 (Sadiq/Maghrib variant), not this Arabic.
- **Proposed fix:** Revert id 2478 to machine translation; do not keep this printed pairing. A corrected printed slice would need Abu Ja'far as speaker, the general-prayer opening, and the omitted solo-rak'a steps restored.

### burhan 2487 (surah 4)
- **Reason:** Speaker differs: Arabic attributes the narration to Abu Ja'far (Imam al-Baqir) via Zurara, pair attributes it to Imam al-Sadiq. Matn otherwise matches ('لو عنى أنها في وقت لا تقبل إلا فيه كانت مصيبة'), but speaker mismatch falls under suspect definition.
- **Proposed fix:** Revert to machine translation: printed text attributes the saying to Imam al-Sadiq while the Arabic has Abu Ja'far (al-Baqir); the printed attribution cannot be edited under the verbatim rule.

### burhan 2489 (surah 4)
- **Reason:** Speaker differs: Arabic attributes the narration to Abu Ja'far (Imam al-Baqir) via Zurara, pair attributes it to Imam al-Sadiq.
- **Proposed fix:** Revert to machine translation: printed text attributes the saying to Imam al-Sadiq while the Arabic has Abu Ja'far (al-Baqir); the printed attribution cannot be edited under the verbatim rule.

### burhan 5256 (surah 12)
- **Reason:** Wrong narration: arabic is Husayn b. Sa'id (al-Tamhis) from Jabir asking Abu Ja'far ما الصبر الجميل (monk story), but pair_text is the Abu Jarud dream-interpretation narration (sun = Rahil, moon = Ya'qub, eleven stars = brothers) — printed item idx2/n2 from the surah opening, unrelated to this arabic.
- **Proposed fix:** Replace pair_text entirely with this narration's printed item (idx105/n2, seen truncated in 5255's context), starting «حسین بن سعید در کتاب تمحیص، از جابر نقل می‌کند که از امام باقر علیه السلام پرسیدم: صبر جمیل چیست؟ فرمود: صبری است که فرد با احدی از مردم، درد دل نمی‌کند.» and ending at its rendering of the final clause «فما شكا شيئا مما أصابه من نوائب الدنيا، إلا أنه قال يوما: إِنَّمَا أَشْكُو بَثِّي وَحُزْنِي إِلَى اللَّهِ وَأَعْلَمُ مِنَ اللَّهِ مَا لاَ تَعْلَمُونَ». Full printed slice must be taken from item idx105/n2 (only its first ~600 chars were in context).

### burhan 5282 (surah 12)
- **Reason:** Printed text inserts «امام علیه السلام فرمود» before the story, attributing the report to an Imam; the Arabic chain ends with Musa b. Sa'id al-Raqashi narrating directly («قال: لما قدم يعقوب على يوسف...») with no Imam in the chain. Speaker/narrator differs.
- **Proposed fix:** Revert to machine translation (printed wording cannot be edited); alternatively keep printed slice only if the inserted attribution is removed from the pairing text.

### burhan 5283 (surah 12)
- **Reason:** Speaker mismatch: Arabic says Isma'il ibn al-Fadl asked Ja'far ibn Muhammad (Imam al-Sadiq) ('قلت لجعفر بن محمد'), but pair_text says he asked Imam al-Baqir ('به امام باقر علیه السلام عرض کردم'). Content and boundaries otherwise match this narration.
- **Proposed fix:** Revert to machine translation; the printed pairing misattributes the speaker (Imam al-Baqir instead of Ja'far ibn Muhammad / Imam al-Sadiq).

### burhan 6567 (surah 18)
- **Reason:** Speaker differs at the close: Arabic says «ثم قال: أبو جعفر (عليه السلام): يا جابر، و هل تدري من المنتصر و السفاح؟» (Imam al-Baqir), but pair_text says «آن گاه امام صادق علیه السلام فرمود: ای جابر! آیا می‌دانی منتصر و سفّاح کیانند؟» (Imam al-Sadiq). Boundaries and rest of content otherwise match.
- **Proposed fix:** Correct the speaker name in the closing sentence: replace «آن گاه امام صادق علیه السلام فرمود» with «آن گاه امام محمد باقر (ابوجعفر) علیه السلام فرمود»; keep the rest of the slice unchanged (start «عیاشی از جابر نقل کرده است» to end «صلوات الله علیهما هستند»).

### burhan 6665 (surah 18)
- **Reason:** Speaker differs: Arabic is Abu Basir from Abu Jafar (Imam al-Baqir), pair attributes the narration to Imam al-Sadiq. Content otherwise matches (Dhul-Qarnayn not a prophet, struck on both sides, choice of the docile cloud, being his own messenger).
- **Proposed fix:** Revert to machine translation: printed text attributes the narration to Imam al-Sadiq while the Arabic has Abu Basir from Abu Ja'far (al-Baqir); the printed attribution cannot be edited under the verbatim rule.

### burhan 7014 (surah 21)
- **Reason:** Speaker differs: Arabic has Jaber al-Ju'fi hearing Abu Jafar (Imam Muhammad al-Baqir), but the pair renders the speaker as Imam Jafar al-Sadiq (Abu Abdallah). Isnad and content otherwise match.
- **Proposed fix:** Correct the speaker in pair_text to Imam Muhammad al-Baqir (Abu Jafar), keeping the rest unchanged; if the printed wording must stay verbatim, revert this item to machine translation.

### burhan 7107 (surah 21)
- **Reason:** Pair translates a fuller recension than the stored Burhan Arabic: it adds blocks absent from the Arabic ("I am the friend of your friends and enemy of your enemies"; "whoever loves you has loved me..."; "you are Amir al-Mu'minin and leader of the radiant-faced"; "you and your Shia are sought in the mawqif..." with an expanded angels/guardians passage) and drops Arabic blocks ("your Shia who fear Allah in secret and advise Him openly"; "your Shia who vie in degrees, meeting Allah with no sin upon them"; and "I seek forgiveness for their bad deeds" in the weekly-deeds passage).
- **Proposed fix:** Revert this pairing to a machine translation of the stored Burhan Arabic text; the printed text alone cannot cover the dropped lines, so re-slicing it would still leave gaps.

### burhan 7735 (surah 25)
- **Reason:** Speaker mismatch: Arabic attributes the saying to Abu Jafar (Imam Baqir), pair attributes it to Imam Sadiq; pair also adds glosses absent from the Arabic (the first one as speaker, wilaya as subject of ja'ani, al-shaytan = the second).
- **Proposed fix:** Revert id 7735 to machine translation; do not keep the printed pair unless corrected to Abu Jafar (Imam Baqir) with the added glosses removed.

### burhan 7786 (surah 25)
- **Reason:** Speaker differs: Arabic attributes the saying to Abu Abd Allah (Imam al-Sadiq in al-Tabarsi's usage), but pair_text attributes it to Imam Husayn (از امام حسین).
- **Proposed fix:** Revert to machine translation, or correct the attribution to Abu Abd Allah / Imam al-Sadiq if emending the printed text is allowed.

### burhan 7787 (surah 25)
- **Reason:** Speaker differs: Arabic has Abu Jarud narrating from Abu Ja'far (Muhammad al-Baqir), but pair_text says از امام جعفر (Ja'far al-Sadiq).
- **Proposed fix:** Revert to machine translation, or correct the speaker to Imam al-Baqir (Abu Ja'far) if emending the printed text is allowed.

### burhan 7791 (surah 25)
- **Reason:** Speaker differs: Arabic has Abd Allah ibn Aban asking 'أبا الحسن الأول' (Musa al-Kazim), but pair_text says 'از امام علی علیه السلام ... پرسیدم'. The rest of the chain and content match, but the answering Imam is misidentified.
- **Proposed fix:** Revert to machine translation; the printed slice boundaries otherwise match this narration, but the wrong Imam name cannot be fixed by re-slicing.

### burhan 7800 (surah 25)
- **Reason:** Speaker differs: Arabic chain ends 'عن أبي جعفر' (Muhammad al-Baqir) and the man addresses him, but pair_text says 'به امام جعفر صادق علیه السلام گفتم' (Ja'far al-Sadiq). Chain otherwise matches, but the speaking Imam is misidentified.
- **Proposed fix:** Revert to machine translation; the printed slice boundaries otherwise match this narration, but the wrong Imam name cannot be fixed by re-slicing.

### burhan 8041 (surah 27)
- **Reason:** Narrator differs: Arabic chain has 'عن عبد الرحمان بن كثير، عن أبي عبد الله، قال: قال أبو جعفر' (Sadiq reporting Baqir), but pair_text renders Abu Abd Allah as 'از امام باقر علیه السلام روایت کرد که آن حضرت فرمود: ابو جعفر باقر علیه السلام فرموده است', collapsing Sadiq into Baqir and duplicating him. Inner content (Amir al-Mu'minin to Abu Abd Allah al-Jadali) matches, but the immediate narrator is misidentified.
- **Proposed fix:** Revert to machine translation; the printed slice boundaries otherwise match this narration, but the wrong narrator name cannot be fixed by re-slicing.

### burhan 8099 (surah 28)
- **Reason:** Speaker differs: Arabic has Abu Basir narrating from Abu Ja'far (Imam al-Baqir), but pair_text says «او از امام صادق علیه السلام» (Imam al-Sadiq). Isnad otherwise (Tabarsi, Abu Basir) and the Musa content match, so the slice is the right printed item but the Imam is misidentified.
- **Proposed fix:** Keep the slice but correct the speaker: replace «و او از امام صادق علیه السلام» with «و او از امام باقر علیه السلام (ابو جعفر)». If the printed text must remain verbatim, revert this item to machine translation.

### burhan 8118 (surah 28)
- **Reason:** Isnad narrator differs: Arabic chain begins Sahl ibn Ziyad al-Adami, pair gives Hasan ibn Ziyad Adami. Speaker (Abu Said al-Madaini questioning Imam al-Sadiq), book (al-Ikhtisas), question and answer text otherwise match exactly.
- **Proposed fix:** Revert to machine translation: printed isnad gives Hasan ibn Ziyad al-Adami while the Arabic has Sahl ibn Ziyad al-Adami; the printed name cannot be edited under the verbatim rule.

### burhan 8124 (surah 28)
- **Reason:** Speaker differs: Arabic chain ends «عن محمد بن الفضيل، عن أبي الحسن» (Abu al-Hasan, i.e. Imam al-Kazim in this chain), but pair_text says «از محمد بن فضیل، از امیر المؤمنین علیه السلام» (Amir al-Mu'minin). Content (اتخذ دينه هواه) matches, so the slice is right but the Imam is misidentified.
- **Proposed fix:** Keep the slice but correct the speaker: replace «از امیر المؤمنین علیه السلام» with «از ابو الحسن (امام کاظم) علیه السلام». If the printed text must remain verbatim, revert this item to machine translation.

### burhan 8126 (surah 28)
- **Reason:** Speaker differs: Arabic has Abdullah ibn Jundub asking Abu al-Hasan («سألت أبا الحسن», Imam al-Kazim), but pair_text says «از امیر المؤمنین علیه السلام درباره... پرسیدم». Isnad and the answer (إمام بعد إمام) match, so the slice is right but the Imam asked is misidentified.
- **Proposed fix:** Keep the slice but correct the speaker: replace «از امیر المؤمنین علیه السلام درباره» with «از ابو الحسن (امام کاظم) علیه السلام درباره». If the printed text must remain verbatim, revert this item to machine translation.

### burhan 8130 (surah 28)
- **Reason:** Speaker differs: Arabic has Abdullah ibn Jundub asking Abu al-Hasan («سألت أبا الحسن», Imam al-Kazim), but pair_text says «از امیر المؤمنین علیه السلام درباره... پرسیدم». Isnad (Ibn Shahrashub, Ibn Jundub) and the answer (إمام بعد إمام) match, so the slice is right but the Imam asked is misidentified.
- **Proposed fix:** Keep the slice but correct the speaker: replace «از امیر المؤمنین علیه السلام درباره» with «از ابو الحسن (امام کاظم) علیه السلام درباره». If the printed text must remain verbatim, revert this item to machine translation.

### burhan 8575 (surah 33)
- **Reason:** Pair belongs to a different narration: it is the Thalabi chain via Abu Hamra (nine months in Medina; the Prophet coming each morning to the door of Ali and Fatima and reciting 33:33), whereas the Arabic is the Ibn Babawayh chain via Mina, mawla of Abd al-Rahman b Awf, from Abd Allah b Masud addressing the Prophet about verse 33:33 (a fragment ending at the verse). Isnad, narrator, opening and content all differ; only the quoted verse is shared. The pair text is printed item idx114 n51, a neighbouring Thalabi narration.
- **Proposed fix:** Remove this manual pairing and revert id 8575 to machine translation of the Ibn Babawayh / Ibn Masud Arabic fragment. Do not use the pair text beginning «ثعلبی، از ابو عبد الله، از ابو سعید احمد بن علی بن عمر بن حبش رازی...» (that belongs to the Abu Hamra narration). If a printed slice is later located, it must begin with the Ibn Babawayh isnad (علی بن احمد الدقاق، حمزة بن القاسم، ابو الحسن علی بن الجنید رازی، ابو عوانه، الحسن بن علی، عبد الرزاق، مینا، عبد الله بن مسعود) and stop at the fragment's verse boundary.

### burhan 9885 (surah 47)
- **Reason:** Wrong narration: pair_text is a verbatim duplicate of id 9882 (مثل الجنة التي وعد المتقون, musk-scented wine, rivers of milk/honey for God's friends), whereas this arabic is ثم ضرب لأعدائه مثلا: كمن هو خالد في النار وسقوا ماء حميما فقطع أمعاءهم, then ومنهم من يستمع إليك... نزلت في المنافقين من أصحاب رسول الله... أولئك الذين طبع الله على قلوبهم واتبعوا أهواءهم. No part of the stored pair translates this arabic.
- **Proposed fix:** Replace the whole pair_text with printed item idx=24 n=1: start «علی بن ابراهیم قمی گفت: خداوند سپس برای دشمنانش مثالی می‌زند و می‌فرماید: كمن هو خالد في النار وسقوا ماء حميما فقطع أمعاءهم» یعنی کسانی که در بهشت هستند با دوزخیان هیچ شباهتی ندارند؛ همچنان که دوستان خداوند با دشمنان او هیچ تشابهی ندارند. خداوند آیه فوق را در باره آن دسته از یاران منافق رسول خدا صلی الله علیه و آله و سلم و همه کسانی نازل کرد که هر گاه چیزی را شنیدند، بدان ایمان نمی‌آورند و هر گاه از آن مجلس خارج شدند به مؤمنان می‌گویند: محمد اخیراً چه گفته است؟ and end «خداوند فرموده است: أولئك الذين طبع الله على قلوبهم واتبعوا أهواءهم».

### burhan 10784 (surah 62)
- **Reason:** Speaker misidentified in the closing Saffar cross-reference: Arabic has Ja'far ibn Muhammad al-Sufi saying 'sa'altu Aba Ja'far ... wa dhakara al-hadith' (the same Abu Ja'far Muhammad ibn Ali al-Rida, Imam al-Jawad, named in the first chain), but pair_text glosses him as 'Muhammad Baqir'. The slice itself is the right printed item (idx1) and the added verse 'li-tundhira umm al-qura' merely completes the citation left at the colon in the stored Arabic, but the Imam asked in the second chain is wrong.
- **Proposed fix:** Keep the slice boundaries; correct the closing gloss 'az Muhammad Baqir alayhi al-salam su'al kardam' to 'az Abu Ja'far Muhammad ibn Ali al-Rida (Imam al-Jawad) alayhi al-salam su'al kardam'. If the printed text must remain verbatim, revert id 10784 to machine translation.

## Group B — slice boundaries (31)

The pairing is the right narration but the slice includes neighbouring material or stops short of the Arabic unit's own boundary. Fixes re-cut the slice at the stated wording; the text stays verbatim printed.

### burhan 421 (surah 2)
- **Reason:** End mismatch: the narration's quoted text closes at «و آنها، امت میانه و بهترین امت هستند که به سود انسان‌ها آفریده شده‌اند».» The stored Arabic then appends the next verse heading (2:143) plus the compiler cross-reference «قد تقدم من تفسير هذه الآية في قوله تعالى:». pair_text includes the 2:143 heading (next-section material beyond the narration's closing quote) but omits the cross-reference sentence, so it matches neither the narration boundary nor the full stored Arabic unit.
- **Proposed fix:** End the slice at «و آنها، امت میانه و بهترین امت هستند که به سود انسان‌ها آفریده شده‌اند».» and remove the trailing «...وَمَا جَعَلْنَا الْقِبْلَةَ...» heading (consistent with slices that stop before the next verse heading). Alternative if the full stored Arabic unit must be covered: extend the slice past the heading to include the printed completion of «قد تقدم من تفسير هذه الآية في قوله تعالى:».

### burhan 2761 (surah 5)
- **Reason:** Pair_text includes material absent from this Arabic: after the washing-method answer it inserts a dialogue 'گفتم: یک بار؟ فرمود: وی دو بار انجام می‌داد' ('I said: once? He said: he used to do it twice') which has no counterpart in the Arabic, where the next exchange is directly 'qultu: yaruddu al-sha'r?'. This is added neighbouring/variant material inside the pairing, so boundaries/coverage are not clean.
- **Proposed fix:** Delete the inserted sentence 'گفتم: یک بار؟ فرمود: وی دو بار انجام می‌داد' from pair_text (the remainder matches the Arabic), or revert id 2761 to machine translation if the printed slice must stay verbatim.

### burhan 2976 (surah 5)
- **Reason:** Pair includes the preceding snake-episode half of the Abu Rafi' hadith (Prophet asleep, snake in corner, kill it, 'every prophet has an amin'), absent from this Arabic item which begins at 'fa-lamma baya'a al-nas Aliyyan ba'da Uthman'; merged printed item covering the previous segment plus this one.
- **Proposed fix:** Slice pair from 'goft: pas zamani ke mardom ba'd az Uthman ba Ali bay'at kardand' to the end; assign the snake-episode opening to the preceding segment.

### burhan 2979 (surah 5)
- **Reason:** Pair overruns the Arabic ending 'thumma qara'a:' by adding the full verse 5:56 and the Hassan b. Thabit poem; the poem is a following distinct block not in this narration.
- **Proposed fix:** Trim pair after completing 'thumma qara'a' with verse 5:56; remove the Hassan poem block.

### burhan 3358 (surah 6)
- **Reason:** Dropped opening: stored Arabic begins «ابن الفارسي في (روضة الواعظين) وغيره: روي عن مجاهد عن أبي عمرو وأبي سعيد الخدري قالا:» but pair_text starts directly at «و شما دانسته‌اید که فرعون، موسی بن عمران...» (و علمتم), omitting the isnad line. End matches exactly.
- **Proposed fix:** Prepend to pair_text: «ابن فارسی در «روضة الواعظین» و غیر آن، از مجاهد، از ابو عمرو و ابو سعید خدری روایت کرده است که گفتند:» so it starts «ابن فارسی در «روضة الواعظین» و غیر آن، از مجاهد، از ابو عمرو و ابو سعید خدری روایت کرده است که گفتند: و شما دانسته‌اید که فرعون، موسی بن عمران علیه السلام را تعقیب می‌کرد...». Do not add the longer printed preamble (Salman/Abu Dharr scene) since it is not in the stored Arabic.

### burhan 4378 (surah 9)
- **Reason:** Footnote intrusion inside the slice: «3) 3 ـ کافی، ج 3، ص 566، ح 3 .» is embedded mid-sentence between «اما آن را» and «سوزاندند», splitting the narration text.
- **Proposed fix:** Delete exactly «3) 3 ـ کافی، ج 3، ص 566، ح 3 .» so the sentence reads «و کتابی داشتند اما آن را سوزاندند، و پیامبرشان کتابی را برای آنان آورد که بر دوازده هزار تکه پوست گاو نوشته شده بود.» Start and end otherwise unchanged.

### burhan 7080 (surah 21)
- **Reason:** Arabic is a fragment ending mid-narration at 'fa-stajaba Allahu lahu, wa qala ta'ala:' (then God answered him and said:). Pair continues far beyond that point: it supplies the al-Saffat verse 'fa-lawla annahu kana min al-musabbihin...', Ma'mun's praise 'Afarin bar to, ay Aba Hasan', and then whole neighbouring printed narrations numbered 3, 4, 5 and 6 (the Abu al-Salt/Rida infallibility narration, the Umm Salama night-prayer narration, Abu al-Jarud/Baqir gloss, and the Khurasani child narration) plus the next verse heading (Zakariyya 89-90). Pair also expands the opening with dialogue ('Ari, payambaran ma'sumand. Ma'mun goft: in aya ra barayam tozih bedeh...') absent from the DB Arabic opening 'fima sa'alahu al-Ma'mun 'an 'isma, qala al-Rida: dhalika Yunus'.
- **Proposed fix:** Truncate the slice at the Arabic fragment's end: keep the pair only up to '...sepasa Khodavand be u pasokh goft va farmud:' (corresponding to 'fa-stajaba Allahu lahu, wa qala ta'ala:') and delete everything from '«FA-LAWLA ANNAHU KANA MIN AL-MUSABBIHIN...»' to the end of the pair (including 'Ma'mun goft: Afarin...' and items 3-6). For strict coverage of the DB Arabic opening, also replace the inserted opening dialogue with a machine translation of 'fima sa'alahu al-Ma'mun 'an 'isma, qala al-Rida: dhalika Yunus ibn Matta'.

### burhan 7674 (surah 24)
- **Reason:** Boundary splice across two printed narrations: pair_text joins the Barqi saying (printed n7, context idx180: isnad + «لَيْسَ عَلَيْكُمْ جُنَاحٌ» + 'بإذن، وبغير إذن') to the tail of the following Ali ibn Ibrahim brotherhood narration (printed n8, context idx181). The second paragraph, from «و بدین صورت امیر مؤمنان از این برخورد پیامبر صلی الله علیه و آله و سلم خوشحال و مسرور گشت» to «چه صاحب خانه حضور داشته باشد و چه حضور نداشته باشد», renders «فاستبشر أمير المؤمنين بذلك، فكان بعد ذلك إذا بعث رسول الله أحدا من أصحابه في غزاة... إذا ملكتم مفاتحه», whose «بذلك» refers to the brotherhood declaration in n8, not to anything in the Barqi narration. The stored arabic record carries the same splice, so the arabic record itself needs splitting/trimming as well.
- **Proposed fix:** End pair_text at «این کار چه با اجازه باشد و چه بی‌اجازه.» and remove the entire second paragraph beginning «و بدین صورت امیر مؤمنان از این برخورد پیامبر صلی الله علیه و آله و سلم خوشحال و مسرور گشت. بعد از این پیوند برادری، هر گاه رسول خدا صلی الله علیه و آله و سلم یکی از اصحابش را به جنگ می فرستاد...» through «...چه صاحب خانه حضور داشته باشد و چه حضور نداشته باشد.» That passage belongs to the next narration (Ali ibn Ibrahim, brotherhood/keys) and should be covered under that narration's pairing; correspondingly trim/split the stored arabic record so 7674 ends at «بإذن، و بغير إذن».

### burhan 7940 (surah 26)
- **Reason:** Pair includes the preceding segment of the hadith that is not in this Arabic unit: the Arabic begins 'قال رسول الله: ثم قال: من فارق عليا بعدي...' (the 'ثم قال' unit), but pair_text first gives the earlier segment beginning 'هر کس که می خواهد به دین من چنگ زند و بعد از من بر کشتی نجات سوار شود...' through '...گویی با من چنین کرده است.' before reaching 'ایشان سپس فرمودند: هر کس که بعد از من علی علیه السلام را ترک گوید...'.
- **Proposed fix:** Re-slice: keep the opening isnad through 'رسول خدا صلی الله علیه و آله و سلم فرمودند:' and then continue directly from 'ایشان سپس فرمودند: هر کس که بعد از من علی علیه السلام را ترک گوید، در روز قیامت مرا نمی بیند...' to the end '«وَسَیَعْلَمُ الَّذِینَ ظَلَمُوا أَیَّ مُنقَلَبٍ یَنقَلِبُونَ».' Delete the segment from 'هر کس که می خواهد به دین من چنگ زند' through 'گویی با من چنین کرده است.'

### burhan 8852 (surah 35)
- **Reason:** Boundary bleed at end: after the narration's true ending («ابن بابویه این حدیث را در کتاب فقیه نیز به صورت مرسل از امام صادق علیه السلام آورده است.») pair_text appends the next section's verse heading «وَأَقْسَمُوا بِاللَّهِ جَهْدَ أَیْمَانِهِمْ لَئِن جَاءهُمْ نَذِیرٌ...أَجَلٍ مُسَمًّی فَإِذَا جَاء أَجَلُهُمْ فَإِنَّ اللَّهَ کَانَ بِعِبَادِهِ بَصِیرًا», which is not in the arabic (arabic ends «و روى ابن بابويه الحديث الأخير في (الفقيه) أيضا، مرسلا عن الصادق»).
- **Proposed fix:** End pair_text at «...به صورت مرسل از امام صادق علیه السلام آورده است.» and delete the trailing verse block «وَأَقْسَمُوا بِاللَّهِ جَهْدَ أَیْمَانِهِمْ...بِصِیرًا» (next section heading).

### burhan 8940 (surah 37)
- **Reason:** Boundary bleed at start: pair_text includes two preceding printed narrations before the target - item 4 (Ali ibn Ibrahim Mi'raj/Isma'il Khatfa narration) and item 5 (Ali ibn Ibrahim gloss on 'min tinin lazib') - before reaching item 6, the Muhammad ibn Ya'qub tinat narration that matches the arabic.
- **Proposed fix:** Start pair_text at '6) محمّد بن یعقوب، از محمّد بن یحیی، از محمّد بن حسن، از نضر بن شعیب، از عبد الغفّار جازی...' and keep the current ending '...سرنوشت مستضعفان بسته به خواست خداست.' Delete everything before that point (the Mi'raj narration and the 'طینٍ لَّازِبٍ یعنی به دست می چسبد' gloss).

### burhan 9530 (surah 42)
- **Reason:** Pair over-covers the stored Arabic fragment: the Arabic contains only the isnad (al-Himyari … Harun b. Muslim, Mas'ada b. Sadaqa) and Abu Abd Allah's words 'fa-wa'llah ma wafa biha illa sab'at nafar' with the list of seven, plus al-Mufid's parallel isnad in al-Ikhtisas; the pair prepends a long preceding story (the Prophet asking the people over three days, the revelation of 'illa al-mawadda fi'l-qurba', their assent) that is absent from this Arabic entry.
- **Proposed fix:** Trim the pair to the fragment: keep the isnad head 'عبدالله بن جعفر حمیری با سند از هارون بن مسلم روایت می‌کند که مسعده بن صدقه از امام جعفر صادق علیه السلام روایت می‌کند که فرمود:' then continue from 'به خدا قسم! از میان آنها جز هفت نفر کسی بدان عمل نکرد' through the list of seven and the closing al-Mufid isnad to the end; delete the segment from 'زمانی که آیه «قُل لا أَسْأَلکُمْ…» بر پیامبر نازل شد' through 'آنها گفتند: آری! بدان عمل می‌کنیم.'

### burhan 9865 (surah 47)
- **Reason:** Dropped ending: pair ends at «وأن الذين آمنوا اتبعوا الحق من ربهم» but the arabic continues with the trailing verse heading قوله تعالى: كذلك يضرب الله للناس أمثالهم – إلى قوله تعالى – ولو يشاء الله لانتصر منهم [3-4], which the pair omits entirely (cf. 9868/9884, where the trailing قوله heading is retained).
- **Proposed fix:** Append the trailing heading after «وأن الذين آمنوا اتبعوا الحق من ربهم». so the pair ends: «كذلك يضرب الله للناس أمثالهم... ولو يشاء الله لانتصر منهم» (full range: كذلك يضرب الله للناس أمثالهم * فإذا لقيتم الذين كفروا فضرب الرقاب حتى إذا أثخنتموهم فشدوا الوثاق فإما منا بعد وإما فداء حتى تضع الحرب أوزارها ذلك ولو يشاء الله لانتصر منهم).

### burhan 10338 (surah 54)
- **Reason:** The narration itself matches (Ali ibn Ibrahim... Muhammad ibn al-Fudayl, from Abu Hamza, from Abu Ja'far/Baqir: 'fi batn al-Qur'an kadhdhabu bi'l-awsiya' kullihim'), but the slice overruns the Arabic ending by appending the next verse-section heading '«Yawma yushabuna fi al-nari 'ala wujuhihim dhuqu massa saqar... maq'adi sidqin 'inda malikin muqtadir»' (Qamar 48-55), which is not part of this narration.
- **Proposed fix:** End the slice at '...dar batn-e Qur'an hame-ye awsiya ra takdhib kardand.' and delete the trailing verse heading from '«Yawma yushabuna fi al-nari...' to '...malikin muqtadir»'.

### burhan 11655 (surah 89)
- **Reason:** Arabic is isnad-only, ending at '...'an Jabir, 'an Abi Ja'far (al-Baqir), qala:' with no narration body. Pair continues with the full narration body (the Prophet reporting Gabriel: hellfire brought with a thousand reins, the sirat with three bridges, 'inna rabbaka la-bi'l-mirsad', people falling like moths), i.e. material beyond the Arabic fragment's end.
- **Proposed fix:** Keep only the isnad portion, ending at '...az Hazrat-e Imam Muhammad Baqir 'alayhi al-salam revayat karde ast ke ishan farmud:' and delete everything from 'Rasul Khoda salla Allahu 'alayhi wa alihi wa sallam farmud: Jibra'il Ruh al-Amin mara khabar dad:' to the end of the pair; alternatively revert this fragment to machine translation.

### burhan 11792 (surah 96)
- **Reason:** Arabic consists of the isnad ending '...'an Abi Ja'far, qala:' followed by the author's cross-reference line 'qultu: taqaddama babun fi muqaddimat al-kitab fi awwal ma nazala min al-Qur'an' (a chapter on the first revelation already appeared in the introduction); the narration body is not given. Pair instead supplies the full body (Gabriel descending with 'Iqra' bi-smi rabbika...', 'allama al-insana ma lam ya'lam' glosses) and drops the author's final cross-reference line entirely.
- **Proposed fix:** Revert to machine translation, since the printed slice contains no segment matching the Arabic's final line. If the printed isnad is retained, keep it only up to '...az Hazrat-e Imam Muhammad Baqir 'alayhi al-salam revayat karde ast ke ishan farmud:', delete the body from 'Jibra'il 'alayhi al-salam bar Hazrat-e Muhammad... nazil shod' to the end ('...pish az an.'), and append a translation of 'qultu: taqaddama babun fi muqaddimat al-kitab fi awwal ma nazala min al-Qur'an'.

### burhan 11937 (surah 110)
- **Reason:** Arabic gives only the first isnad ending '...'an jaddihi, qala:' and then the note 'wa rawahu al-Mufid fi Amalih... wa saqa al-hadith ila akhirih' (al-Mufid also narrated it and gave the hadith to its end) without quoting the body. Pair inserts the entire body between 'farmud:' and the Mufid note: the Nasr revelation dialogue with Ali, the fitna/jihad discussion, the martyrdom promise and 'al-'adl minna' ending, none of which is in the Arabic field.
- **Proposed fix:** Delete the inserted body from 'Hangami ke «Idha ja'a nasr Allahi wa'l-fath» bar Rasul Khoda... nazil shod' through '...Khoda ra sepas baraye an che az fazl-e khod be ma bakhshid.' so the slice reads: first isnad ending '...revayat karde ast ke ishan farmud:' immediately followed by the closing sentence 'va Shaykh Mufid dar Amali, az Abu Hasan Ali ibn Bilal Muhallabi, az Abu Abbas Ahmad ibn Husayn Baghdadi niz hamin hadith ra ta be payan revayat karde ast.'

### burhan 11995 (surah 113)
- **Reason:** Pair ends with the printed compiler's trailing sentence «سپس همان حدیث را تا به آخر ذکر کرده است», which has no counterpart in the Arabic (Arabic ends at «ليستخرج ذلك من بئر ذروان»); also «فأقرا بهما في المكتوبة» is rendered «در قرآن بخوانم» (should be: in the obligatory prayer).
- **Proposed fix:** Trim the final sentence «سپس همان حدیث را تا به آخر ذکر کرده است» from the slice so it ends at «...از چاه ذروان بیرون آورد»; if the «في المكتوبة» rendering is judged material, revert to machine translation.

### qummi 12585 (surah 8)
- **Reason:** Pair starts at «سپس خداوند این آیه را نازل فرمود» (= فأنزل الله في ذلك) and drops the Arabic opening clause «قال غفرانك اللهم» that precedes it; غفرانك appears in the pair only later, rendering the second occurrence «حين قال غفرانك اللهم» («در این هنگام: گفت خدایا او را بیامرز»).
- **Proposed fix:** Begin the pair with a rendering of the opening clause before «سپس خداوند این آیه را نازل فرمود», e.g. prepend «گفت: خدایا، آمرزش تو را می‌خواهم؛» — the printed text has no separate sentence there (its only غفرانك rendering is the later حين قال clause), so the opening must be supplied rather than merely re-cut.

### qummi 12704 (surah 10)
- **Reason:** Pair ends at «این آیات از محکمات است.» rendering only «فإنه محكم», but the Arabic narration continues with the tail «رجع إلى رواية علي بن إبراهيم بن هاشم قال» which has no rendering anywhere in pair_text or context; the ending of the stored Arabic is dropped.
- **Proposed fix:** Keep start «ألا إِنَّ لِلَّهِ مَا فِي السَّمَاوَاتِ وَالْأَرْضِ»; correct end must extend past «این آیات از محکمات است.» to include a rendering of the missing Arabic tail «رجع إلى رواية علي بن إبراهيم بن هاشم قال» (return to the narration of Ali ibn Ibrahim ibn Hashim, he said) — no printed Persian wording for it exists in pair_text/context, so either append its translation there or reassign that Arabic tail to narration 12705 as its heading.

### qummi 13294 (surah 25)
- **Reason:** End bleed: Arabic ends at the second أثام gloss «وادياً في جهنم يقال له آثام», but pair_text continues with «سپس خداوند عزوجل استثنا قرار داده و می فرماید: إِلاّ مَنْ تَابَ وَ آمَنَ وَ عَمِلَ عَمَلاً صَالِحاً فَأُولَئِكَ يُبَدِّلُ اللّهُ سَيِّئَاتِهِمْ حَسَنَاتٍ. مگر کسانی که توبه کنند، و عمل صالح انجام دهند، پس این ها هستند که خداوند گناهان شان را به حسنات و نیکی مبدل می کند.» That استثنا segment renders «ثم استثنى عز وجل فقال: إلا من تاب وآمن وعمل عملاً صالحاً فأولئك يبدل الله سيئاتهم حسنات» in neighbouring narration 13295, where it is also correctly included.
- **Proposed fix:** Keep start «وَ الَّذِينَ لا يَدْعُونَ مَعَ اللَّهِ إِلَهَا آخَرَ وَلَا يَقْتُلُونَ النَّفْسَ الَّتِي حَرَّمَ اللّهُ إِلاّ بِالْحَقِّ وَلا يَزْنُونَ وَ مَنْ يَفْعَلْ ذَلِكَ يَلْقَ أَثاماً می فرمایند: اثام درّه ای از درّه های جهنّم است» and end at «وَ الَّذِينَ لَا يَدْعُونَ مَعَ اللَّهِ إِلَهَا آخَرَ - تا - يَلْقَ أَثاماً می فرماید: در جهنم درّه ای به نام أثام است». Delete everything from «سپس خداوند عزوجل استثنا قرار داده و می فرماید:» to the current end «به حسنات و نیکی مبدل می کند.» (belongs to 13295).

### qummi 13313 (surah 26)
- **Reason:** Boundary bleed at end: Arabic ends at لما رأوا ذلك after فألقي السحرة ساجدين, but pair_text continues with the next narration's (13314) opening material و گفتند: آمَنَّا بِرَبِّ الْعَالَمِينَ * رَبِّ مُوسى وَ هَارُونَ and its translation, which Arabic 13313 does not contain.
- **Proposed fix:** End pair_text at «که تمام جادوگران با دیدن آن به سجده افتادند» and delete everything from «و گفتند: آمَنَّا بِرَبِّ الْعَالَمِينَ» through «خداوند موسی و هارون است». Keep start as «خداوند می فرماید: فَأُلْقِيَ السَّحَرَةُ سَاجِدِینَ».

### qummi 13353 (surah 27)
- **Reason:** Start bleed: after the vv.30-31 heading the Persian body opens with the translation of v.29 («اى بزرگان لشگر من! نامه ای مُهر و موم شده به سوی من انداخته شده است» = قالت يا أيها الملأ إني ألقي إلي كتاب كريم), which belongs to the preceding narration; this Arabic starts at {إنه من سليمان...}.
- **Proposed fix:** Start the Persian body at «که آن نامه از جانب سلیمان است» (keep the إِنَّهُ مِنْ سُلَيْمَانَ... heading); drop «اى بزرگان لشگر من! نامه ای مُهر و موم شده به سوی من انداخته شده است» before it. End unchanged at «مراد از أَلاّ تَعْلُوا عَلَيَّ یعنی در مقابل من تكبر مورزید».

### qummi 13815 (surah 42)
- **Reason:** Boundary bleed: slice continues past the Arabic end وإن شاء ترك and includes «و اگر خواست بر آن جزا داده می شود», the translation of جزى ذلك, which opens the next narration (13816).
- **Proposed fix:** End the slice at «...و اگر خواست ببخشد» (the rendering of وإن شاء ترك); delete «و اگر خواست بر آن جزا داده می شود» from this slice.

### qummi 13816 (surah 42)
- **Reason:** Dropped opening: Arabic begins جزى ذلك فقال, but the slice starts directly at وَ جَزَاءُ سَيِّئَةِ, omitting the جزى ذلك فقال clause (its rendering sits at the end of 13815's slice and «چنان که خداوند فرمود:» is in neither slice).
- **Proposed fix:** Start the slice at «و اگر خواست بر آن جزا داده می شود چنان که خداوند فرمود: وَ جَزَاءُ سَيِّئَةِ سَيِّئَةٌ مِثْلُها...», i.e. prepend «و اگر خواست بر آن جزا داده می شود چنان که خداوند فرمود:» before وَ جَزَاءُ.

### qummi 14533 (surah 98)
- **Reason:** Boundary bleed at the start: pair_text prepends the whole surah block — Arabic verses 1-8 and the numbered Persian translation of verses 1-8 — before this narration's commentary; verses 2-8 belong to later narrations, not to this verse-1 narration.
- **Proposed fix:** Start at the commentary line «لَمْ يَكُنِ الَّذِينَ كَفَرُوا مِنْ أَهْلِ الْكِتَابِ وَ الْمُشْرِكِينَ يعنى قريش» and keep through «مراد از البینة محمد رسول خدا صلی اللّه علیه و آله و سلم می باشد»; delete the preceding surah verse block and numbered translation.

### qummi 14534 (surah 98)
- **Reason:** Severe boundary bleed: pair_text includes verses 4-8, the numbered translation of verses 1-8, and the entire preceding narration 14533, before this narration's single sentence at the very end.
- **Proposed fix:** Keep only the final sentence: «وَ مَا تَفَرَّقَ الَّذِينَ أُوتُوا الْكِتَابَ إِلَّا مِنْ بَعْدِ مَا جَاءَتْهُمُ الْبَيِّنَةُ هنگامی که رسول خدا صلی اللّه علیه و آله و سلم با قرآن به نزد آن ها آمد با آن حضرت مخالفت کرده و بعد از اطراف آن حضرت پراکنده شدند»

### qummi 14536 (surah 98)
- **Reason:** Severe boundary bleed: pair_text includes verses 6-8, the numbered translation of verses 1-8, and narrations 14533, 14534 and 14535 in full, before this narration at the end.
- **Proposed fix:** Keep only the final segment: «إِنَّ الَّذِينَ كَفَرُوا مِنْ أَهْلِ الْكِتَابِ وَ الْمُشْرِكِينَ فِي نَارِ جَهَنَّمَ خَالِدِينَ خداوند بر آن ها قرآن را نازل فرمود پس آن ها مرتد شده و کفر ورزیدند و از امير المؤمنین علیه السلام نافرمانی کردند أُولَٰئِكَ هُمْ شَرُّ الْبَرِيَّةِ اين ها بدترين مخلوقات هستند»

### qummi 14537 (surah 98)
- **Reason:** Severe boundary bleed: pair_text includes verses 7-8, the numbered translation of verses 1-8, and narrations 14533-14536 in full, before this narration's two segments at the end.
- **Proposed fix:** Keep only the final two segments: «إِنَّ الَّذِينَ آمَنُوا وَ عَمِلُوا الصَّالِحَاتِ أُولَٰئِكَ هُمْ خَيْرُ الْبَرِيَّةِ دربارۀ آل محمد علیهم السلام نازل شده است» and «ابن عباس در معنای آیۀ أُولَٰئِكَ هُمْ خَيْرُ الْبَرِيَّةِ گوید : از آن بهترین خلق را اراده کرده است»

### qummi 14538 (surah 98)
- **Reason:** Severe boundary bleed: pair_text includes verse 8, the numbered translation of verses 1-8, and narrations 14533-14537 in full, before this narration at the end.
- **Proposed fix:** Keep only the final segment, starting «جَزَاؤُهُمْ عِنْدَ رَبِّهِمْ جَنَّاتُ عَدْنٍ تَجْرِي مِنْ تَحْتِهَا الْأَنْهَارُ خَالِدِينَ فِيهَا أَبَدًا / وصف کنندگان نمی توانند آن را توصیف کنند» through «ذَٰلِكَ لِمَنْ خَشِيَ رَبَّهُ و آن برای کسی است که از پروردگارش بترسد و از نافرمانی خداوند پرهیز نماید»

### virtue 386 (surah 89, virtue seq 3)
- **Reason:** pair_text drops the speaker attribution «وقال الصادق (عليه السلام)» — the printed slice begins directly with «هر که این سوره را…» so the saying is unattributed, unlike every neighbouring row
- **Proposed fix:** extend the slice to include the attribution line from the printed item if present in the book; if the printed row truly lacks it, revert this narration to machine translation

## Group C — part of the narration dropped (17)

The slice omits material that is present in the stored Arabic (an opening isnad, a closing clause/verse, or a middle segment). Fixes extend the slice with the printed continuation; a few are dangling-at-truncation cases where the stored Arabic itself breaks off and carrying the printed completion is the owner's choice.

### burhan 746 (surah 2)
- **Reason:** Pair omits the bracketed Arabic clause '[wa idha halafa yaminan wahida kadhiba faqad jadal, wa alayhi dam yuhriquhu wa yatasaddaqu bihi]' (a single false oath while muhrim also counts as jidal and requires a dam given in charity). Persian goes directly from the three-oaths ruling ('...bayad qurbani konad va an ra sadaqa dahad') to 'Hazrat farmud: az fakhr va mubahat beparhiz', dropping that distinct ruling sentence.
- **Proposed fix:** Insert a translation of the bracketed clause immediately after '...bayad qurbani konad va an ra sadaqa dahad.' and before 'Hazrat farmud: az fakhr va mubahat beparhiz': e.g. 'va agar yek qasam-e dorugh bokhorad, mojadela karde ast va bayad qurbani konad va an ra sadaqa dahad.' Keep the rest of the slice unchanged; otherwise revert this item to machine translation.

### burhan 2474 (surah 4)
- **Reason:** Pairing identity is right (Ibn Babawayh, al-Faqih, Abd al-Rahman ibn Abi Abd Allah, Dhat al-Riqa' fear prayer), but the quoted Qur'an passage drops verse 4:103: Arabic quotes 4:102-103 through 'inna al-salat kanat ala al-mu'minin kitaban mawqutan' before 'fa-hadhihi salat al-khawf', whereas pair_text closes the quote at end of 4:102 ('adhatan muhina') and jumps to the final sentence, dropping part of this narration.
- **Proposed fix:** Extend the quoted passage in pair_text to include 4:103 ('fa-idha qadaytum al-salat fa-dhkuru Allah qiyaman wa qu'udan wa ala junubikum fa-idha itma'nantum fa-aqimu al-salat inna al-salat kanat ala al-mu'minin kitaban mawqutan') before 'و این نماز خوفی است...'; if the printed slice cannot be extended, revert this id to machine translation.

### burhan 5006 (surah 11)
- **Reason:** Dropped ending: pair stops at «و آیات بعد را تلاوت فرمود.» but the arabic closes with the recited verses {وَيَقُولُ الأَشْهَادُ هَؤُلاءِ الَّذِينَ كَذَبُوا عَلَى رَبِّهِمْ} to {أُولَئِكَ الَّذِينَ خَسِرُوا أَنْفُسَهُمْ وَضَلَّ عَنْهُمْ مَا كَانُوا يَفْتَرُونَ} [18-21], and the printed item (context idx 66) continues with that verse quotation after فرمود.
- **Proposed fix:** Extend the slice past «تلاوت فرمود.» to include the printed verse quotation beginning «وَیَقُولُ الأَشْهَادُ هَـؤُلاء الَّذِینَ کَذَبُواْ عَلَی رَبِّهِمْ...» and end it at the close of verse 21: «أُوْلَـئِکَ الَّذِینَ خَسِرُواْ أَنفُسَهُمْ وَضَلَّ عَنْهُمْ مَا کَانُواْ یَفْتَرُونَ».

### burhan 5246 (surah 12)
- **Reason:** Dropped ending: arabic ends with final clause إنما عنى أنكم سرقتم يوسف من أبيه, but pair_text stops at و لم يقولوا سرقتم صواع الملك (و نگفتند: شما پیمانه پادشاه را دزدیده‌اید). The stored printed item n25 (idx96) itself ends there, so the slice is one sentence short of the arabic.
- **Proposed fix:** Extend the slice past «و نگفتند: شما پیمانه پادشاه را دزدیده‌اید.» to include the final clause, ending with the parallel printed wording (item n10/idx81): «بنابراین در این جا نیز مقصود، این است که شما یوسف را از پدرش دزدیدید.» Slice must end at «دزدیدید.»

### burhan 5270 (surah 12)
- **Reason:** Pair drops part of the narration: Arabic describes two full cycles of Yusuf opening/reading the letter, crying, washing his face and returning to his brothers ('ثم عاد فقرأه فصاح وبكى، ثم قام فدخل منزله فقرأه وبكى، ثم غسل وجهه وعاد إلى إخوته'); pair renders only the first cycle and jumps directly to his speech. Letter text, opening and ending otherwise match.
- **Proposed fix:** Revert to machine translation: the printed text omits the second cycle (Yusuf reads the letter again, cries, washes his face and returns to his brothers) and jumps straight to his question, so it drops part of this narration.

### burhan 5305 (surah 12)
- **Reason:** Dropped ending: pair stops at «زیرا خداوند متعال می‌فرماید:» before the verse, omitting the rest of the stored arabic — the verse قُلْ هَذِهِ سَبِيلِي, «فو الله ما كان اتبعه إلا علي وهو ابن تسع سنين», «ومضى أبي وأنا ابن تسع سنين», «فما عسى أن يقولوا؟!» and the closing «إن الله يقول:», all present in context item n7.
- **Proposed fix:** Extend the slice from «قُلْ هَذِهِ سَبِیلِی أَدْعُو إِلَی اللّهِ عَلَی بَصِیرَةٍ أَنَاْ وَمَنِ اتَّبَعَنِی» به خدا قسم! جز علی علیه السلام که در آن زمان نه سال داشت، کسی از او اطاعت نکرد. پدرم از دنیا رخت بربست و من نه ساله بودم. از آنان انتظار داری که چه بگویند؟! and end exactly at «خداوند متعال می‌فرماید:» (the second occurrence, before the «فَلاَ وَرَبِّکَ» verse, which lies beyond the stored arabic's closing إن الله يقول:).

### burhan 5784 (surah 15)
- **Reason:** Dropped opening isnad: Arabic starts ابن بابويه عن أبيه عن محمد بن يحيى العطار عن محمد بن أحمد عن يعقوب بن يزيد عن علي بن النعمان عن بعض أصحابنا رفعه إلى أبي عبد الله, but pair starts mid-chain at علی بن نعمان از یکی از یاران ما از امام صادق, omitting five transmitters and رفعه. End boundary is correct.
- **Proposed fix:** Restore opening to: «ابن بابویه از پدرش، از محمد بن یحیی عطّار، از محمد بن احمد، از یعقوب بن یزید، از علی بن نعمان، از برخی از یاران ما، که حدیث را به ابو عبدالله امام صادق علیه السلام رسانده است، در تفسیر سخن خداوند عزّ و جلّ: «إِنَّ عِبَادِی لَیْسَ لَکَ عَلَیْهِمْ سُلْطَانٌ» نقل کرده است که فرمود:» then keep remainder from «مخصوصاً بر این گروه تسلطی ندارد» to end unchanged.

### burhan 6315 (surah 17)
- **Reason:** Dropped ending: pair stops mid-clause at the verse «وَإِن مَّن قَرْيَةٍ إِلَّا نَحْنُ مُهْلِكُوهَا قَبْلَ يَوْمِ الْقِيَامَةِ» with no predicate, dropping this narration's printed gloss (context n=5 continues «فرمود: یعنی با قتل و کشتار و مرگ و بلاهای دیگر»). Stored Arabic truncates after the verse; the gloss is the narration's substantive completion, not a neighbour's material.
- **Proposed fix:** Append the gloss so the pair ends: «...درباره آیه «وَإِن مَّن قَرْيَةٍ إِلَّا نَحْنُ مُهْلِكُوهَا قَبْلَ يَوْمِ الْقِيَامَةِ» فرمود: یعنی با قتل و کشتار و مرگ و بلاهای دیگر.»

### burhan 7097 (surah 21)
- **Reason:** Content inverted/dropped: Arabic says those pure in faith (من محض الإيمان محضا), together with non-destroyed pure disbelievers, return in the Raj'a; pair_text attaches pure faith to the destroyed group who do not return (هر چند که ایمان خالصی داشته باشند) and drops pure-faith believers as returnees.
- **Proposed fix:** Revert to machine translation so the محض الإيمان clause is restored as a returning category in the Raj'a.

### burhan 7106 (surah 21)
- **Reason:** Drops part of the narration: Arabic list of the Shi'a's state includes آمنة روعاتهم (secure from terrors), which pair_text omits entirely between مستورة عوراتهم and قد سهلت لهم الموارد.
- **Proposed fix:** Revert to machine translation, or restore the omitted آمنة روعاتهم clause if supplementing the printed text is allowed.

### burhan 8021 (surah 27)
- **Reason:** Pair stops mid-sentence at 'آیه روز قیامت', dropping the Arabic's closing 'قوله:' cue and the verse it introduces, which the printed item supplies.
- **Proposed fix:** Extend the slice to the printed ending: after 'آیه روز قیامت' add '«وَحَشَرْنَاهُمْ فَلَمْ نُغَادِرْ مِنْهُمْ أَحَدًا»-[و آنان را گرد می‌آوریم و هیچ یک را فرو گذار نمی‌کنیم] است.'

### burhan 9720 (surah 43)
- **Reason:** Dropped ending: arabic closes «…ولا يوصف، ولا يتوهم، فذلك المثل الأعلى» but pair stops at «…او قابل توصیف کردن نیست و در وهم و خیال نمی‌گنجد», omitting the final clause «فذلك المثل الأعلى».
- **Proposed fix:** Append the missing closing clause so the pair ends: «…او قابل توصیف کردن نیست و در وهم و خیال نمی‌گنجد؛ پس آن، مثل اعلی است.»

### burhan 10375 (surah 55)
- **Reason:** Dropped ending: pair_text stops at the colon after «همان طور که خنساء در رثای برادرش «صخر» سروده است:», but the printed item (context idx25) continues with Khansa's verses, which are the quoted content this narration introduces. The pair is left dangling mid-quotation. The stored arabic likewise truncates the verses.
- **Proposed fix:** Extend pair_text after «سروده است:» with the printed verse translation: «به راستی که «صخر» مولا و سرور ما است و اگر در زمستان گرفتار شویم، او بسیار مهمان نواز است. او به گونه ای است که رهروان از او هدایت می جویند. گویی که او کوهی است که بر بالای آن آتش افروخته باشند.» and end there, before the next numbered narration beginning «2) ابن بابویه با سند خود از علی علیه السلام نقل کرده است که منظور آیه: «ولهُ الجَوارِ المُنشَآتُ فِی البَحْرِ کَالأَعْلامِ» کشتی‌ها می‌باشد.»

### burhan 10647 (surah 58)
- **Reason:** Opening isnad drops two transmitters: the Arabic chain runs الحسن بن عبد الواحد ← أحمد بن الثعلبي ← محمد بن عبد الحميد ← حفص بن منصور العطار, but pair_text jumps from حسن بن عبدالواحد directly to حفص بن منصور عطّار, breaking the chain at the opening.
- **Proposed fix:** Insert «از احمد بن ثعلبی، از محمد بن عبدالحمید،» between «از حسن بن عبدالواحد،» and «از حفص بن منصور عطّار،» in the opening isnad; keep the start «ابن بابویه از احمد بن حسن قطّان،...» and the end «...پس برخاست و به خانه‌اش بازگشت.» unchanged.

### qummi 12491 (surah 7)
- **Reason:** Dropped opening: Arabic begins قوله: {فدلاهما بغرور فلما ذاقا الشجرة بدت لهما سوءاتهما}, but pair begins mid-verse at امام صادق...در تفسير آيه بَدَتْ لَهُمَا سَوْآتُهُما; فدلاهما بغرور is absent (فلما ذاقا الشجرة only paraphrased as چون از آن درخت خوردند).
- **Proposed fix:** Extend start to include the opening verse cue فدلاهما بغرور فلما ذاقا الشجرة بدت لهما سوءاتهما (printed verse-22 opening: پس (شیطان) آن دو را فریب داد و از مقامشان پائین آورد، پس هنگامی که از آن درخت چشیدند...) before امام صادق علیه السلام در تفسير آيه بَدَتْ لَهُمَا سَوْآتُهُما; keep end at عَدُوٌّ مُبِينٌ.

### qummi 13466 (surah 31)
- **Reason:** Dropped ending / boundary gap: printed Abu al-Jarud sentence continues after «برای مردم مکه می خواند» with Nadr's claim clause, which appears in neither this slice nor the next slice (13467 starts at «که خداوند دربارۀ آن می فرماید»), so the printed closing of this narration is dropped.
- **Proposed fix:** Extend the end of pair_text: after «نضر داستان ها و اشعار دیگر مردمان را برای مردم مکه می خواند» add «و می گفت آن چه محمد صلی اللّه علیه و آله و سلم به نام قرآن می خواند همانند این داستان هاست», ending the slice at «همانند این داستان هاست», immediately before the next slice's «که خداوند دربارۀ آن می فرماید».

### qummi 13759 (surah 41)
- **Reason:** Slice ends mid-sentence at «مبتدا», dropping the printed completion of this narration's clause: the book continues «و جملۀ فُصِّلَتْ آيَاتُه خبرش می باشد یعنی قرآن را خداوندی که رحمان و رحیم است فرستاده است», which completes the mubtada'/khabar statement and glosses تنزيل من الرحمن الرحيم; the next narration begins only at «فُصِّلَتْ آيَاتُهُ یعنی بیان کنندۀ حلال و حرام...».
- **Proposed fix:** Extend the end of pair_text to include «و جملۀ فُصِّلَتْ آيَاتُه خبرش می باشد یعنی قرآن را خداوندی که رحمان و رحیم است فرستاده است», stopping right before «فُصِّلَتْ آيَاتُهُ یعنی بیان کنندۀ حلال و حرام و احکام و سنت هاست».

### qummi 14543 (surah 100)
- **Reason:** pair ends mid-gloss at the الضبح explanation («صدا بر آرند») and drops the narration's final Arabic segment: {فالموريات قدحاً فالمغيرات صبحاً} فقد أخبرتك أنها أغارت عليهم صبحاً قلت قوله: {فأثرن به نقعاً}
- **Proposed fix:** extend the slice through the printed continuation «فَالْمُورِيَاتِ قَدْحًا * فَالْمُغِيرَاتِ صُبْحًا به تحقیق به تو خبر ندادیم که صبح هنگام دشمنان را غارت می کنند. روای گوید عرض کردم: معنای آیۀ فَأَثَرْنَ بِهِ نَقْعًا چیست؟» and stop before the answer («فرمود: یعنی اسبان...»), since the Arabic ends at the question; note print renders فقد أخبرتك with a negation slip («خبر ندادیم»)

## Borderline conversions from step 1 (owner may reverse)

- **qummi 14293** — converted to printed; the printed rendering of «الحائد عن الطريق» is looser than the (complete) machine text. Reversible to machine if accuracy is preferred over print.

- **qummi 13296** — printed lines joined in Arabic narration order (verse-72 gloss before verse-67 glosses), reverse of book order.

- **qummi 12076** — printed isnad shortened to Hammad and «العالم» rendered «امام کاظم»; accepted as minor. A stricter isnad rule would revert it to machine.

- **burhan 3935** — printed verse quote stops at «إِن تَحْمِلْ عَلَیْهِ یَلْهَثْ» and renders the ass's «لِتَدْعُوَ عَلَىٰ مُوسَىٰ» loosely; converted as translator looseness. A stricter reading flips it to machine.

- **burhan 6974** — print renders «نحن في سعة من معرفة الأوصياء» loosely; identity certain, converted.

- **burhan 10535** — stays machine: print omits Ali's «How shall I greet it?» exchange. Flippable to printed if the omission is treated as minor abridgement.

- **burhan 3683 / 3685** — stay machine: print renders «إذا لم تكن امه» as «در صورتی که کنیزک نداشت», changing the exception condition. Reversible (3683 = items 89+90; 3685 = item 92 minus the Mahdi sentence).

- **burhan 2249** — stays machine: print names the speaker «حسن» where Arabic has «لقال الحسين». Reversible if treated as a minor printed slip.

- **burhan 9795** — converted: print omits only the trailing verse-heading line after the narration.

- **burhan 1943, 1949, 1990, 1998** — stored Arabic truncates (isnad/question only) and the slices stop at the same point; the printed completions could optionally be carried.

- **virtue 123** — stays machine: printed row attributes the saying to the Prophet, Arabic to Imam Sadiq.

## Resolution (owner decisions, 2026-12-15) — all 79 applied

The owner approved the five-category decision sheet. Category 3 (Imam-name fixes) goes to machine translation; printed text is never edited. Category 5 follows the general rule (printed only if verbatim, correct speaker, no important omission; otherwise machine). Three category-1 items (2474, 5246, 5784) could not be re-cut because the printed item itself lacks material present in the Arabic, so they go to machine translation. 9720's re-cut produced the same text (the closing clause is rendered earlier in the printed item); only its evidence note was updated. 7674: the stored Arabic record itself splices in the following narration's second half; the slice now covers the Barqi saying only, per the approved fix — the Arabic record's spliced tail needs a separate owner decision (Arabic text is unchanged by rule). 7080 keeps the printed Ma'mun-dialogue opening (the same narration's printed rendering; the slice stays verbatim).

- burhan 421 (surah 2): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 746 (surah 2): cat5 machine (ruling clause absent in print) — applied (batch 2)
- burhan 1093 (surah 2): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 1113 (surah 2): cat2 revert to machine — applied (batch 2)
- burhan 1183 (surah 2): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 1571 (surah 3): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 2282 (surah 4): cat2 revert to machine — applied (batch 2)
- burhan 2414 (surah 4): cat2 revert to machine — applied (batch 2)
- burhan 2474 (surah 4): cat1 impossible (printed item lacks Arabic material) → machine — applied (batch 2)
- burhan 2478 (surah 4): cat2 revert to machine — applied (batch 2)
- burhan 2487 (surah 4): cat2 revert to machine — applied (batch 2)
- burhan 2489 (surah 4): cat2 revert to machine — applied (batch 2)
- burhan 2761 (surah 5): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 2976 (surah 5): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 2979 (surah 5): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 3358 (surah 6): cat5 machine (printed isnad omits Mujahid, adds scene absent from Arabic) — applied (batch 2)
- burhan 4378 (surah 9): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 5006 (surah 11): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 5246 (surah 12): cat1 impossible (printed item lacks Arabic material) → machine — applied (batch 2)
- burhan 5256 (surah 12): cat4 replace with correct printed item — applied (batch 1)
- burhan 5270 (surah 12): cat2 revert to machine — applied (batch 2)
- burhan 5282 (surah 12): cat2 revert to machine — applied (batch 2)
- burhan 5283 (surah 12): cat2 revert to machine — applied (batch 2)
- burhan 5305 (surah 12): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 5784 (surah 15): cat1 impossible (printed item lacks Arabic material) → machine — applied (batch 2)
- burhan 6315 (surah 17): cat5 printed, extended with printed completion — applied (batch 1)
- burhan 6567 (surah 18): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 6665 (surah 18): cat2 revert to machine — applied (batch 2)
- burhan 7014 (surah 21): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 7080 (surah 21): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 7097 (surah 21): cat2 revert to machine — applied (batch 2)
- burhan 7106 (surah 21): cat2 revert to machine — applied (batch 2)
- burhan 7107 (surah 21): cat2 revert to machine — applied (batch 2)
- burhan 7674 (surah 24): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 7735 (surah 25): cat2 revert to machine — applied (batch 2)
- burhan 7786 (surah 25): cat2 revert to machine — applied (batch 2)
- burhan 7787 (surah 25): cat2 revert to machine — applied (batch 2)
- burhan 7791 (surah 25): cat2 revert to machine — applied (batch 2)
- burhan 7800 (surah 25): cat2 revert to machine — applied (batch 2)
- burhan 7940 (surah 26): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 8021 (surah 27): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 8041 (surah 27): cat2 revert to machine — applied (batch 2)
- burhan 8099 (surah 28): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 8118 (surah 28): cat2 revert to machine — applied (batch 2)
- burhan 8124 (surah 28): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 8126 (surah 28): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 8130 (surah 28): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 8575 (surah 33): cat2 revert to machine — applied (batch 2)
- burhan 8852 (surah 35): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 8940 (surah 37): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 9530 (surah 42): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 9720 (surah 43): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 9865 (surah 47): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 9885 (surah 47): cat4 replace with correct printed item — applied (batch 1)
- burhan 10338 (surah 54): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 10375 (surah 55): cat5 printed, extended with printed completion — applied (batch 1)
- burhan 10647 (surah 58): cat5 machine (two narrators absent in printed isnad) — applied (batch 2)
- burhan 10784 (surah 62): cat3 revert to machine (printed text not edited) — applied (batch 2)
- burhan 11655 (surah 89): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 11792 (surah 96): cat2 revert to machine — applied (batch 2)
- burhan 11937 (surah 110): cat1 re-cut verbatim printed — applied (batch 1)
- burhan 11995 (surah 113): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 12491 (surah 7): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 12585 (surah 8): cat5 machine (opening clause absent in print) — applied (batch 2)
- qummi 12704 (surah 10): cat5 machine (closing clause absent in print) — applied (batch 2)
- qummi 13294 (surah 25): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13313 (surah 26): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13353 (surah 27): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13466 (surah 31): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13759 (surah 41): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13815 (surah 42): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 13816 (surah 42): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14533 (surah 98): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14534 (surah 98): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14536 (surah 98): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14537 (surah 98): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14538 (surah 98): cat1 re-cut verbatim printed — applied (batch 1)
- qummi 14543 (surah 100): cat1 re-cut verbatim printed — applied (batch 1)
- virtue 386 (surah 89, virtue seq 3): cat5 machine (speaker attribution absent in printed row) — applied (batch 2)

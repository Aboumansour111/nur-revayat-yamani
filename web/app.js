'use strict';
// نور روایت یمانی — نسخه‌ی وب آفلاین (PWA). داده از tools/web/export_web.py.
const $ = s => document.querySelector(s);
const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const store = { get(k, d) { try { const v = localStorage.getItem('nry.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
                set(k, v) { localStorage.setItem('nry.' + k, JSON.stringify(v)); } };
const TANZIL_LABEL = 'علی التنزیل';
const TANZIL = {
  '2:255': 'اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ لَا تَأْخُذُهُ سِنَةٌ وَلَا نَوْمٌ لَهُ مَا فِي السَّمَاوَاتِ وَمَا فِي الْأَرْضِ وَمَا بَيْنَهُمَا وَمَا تَحْتَ الثَّرَىٰ عَالِمُ الْغَيْبِ وَالشَّهَادَةِ الرَّحْمَٰنُ الرَّحِيمُ مَنْ ذَا الَّذِي يَشْفَعُ عِنْدَهُ إِلَّا بِإِذْنِهِ يَعْلَمُ مَا بَيْنَ أَيْدِيهِمْ وَمَا خَلْفَهُمْ وَلَا يُحِيطُونَ بِشَيْءٍ مِنْ عِلْمِهِ إِلَّا بِمَا شَاءَ وَسِعَ كُرْسِيُّهُ السَّمَاوَاتِ وَالْأَرْضَ وَلَا يَئُودُهُ حِفْظُهُمَا وَهُوَ الْعَلِيُّ الْعَظِيمُ',
  '97:4': 'تَنَزَّلُ الْمَلَائِكَةُ وَالرُّوحُ فِيهَا بِإِذْنِ رَبِّهِمْ بِكُلِّ أَمْرٍ',
};
const RECITERS = [['Alafasy_128kbps','مشاری العفاسی'],['Abdul_Basit_Murattal_192kbps','عبدالباسط (مرتل)'],['Husary_128kbps','محمود خلیل الحصری'],['Minshawy_Murattal_128kbps','المنشاوی (مرتل)'],['Parhizgar_48kbps','شهریار پرهیزگار']];
const MT = 'ترجمه‌ی ماشینی (هوش مصنوعی)';

let IDX = null, cur = null, sel = null, showTr = store.get('tr', false);
const cache = new Map();
async function getJSON(u) { const r = await fetch(u); if (!r.ok) throw new Error(u); return r.json(); }
async function surahData(id) { if (!cache.has(id)) cache.set(id, await getJSON(`data/s${id}.json`)); return cache.get(id); }
function toast(t) { const e = $('#toast'); e.textContent = t; e.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => e.hidden = true, 2200); }
function applyFs() { document.documentElement.style.setProperty('--fs', store.get('fs', 1)); }

function splitBasmala(t) { let sp = 0; for (let i = 0; i < t.length; i++) if (t[i] === ' ' && ++sp === 4) return [t.slice(0, i), t.slice(i + 1)]; return ['', t]; }

// ───────── فهرست سوره‌ها ─────────
function home() {
  cur = null; closeSheet(); stopAudio();
  $('#back').hidden = true; $('#trBtn').hidden = true; $('#t1').textContent = 'نور روایت یمانی'; $('#t2').textContent = 'تفسیر روایی قرآن';
  const last = store.get('last', null);
  const v = $('#view');
  v.innerHTML = `${offlineCard()}
    ${last ? `<div class="card continue" id="cont">ادامه‌ی خواندن: سوره‌ی ${esc(IDX.surahs[last.s-1].fa)}، آیه‌ی ${fa(last.a)}</div>` : ''}
    <input class="search" id="q" placeholder="جست‌وجوی سوره، یا «۲:۲۵۵»" inputmode="search">
    <div id="list"></div>`;
  if (last) $('#cont').onclick = () => openSurah(last.s, last.a);
  const draw = q => {
    q = (q || '').trim().replace(/[۰-۹]/g, d => '۰۱۲۳۴۵۶۷۸۹'.indexOf(d));
    const m = q.match(/^(\d{1,3})\s*[:：٫.\/]\s*(\d{1,3})$/);
    if (m) { const s = +m[1], a = +m[2]; if (IDX.surahs[s-1] && a >= 1 && a <= IDX.surahs[s-1].n) { $('#list').innerHTML = `<div class="srow" data-s="${s}" data-a="${a}"><div class="sname"><b>${esc(IDX.surahs[s-1].ar)}</b><div>رفتن به آیه‌ی ${fa(a)}</div></div></div>`; bind(); return; } }
    const norm = x => x.replace(/[يى]/g,'ی').replace(/ك/g,'ک').replace(/[\u064B-\u0652\u0670]/g,'');
    const nq = norm(q);
    $('#list').innerHTML = IDX.surahs.filter(s => !q || String(s.id) === q || norm(s.fa).includes(nq) || norm(s.ar).includes(nq)).map(s =>
      `<div class="srow" data-s="${s.id}"><div class="snum"><span>${fa(s.id)}</span></div><div class="sname"><b>${esc(s.ar)}</b><div>${esc(s.fa)} · ${s.rev === 'meccan' ? 'مکی' : 'مدنی'} · ${fa(s.n)} آیه · ${fa(s.nc)} روایت</div></div></div>`).join('');
    bind();
  };
  const bind = () => document.querySelectorAll('.srow').forEach(r => r.onclick = () => openSurah(+r.dataset.s, +(r.dataset.a || 0)));
  $('#q').oninput = e => draw(e.target.value);
  draw('');
  bindOffline();
}

// ───────── خواندن سوره ─────────
async function openSurah(id, goto = 0) {
  const s = IDX.surahs[id - 1]; cur = s; sel = null; stopAudio();
  $('#back').hidden = false; $('#trBtn').hidden = false; $('#trBtn').classList.toggle('on', showTr);
  $('#t1').textContent = s.ar; $('#t2').textContent = `${s.fa} · ${fa(s.n)} آیه`;
  const v = $('#view'); v.innerHTML = '<div class="empty">در حال بارگذاری…</div>';
  if (location.hash !== `#${id}`) history.pushState({ s: id }, '', `#${id}`);
  let d; try { d = await surahData(id); } catch { v.innerHTML = '<div class="empty">این سوره هنوز برای آفلاین ذخیره نشده و اینترنت هم در دسترس نیست.</div>'; return; }
  if (cur !== s) return;
  let h = `<div class="cart">سورة ${esc(s.ar.replace(/^سورة\s*/, ''))}</div>`;
  if (s.vc) h += `<div class="row" style="justify-content:center"><button class="btn" id="virt">فضیلت سوره (${fa(s.vc)})</button></div>`;
  if (s.bism) h += `<div class="basm">${esc(splitBasmala(d.a[0][1])[0])}</div>`;
  d.a.forEach(([n, t, tr, page, pe]) => {
    const shown = s.bism && n === 1 ? splitBasmala(t)[1] : t;
    const has = d.m[n] && d.m[n].length;
    const tz = TANZIL[`${id}:${n}`];
    h += `<div class="ayah" id="a${n}" data-n="${n}"><div class="ar">${esc(shown)} <span class="num">﴿${fa(n)}﴾</span>${has ? '<span class="dot"></span>' : ''}</div>`
      + (showTr && tr ? `<div class="tr">${esc(tr)}</div>` : '')
      + (tz ? `<div class="tanzil"><div class="lbl">${TANZIL_LABEL}</div><div class="ar">${esc(tz)}</div></div>` : '')
      + `</div>` + (pe ? `<div class="pageend">صفحه‌ی ${fa(page)}</div>` : '');
  });
  v.innerHTML = h;
  v.querySelectorAll('.ayah').forEach(e => e.onclick = () => openSheet(+e.dataset.n));
  if ($('#virt')) $('#virt').onclick = () => openVirtues(d);
  if (goto > 1) { const e = $('#a' + goto); e && e.scrollIntoView({ block: 'center' }); } else scrollTo(0, 0);
  store.set('last', { s: id, a: goto || 1 });
  trackScroll();
}
function trackScroll() {
  clearTimeout(trackScroll.t);
  window.onscroll = () => { clearTimeout(trackScroll.t); trackScroll.t = setTimeout(() => {
    if (!cur) return; const els = document.querySelectorAll('.ayah');
    for (const e of els) if (e.getBoundingClientRect().bottom > 80) { store.set('last', { s: cur.id, a: +e.dataset.n }); $('#t2').textContent = `${cur.fa} · آیه‌ی ${fa(e.dataset.n)} از ${fa(cur.n)}`; break; }
  }, 250); };
}

// ───────── برگه‌ی روایات ─────────
function trLabel(tsid) { return IDX.trLabels[tsid] || ''; }
function narHtml(x) {
  const [head, marker, src, isnad, matn, tr, tsid] = x;
  if (head) return `<div class="nar head">${esc(matn || isnad)}</div>`;
  return `<div class="nar">${marker || src ? `<div class="mk">${esc(marker)} ${esc(src)}</div>` : ''}`
    + (isnad ? `<div class="isnad">${esc(isnad)}</div>` : '') + `<div class="matn">${esc(matn)}</div>`
    + (tr ? `<div class="ntr">${esc(tr)}</div><div class="tlabel">${esc(trLabel(tsid))}</div>` : '') + `</div>`;
}
async function openSheet(n) {
  const d = await surahData(cur.id); sel = n;
  document.querySelectorAll('.ayah.sel').forEach(e => e.classList.remove('sel')); $('#a' + n)?.classList.add('sel');
  const bids = d.m[n] || [];
  const bySrc = new Map(); IDX.sources.forEach(s => bySrc.set(s.id, []));
  bids.forEach(b => { const blk = d.b[b]; bySrc.get(blk.s)?.push(blk); });
  const avail = IDX.sources.filter(s => bySrc.get(s.id).length);
  $('#sheetHead').innerHTML = `<span>${esc(cur.fa)} · آیه‌ی ${fa(n)}</span><span class="sp"></span><button class="btn" id="play">▶ پخش</button><button class="btn" id="copy">رونوشت</button>`;
  $('#play').onclick = () => playFrom(n);
  $('#copy').onclick = () => { const a = d.a[n - 1]; copy(`${a[1]}\n${a[2]}\n(${cur.fa}، آیه‌ی ${fa(n)})`); };
  let pick = avail[0]?.id;
  const draw = () => {
    $('#chips').innerHTML = IDX.sources.map(s => { const c = bySrc.get(s.id).reduce((k, b) => k + b.n.filter(x => !x[0]).length, 0);
      return `<button class="chip ${s.id === pick ? 'on' : ''}" data-id="${s.id}" ${c ? '' : 'disabled style="opacity:.45"'}>${esc(s.name)} ${c ? '(' + fa(c) + ')' : ''}</button>`; }).join('');
    $('#chips').querySelectorAll('.chip').forEach(c => c.onclick = () => { pick = +c.dataset.id; draw(); $('#sheetBody').scrollTop = 0; });
    const blocks = pick == null ? [] : bySrc.get(pick);
    $('#sheetBody').innerHTML = blocks.length ? blocks.map(b => (b.f !== b.t ? `<div class="small">این روایات درباره‌ی آیات ${fa(b.f)} تا ${fa(b.t)} است</div>` : '') + b.n.map(narHtml).join('')).join('')
      : '<div class="empty">برای این آیه در این منبع چیزی ثبت نشده است.</div>';
  };
  draw(); showSheet();
}
function openVirtues(d) {
  $('#sheetHead').innerHTML = `<span>فضیلت سوره‌ی ${esc(cur.fa)}</span>`; $('#chips').innerHTML = '';
  let h = '', last = '';
  d.v.forEach(([head, marker, src, isnad, matn, ref, tr, tsid]) => {
    if (head !== last) { h += `<div class="nar head">${esc(head)}</div>`; last = head; }
    h += `<div class="nar"><div class="mk">${esc(marker)} ${esc(src)}</div>${isnad ? `<div class="isnad">${esc(isnad)}</div>` : ''}<div class="matn">${esc(matn)}</div>${ref ? `<div class="small">${esc(ref)}</div>` : ''}${tr ? `<div class="ntr">${esc(tr)}</div><div class="tlabel">${esc(trLabel(tsid))}</div>` : ''}</div>`;
  });
  $('#sheetBody').innerHTML = h; showSheet();
}
// برگه با یک گام در تاریخچه باز می‌شود تا دکمه/حرکت «برگشت» گوشی اول برگه را ببندد
let sheetOpen = false;
function showSheet() {
  $('#sheet').hidden = false; $('#sheetBg').hidden = false; $('#sheetBody').scrollTop = 0;
  if (!sheetOpen) { sheetOpen = true; history.pushState({ sheet: 1 }, '', location.href); }
}
function hideSheet() { sheetOpen = false; $('#sheet').hidden = true; $('#sheetBg').hidden = true; document.querySelectorAll('.ayah.sel').forEach(e => e.classList.remove('sel')); }
function closeSheet() { if (sheetOpen && history.state && history.state.sheet) history.back(); else hideSheet(); }
async function copy(t) { try { await navigator.clipboard.writeText(t); toast('رونوشت شد'); } catch { toast('رونوشت ممکن نشد'); } }

// ───────── صوت (نیاز به اینترنت) ─────────
let playing = 0;
function playFrom(n) {
  closeSheet(); playing = n; const au = $('#audio'); const rec = store.get('rec', RECITERS[0][0]);
  document.querySelectorAll('.ayah.play').forEach(e => e.classList.remove('play'));
  const e = $('#a' + n); e?.classList.add('play'); e?.scrollIntoView({ block: 'center', behavior: 'smooth' });
  au.src = `https://everyayah.com/data/${rec}/${String(cur.id).padStart(3, '0')}${String(n).padStart(3, '0')}.mp3`;
  au.play().catch(() => toast('پخش صوت به اینترنت نیاز دارد'));
  au.onended = () => { if (playing && cur && playing < cur.n) playFrom(playing + 1); else stopAudio(); };
  au.onerror = () => { toast('پخش صوت به اینترنت نیاز دارد'); stopAudio(); };
}
function stopAudio() { playing = 0; const au = $('#audio'); au.pause(); document.querySelectorAll('.ayah.play').forEach(e => e.classList.remove('play')); }

// ───────── تنظیمات و درباره ─────────
function settings() {
  if (!sheetOpen) hideSheet();
  $('#sheetHead').innerHTML = '<span>تنظیمات</span>'; $('#chips').innerHTML = '';
  const fs = store.get('fs', 1), rec = store.get('rec', RECITERS[0][0]);
  $('#sheetBody').innerHTML = `
    <div class="card"><div>اندازه‌ی قلم</div><div class="row"><button class="btn" id="fsm">کوچک‌تر</button><span>${fa(Math.round(fs * 100))}٪</span><button class="btn" id="fsp">بزرگ‌تر</button></div></div>
    <div class="card"><div>قاری</div><div class="row">${RECITERS.map(([k, n]) => `<button class="chip ${k === rec ? 'on' : ''}" data-r="${k}">${n}</button>`).join('')}</div><div class="small">صوت از everyayah.com پخش می‌شود و به اینترنت نیاز دارد.</div></div>
    ${offlineCard(true)}
    <div class="card small"><b>منابع</b><br>${IDX.sources.map(s => `${esc(s.name)} — ${esc(s.author)}`).join('<br>')}<br>
      متن قرآن: Tanzil (عثمان طه). ترجمه‌ی آیات: ${esc(IDX.quranTr[0])}، ${esc(IDX.quranTr[2])}.<br>
      روایات بدون ترجمه‌ی انسانی با برچسب «${MT}» ترجمه شده‌اند و ممکن است دقیق نباشند.<br>
      کادر «${TANZIL_LABEL}» جدا از متن مصحف است.</div>`;
  $('#fsm').onclick = () => { store.set('fs', Math.max(.7, +(fs - .1).toFixed(2))); applyFs(); settings(); };
  $('#fsp').onclick = () => { store.set('fs', Math.min(1.8, +(fs + .1).toFixed(2))); applyFs(); settings(); };
  document.querySelectorAll('[data-r]').forEach(b => b.onclick = () => { store.set('rec', b.dataset.r); settings(); });
  bindOffline(); showSheet();
}

// ───────── ذخیره برای آفلاین ─────────
function offlineCard(force) {
  if (store.get('offline', false) && !force) return '';
  const done = store.get('offline', false);
  return `<div class="card off"><div>${done ? 'همه‌ی داده برای آفلاین ذخیره شده است.' : 'برای کار بدون اینترنت، یک بار همه‌ی سوره‌ها را ذخیره کن (حدود ۱۰ مگابایت دانلود).'}</div>
    <div class="row"><button class="btn offbtn">${done ? 'ذخیره‌ی دوباره' : 'ذخیره برای آفلاین'}</button><span class="offst small"></span></div><div class="prog"><i class="offp"></i></div></div>`;
}
function bindOffline() { document.querySelectorAll('.offbtn').forEach(b => b.onclick = saveOffline); }
async function saveOffline() {
  if (!('caches' in window)) { toast('این مرورگر ذخیره‌ی آفلاین ندارد'); return; }
  const c = await caches.open('nry-data-v1'); const urls = IDX.surahs.map(s => `data/s${s.id}.json`);
  let k = 0, fail = 0;
  const upd = () => { document.querySelectorAll('.offp').forEach(p => p.style.width = (k / urls.length * 100) + '%'); document.querySelectorAll('.offst').forEach(p => p.textContent = `${fa(k)} از ${fa(urls.length)}`); };
  const worker = async () => { while (urls.length) { const u = urls.shift(); try { const r = await fetch(u, { cache: 'reload' }); if (!r.ok) throw 0; await c.put(u, r); } catch { fail++; } k++; upd(); } };
  const total = urls.length; upd.total = total;
  await Promise.all([worker(), worker(), worker(), worker()]);
  if (fail) toast(`${fa(fail)} سوره ذخیره نشد؛ دوباره بزن`); else { store.set('offline', true); toast('همه چیز برای آفلاین ذخیره شد'); }
  if (navigator.storage?.persist) navigator.storage.persist();
}

// ───────── راه‌اندازی ─────────
$('#back').onclick = () => history.length > 1 && location.hash ? history.back() : home();
$('#trBtn').onclick = () => { showTr = !showTr; store.set('tr', showTr); if (cur) openSurah(cur.id, store.get('last', {}).a || 0); };
$('#menuBtn').onclick = settings;
$('#sheetBg').onclick = closeSheet;
window.onpopstate = () => { if (sheetOpen) { hideSheet(); return; } const id = +location.hash.slice(1); id ? openSurah(id) : home(); };
$('#sheetX').onclick = closeSheet;
// کشیدن برگه به پایین برای بستن
(() => { let y0 = null; const top = $('#sheetTop'), sh = $('#sheet');
  top.addEventListener('touchstart', e => { y0 = e.touches[0].clientY; sh.style.transition = 'none'; }, { passive: true });
  top.addEventListener('touchmove', e => { if (y0 == null) return; const dy = Math.max(0, e.touches[0].clientY - y0); sh.style.transform = `translateY(${dy}px)`; }, { passive: true });
  top.addEventListener('touchend', e => { if (y0 == null) return; const dy = e.changedTouches[0].clientY - y0; y0 = null; sh.style.transition = ''; sh.style.transform = ''; if (dy > 80) closeSheet(); });
})();
(async () => {
  applyFs();
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
  try { IDX = await getJSON('data/index.json'); } catch { $('#view').innerHTML = '<div class="empty">بار اول باید با اینترنت باز شود.</div>'; return; }
  const id = +location.hash.slice(1); id ? openSurah(id) : home();
})();

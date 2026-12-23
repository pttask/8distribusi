const $ = i => document.getElementById(i);
const f = x => String(+x.toFixed(4));
let key, cur, sim = [], riwayat = [], timer, req;
async function post(aksi, body) {
  const r = await fetch('/api/' + aksi, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const j = await r.json();
  if (!r.ok) throw new Error(j.error);
  return j;
}
for (const [judul, d] of [['Diskrit', true], ['Kontinu', false]]) {
  $('nav').insertAdjacentHTML('beforeend', `<div class="list-group-item border-0 ps-[15px] pt-3 pb-1 text-muted">${judul}</div>`);
  for (const k in MENU) if (MENU[k].d === d) {
    const b = document.createElement('button'); b.textContent = MENU[k].nama; b.className = 'list-group-item list-group-item-action flex h-11 items-center rounded-[10px] border-0 ps-[25px]'; b.dataset.k = k; b.onclick = () => pilih(k); $('nav').append(b);
  }
}
const inp = (id, l, v) => `<label>${l}<input class="form-control" id="${id}" type="number" step="any" value="${v}"></label>`;
function pilih(k) {
  key = k; const o = MENU[k];
  document.querySelectorAll('#nav button').forEach(b => b.classList.toggle('active', b.dataset.k === k));
  $('name').textContent = 'Distribusi ' + o.nama;
  const tipe = [['bt', 'P(a ≤ X ≤ b)'], ['le', 'P(X ≤ a)'], ['ge', 'P(X ≥ a)']]; if (o.d) tipe.unshift(['eq', 'P(X = a)']);
  $('form').innerHTML = o.p.map(p => inp('p_' + p[0], p[1], p[2])).join('') +
    `<label>Yang dicari<select class="form-control" id="type">${tipe.map(t => `<option value="${t[0]}">${t[1]}</option>`).join('')}</select></label>` +
    inp('qa', 'a', o.ex[0]) + inp('qb', 'b', o.ex[1]) + '<button class="btn btn-primary" id="calc">Hitung</button>';
  $('type').onchange = () => $('qb').parentNode.hidden = $('type').value !== 'bt'; $('type').onchange();
  $('calc').onclick = () => hitung(true); hitung(false);
}
const param = () => ({dist: key, param: Object.fromEntries(MENU[key].p.map(p => [p[0], $('p_' + p[0]).value]))});
function henti() { timer = 0; $('run').textContent = 'Jalankan simulasi'; }
async function hitung(simpan) {
  henti(); sim = []; cur = null; $('err').textContent = $('simInfo').textContent = ''; $('seq').innerHTML = '';
  const id = req = {};
  try {
    const hasil = await post('hitung', {...param(), tipe: $('type').value, a: $('qa').value, b: $('qb').value});
    if (id !== req) return;
    cur = {...hasil, input: param()};
  } catch (e) {
    if (id !== req) return;
    $('err').textContent = e.message; $('chart').innerHTML = $('steps').innerHTML = $('tbl').innerHTML = '';
    ['sP', 'sE', 'sV', 'sD'].forEach(i => $(i).textContent = '-'); $('bar').style.width = $('pct').textContent = '0%'; return;
  }
  $('sP').textContent = f(cur.P); $('bar').style.width = cur.P * 100 + '%'; $('pct').textContent = Math.round(cur.P * 100) + '%'; $('sE').textContent = f(cur.E); $('sV').textContent = f(cur.V); $('sD').textContent = f(Math.sqrt(cur.V));
  $('steps').innerHTML = ''; cur.langkah.forEach(s => { const li = document.createElement('li'); li.textContent = s; $('steps').append(li); });
  $('tbl').innerHTML = `<table class="table table-striped-odd mb-0"><tr><th>x</th><th>${cur.diskrit ? 'P(X = x)' : 'f(x)'}</th><th>P(X ≤ x)</th></tr>` + cur.tabel.map(r => `<tr><td>${r.join('</td><td>')}</td></tr>`).join('') + '</table>';
  if (simpan) { riwayat = [...riwayat, cur.teks].slice(-20); $('hist').textContent = riwayat.length + ' perhitungan siap dirangkum.'; }
  gambar();
}
const dalam = x => (cur.L === null || x >= cur.L) && (cur.H === null || x <= cur.H);
function gambar() {
  const {diskrit: d, xs, ys, lo, hi} = cur, n = xs.length, top = Math.max(...ys) * 1.25;
  const X = x => d ? 30 + (x - lo + .5) * 560 / n : 30 + (x - lo) / (hi - lo) * 560, Y = y => 240 - Math.min(y / top, 1) * 220;
  const bins = d ? n : 30, w = d ? 1 : (hi - lo) / 30, em = Array(bins).fill(0);
  sim.forEach(s => { const i = Math.floor((s - lo) / w); if (i >= 0 && i < bins) em[i] += 1 / (sim.length * w); });
  const lebar = d ? Math.max(1, 560 / n * .7) : 3;
  let h = '<line x1="30" x2="590" y1="240" y2="240" stroke="var(--text-color-muted)"/>';
  xs.forEach((x, i) => { if (d || dalam(x)) h += `<rect x="${X(x) - lebar / 2}" y="${Y(ys[i])}" width="${lebar}" height="${240 - Y(ys[i])}" fill="var(--color-${dalam(x) ? 'warning' : 'primary'})"/>`; });
  if (!d) h += `<polyline fill="none" stroke="var(--color-primary)" stroke-width="3" points="${xs.map((x, i) => X(x) + ',' + Y(ys[i])).join(' ')}"/>`;
  if (sim.length) em.forEach((y, i) => h += `<circle cx="${d ? X(xs[i]) : 30 + (i + .5) * 560 / 30}" cy="${Y(y)}" r="4" fill="var(--color-neutral)"/>`);
  const langkah = d ? Math.max(1, Math.ceil((hi - lo) / 10)) : (hi - lo) / 5;
  for (let x = lo; x <= hi + 1e-9; x += langkah) h += `<text x="${X(x)}" y="258" text-anchor="middle">${+x.toFixed(2)}</text>`;
  const lama = [...$('chart').querySelectorAll('circle')].map(e => +e.getAttribute('cy'));
  $('chart').innerHTML = h;
  $('chart').querySelectorAll('circle').forEach((e, i) => {
    const dari = (lama[i] ?? 240) - e.getAttribute('cy');
    if (dari) e.animate([{transform: `translateY(${dari}px)`}, {transform: 'none'}], {duration: 350, easing: 'ease-out'});
  });
}
// Kontrol kecepatan dan tombol ulang (dibuat dari JS, HTML tidak perlu diubah)
$('demo').insertAdjacentHTML('afterend', '<button class="btn btn-outline-neutral" id="ulang">Ulangi</button><select class="form-control" style="width:auto" id="laju" aria-label="Kecepatan"><option value="pelan">Pelan, satu per satu</option><option value="sedang">Sedang</option><option value="cepat">Cepat</option></select>');
const tunggu = ms => new Promise(r => setTimeout(r, ms));
function info() {
  const n = sim.filter(dalam).length;
  $('simInfo').textContent = `Percobaan: ${sim.length}. Masuk daerah yang ditanyakan: ${n} (${(n / sim.length * 100).toFixed(1)}%), teori ${(cur.P * 100).toFixed(1)}%. Titik hitam = hasil simulasi.`;
}
const bulat = y => `<b style="width:2rem;height:2rem;min-width:0;border-radius:50%;border:0;background:var(--${y ? 'color-warning' : 'border-color-default'})"></b>`;
$('run').onclick = async () => {
  if (timer) return henti();
  if (!cur) return;
  const c = cur, saya = timer = {}, aktif = () => timer === saya && cur === c;
  $('run').textContent = 'Jeda';
  let antre = [];
  try {
    while (aktif() && sim.length < 5000) {
      const laju = $('laju').value;
      if (laju === 'pelan') {
        const {x, urut} = await post('simulasi', {...c.input, satu: true});
        if (!aktif()) return;
        const lingkaran = c.diskrit && key !== 'poisson';
        const item = lingkaran ? urut : [dalam(x)];
        $('seq').innerHTML = item.map(() => bulat(false)).join('');
        const jeda = Math.min(250, 1500 / item.length);
        for (let i = 0; i < item.length; i++) {
          await tunggu(jeda);
          if (!aktif()) return;
          if (item[i]) $('seq').children[i].style.background = 'var(--color-warning)';
        }
        sim.push(x); gambar(); info();
        $('simInfo').textContent += ` Terakhir: X = ${f(x)}.`;
        await tunggu(600);
      } else {
        if (!antre.length) antre = (await post('simulasi', c.input)).sampel;
        if (!aktif()) return;
        $('seq').innerHTML = '';
        sim.push(...antre.splice(0, laju === 'cepat' ? 50 : 1)); gambar(); info();
        await tunggu(laju === 'cepat' ? 80 : 200);
      }
    }
  } catch (e) { $('simInfo').textContent = 'Simulasi gagal: ' + e.message; }
  if (timer === saya) henti();
};
$('ulang').onclick = () => { henti(); sim = []; $('seq').innerHTML = $('simInfo').textContent = ''; if (cur) gambar(); };
$('demo').onclick = async () => {
  if (!cur) return; henti();
  const c = cur, {x, urut} = await post('simulasi', {...c.input, satu: true});
  if (c !== cur) return;
  $('seq').innerHTML = urut.map(y => `<b class="${(c.diskrit ? y : dalam(x)) ? 'y' : ''}">${!c.diskrit ? f(x) : key === 'poisson' ? '●' : y ? '✓' : '✗'}</b>`).join('');
  $('simInfo').textContent = `Hasil percobaan: X = ${f(x)}. ${dalam(x) ? 'Termasuk' : 'Tidak termasuk'} ${c.q}.`;
};
async function tanya(mode) {
  if (!riwayat.length) return $('ai').textContent = 'Tekan Hitung dulu.';
  $('sum').disabled = $('case').disabled = true; $('ai').textContent = 'AI sedang menulis…'; $('keyBox').hidden = true;
  try {
    const [s, k] = (await post('ai', {mode, history: riwayat})).text.split('===KUNCI===');
    $('ai').textContent = s.trim(); $('keyBox').hidden = !k; $('key').textContent = (k || '').trim();
  } catch (e) { $('ai').textContent = 'AI gagal: ' + e.message; }
  $('sum').disabled = $('case').disabled = false;
}
$('sum').onclick = () => tanya('rangkuman');
$('case').onclick = () => tanya('soal');
pilih('binomial');

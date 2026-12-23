"""Logika perhitungan 8 distribusi probabilitas."""
import math, random
from math import comb, exp, lgamma, log, sqrt, pi, erf

def gp(a, x):  # gamma tak lengkap teregulasi P(a, x)
    if x <= 0: return 0.0
    e = exp(-x + a*log(x) - lgamma(a))
    if x < a + 1:
        s = d = 1/a
        for i in range(1, 3000):
            d *= x/(a+i); s += d
            if d < s*1e-15: break
        return s*e
    b, c = x+1-a, 1e300
    d = h = 1/b
    for i in range(1, 3000):
        an = -i*(i-a); b += 2
        d = 1/(an*d + b or 1e-300); c = b + an/c or 1e-300; h *= d*c
        if abs(d*c-1) < 1e-15: break
    return 1 - e*h

def ib(a, b, x):  # beta tak lengkap teregulasi I_x(a, b)
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    if x > (a+1)/(a+b+2): return 1 - ib(b, a, 1-x)
    z = lambda v: v if abs(v) > 1e-300 else 1e-300
    c, d = 1.0, 1/z(1-(a+b)*x/(a+1)); h = d
    for m in range(1, 500):
        for n in (m*(b-m)*x/((a+2*m-1)*(a+2*m)), -(a+m)*(a+b+m)*x/((a+2*m)*(a+2*m+1))):
            d = 1/z(1+n*d); c = z(1+n/c); h *= d*c
        if abs(d*c-1) < 1e-13: break
    return h*exp(a*log(x)+b*log(1-x)+lgamma(a+b)-lgamma(a)-lgamma(b))/a

def lc(n, k): return lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)
def f(x): return f"{x:.3e}" if 0 < abs(x) < 1e-4 else f"{round(x, 4):g}"
def poisson_rand(l):
    batas, k, p = exp(-l), 0, random.random()
    while p > batas: p *= random.random(); k += 1
    return k
def bern(p, n): return [random.random() < p for _ in range(int(n))]
def tanpa_balik(v):
    s, N, out = v['S'], v['N'], []
    for _ in range(int(v['n'])):
        y = random.random() < s/N; s -= y; N -= 1; out.append(y)
    return out
def geo(p): return int(log(1-random.random())/log(1-p)) + 1
def utuh(x, a, b): return x == int(x) and a <= x <= b

D = {
 'binomial': dict(nama='Binomial', d=True, p=[('n','n (percobaan)',6),('p','p (peluang sukses)',.25)], ex=(0,3),
   ok=lambda v: utuh(v['n'],1,1000) and 0<v['p']<1, rumus='P(X=x) = C(n,x) p^x (1−p)^(n−x)',
   pmf=lambda x,v: exp(lc(v['n'],x)+x*log(v['p'])+(v['n']-x)*log(1-v['p'])), sup=lambda v:(0,int(v['n'])),
   sub=lambda x,v: f"C({f(v['n'])},{x}) × {v['p']}^{x} × {f(1-v['p'])}^{f(v['n']-x)}",
   m=lambda v:(v['n']*v['p'], v['n']*v['p']*(1-v['p'])), r=lambda v: sum(bern(v['p'],v['n']))),
 'hyper': dict(nama='Hipergeometrik', d=True, p=[('N','N (populasi)',20),('S','S (sukses di populasi)',8),('n','n (sampel)',5)], ex=(3,4),
   ok=lambda v: utuh(v['N'],1,5000) and utuh(v['S'],0,v['N']) and utuh(v['n'],1,v['N']), rumus='P(X=x) = C(S,x) C(N−S,n−x) / C(N,n)',
   pmf=lambda x,v: comb(int(v['S']),x)*comb(int(v['N']-v['S']),int(v['n'])-x)/comb(int(v['N']),int(v['n'])),
   sup=lambda v:(int(max(0,v['n']-v['N']+v['S'])), int(min(v['n'],v['S']))),
   sub=lambda x,v: f"C({f(v['S'])},{x}) × C({f(v['N']-v['S'])},{f(v['n']-x)}) / C({f(v['N'])},{f(v['n'])})",
   m=lambda v:(v['n']*v['S']/v['N'], v['n']*v['S']/v['N']*(1-v['S']/v['N'])*(v['N']-v['n'])/max(1,v['N']-1)), r=lambda v: sum(tanpa_balik(v))),
 'geom': dict(nama='Geometrik', d=True, p=[('p','p (peluang sukses)',.25)], ex=(3,6),
   ok=lambda v: .01<=v['p']<1, rumus='P(X=x) = (1−p)^(x−1) p',
   pmf=lambda x,v: (1-v['p'])**(x-1)*v['p'], sup=lambda v:(1, max(5, math.ceil(log(.002)/log(1-v['p'])))),
   sub=lambda x,v: f"{f(1-v['p'])}^{x-1} × {v['p']}", m=lambda v:(1/v['p'], (1-v['p'])/v['p']**2), r=lambda v: geo(v['p'])),
 'poisson': dict(nama='Poisson', d=True, p=[('l','λ (rata-rata)',5)], ex=(2,5),
   ok=lambda v: 0<v['l']<=200, rumus='P(X=x) = e^(−λ) λ^x / x!',
   pmf=lambda x,v: exp(x*log(v['l'])-v['l']-lgamma(x+1)), sup=lambda v:(0, math.ceil(v['l']+4*sqrt(v['l'])+4)),
   sub=lambda x,v: f"e^(−{f(v['l'])}) × {f(v['l'])}^{x} / {x}!", m=lambda v:(v['l'],v['l']), r=lambda v: poisson_rand(v['l'])),
 'normal': dict(nama='Normal', d=False, p=[('u','μ (rata-rata)',4200),('s','σ (std. deviasi)',225)], ex=(4200,4600),
   ok=lambda v: v['s']>0, rumus='f(x) = 1/(σ√(2π)) · e^(−(x−μ)²/(2σ²))',
   pdf=lambda x,v: exp(-((x-v['u'])/v['s'])**2/2)/(v['s']*sqrt(2*pi)), cdf=lambda x,v: (1+erf((x-v['u'])/(v['s']*sqrt(2))))/2,
   rng=lambda v:(v['u']-4*v['s'], v['u']+4*v['s']), sub=lambda x,v: f"Z = ({f(x)} − {f(v['u'])}) / {f(v['s'])} = {f((x-v['u'])/v['s'])}",
   m=lambda v:(v['u'], v['s']**2), r=lambda v: random.gauss(v['u'],v['s'])),
 'uniform': dict(nama='Uniform', d=False, p=[('a','a (minimum)',70),('b','b (maksimum)',90)], ex=(75,85),
   ok=lambda v: v['b']>v['a'], rumus='f(x) = 1/(b−a), a ≤ x ≤ b',
   pdf=lambda x,v: 1/(v['b']-v['a']) if v['a']<=x<=v['b'] else 0, cdf=lambda x,v: min(1,max(0,(x-v['a'])/(v['b']-v['a']))),
   rng=lambda v:(v['a']-(v['b']-v['a'])*.1, v['b']+(v['b']-v['a'])*.1), sub=lambda x,v: f"F(x) = ({f(x)} − {f(v['a'])}) / ({f(v['b'])} − {f(v['a'])}), dibatasi 0 sampai 1",
   m=lambda v:((v['a']+v['b'])/2, (v['b']-v['a'])**2/12), r=lambda v: random.uniform(v['a'],v['b'])),
 'gamma': dict(nama='Gamma', d=False, p=[('k','α (bentuk)',2),('t','β (skala)',3)], ex=(2,8),
   ok=lambda v: 0<v['k']<=100 and v['t']>0, rumus='f(x) = x^(α−1) e^(−x/β) / (Γ(α) β^α)',
   pdf=lambda x,v: exp((v['k']-1)*log(x)-x/v['t']-lgamma(v['k'])-v['k']*log(v['t'])) if x>0 else 0,
   cdf=lambda x,v: gp(v['k'], x/v['t']), rng=lambda v:(0, v['t']*(v['k']+4*sqrt(v['k'])+2)),
   sub=lambda x,v: f"gamma tak lengkap teregulasi P(α={f(v['k'])}, x/β={f(max(0,x)/v['t'])})",
   m=lambda v:(v['k']*v['t'], v['k']*v['t']**2), r=lambda v: random.gammavariate(v['k'],v['t'])),
 'beta': dict(nama='Beta', d=False, p=[('a','α',2),('b','β',5)], ex=(.2,.5),
   ok=lambda v: 0<v['a']<=200 and 0<v['b']<=200, rumus='f(x) = x^(α−1) (1−x)^(β−1) / B(α,β)',
   pdf=lambda x,v: exp((v['a']-1)*log(x)+(v['b']-1)*log(1-x)+lgamma(v['a']+v['b'])-lgamma(v['a'])-lgamma(v['b'])) if 0<x<1 else 0,
   cdf=lambda x,v: ib(v['a'],v['b'],x), rng=lambda v:(0,1), sub=lambda x,v: f"beta tak lengkap teregulasi I_{f(x)}({f(v['a'])}, {f(v['b'])})",
   m=lambda v:(v['a']/(v['a']+v['b']), v['a']*v['b']/((v['a']+v['b'])**2*(v['a']+v['b']+1))), r=lambda v: random.betavariate(v['a'],v['b'])),
}

def baca(data):
    o = D[data['dist']]
    v = {k: float(data['param'][k]) for k,_,_ in o['p']}
    if not all(map(math.isfinite, v.values())) or not o['ok'](v): raise ValueError('Parameter di luar batas')
    return o, v

def hitung(data):
    o, v = baca(data)
    t, a = data['tipe'], float(data['a'])
    b = float(data['b']) if t == 'bt' else a
    if t not in ('eq','le','ge','bt') or (t=='eq' and not o['d']) or not (math.isfinite(a) and math.isfinite(b)) or b < a:
        raise ValueError('Isi a dan b dengan benar (b ≥ a)')
    if o['d']:
        if not (utuh(a,0,5000) and utuh(b,0,5000)): raise ValueError('a dan b harus bilangan bulat 0–5000')
        a, b = int(a), int(b)
    q = f"P({f(a)} ≤ X ≤ {f(b)})" if t=='bt' else f"P(X {dict(eq='=',le='≤',ge='≥')[t]} {f(a)})"
    langkah = ['Diketahui: ' + ', '.join(f"{l} = {f(v[k])}" for k,l,_ in o['p']) + f". Dicari {q}.", 'Rumus: ' + o['rumus']]
    tabel = []
    if o['d']:
        lo, hi = o['sup'](v); tak_hingga = data['dist'] in ('geom','poisson')
        pmf = lambda x: o['pmf'](x,v) if x >= lo and (tak_hingga or x <= hi) else 0
        dari, ke = (lo, a-1) if t=='ge' else (lo if t=='le' else max(lo,a), b)
        suku = [(x, pmf(x)) for x in range(dari, ke+1) if pmf(x) > 0]
        langkah += [f"P(X={x}) = {o['sub'](x,v)} = {f(y)}" for x,y in suku[:12]]
        if len(suku) > 12: langkah.append(f"… dan {len(suku)-12} suku lainnya.")
        s = sum(y for _,y in suku); P = max(0, 1-s) if t=='ge' else s
        langkah.append(f"Komplemen: 1 − {f(s)}" if t=='ge' else f"Jumlah suku: {f(s)}")
        xs = list(range(lo, min(hi, lo+1200)+1)); ys = [pmf(x) for x in xs]; c = 0
        for x,y in zip(xs[:300], ys[:300]): c += y; tabel.append([x, f(y), f(min(1,c))])
    else:
        F = lambda x: o['cdf'](x,v)
        for x in ([a,b] if t=='bt' else [a]): langkah.append(f"x = {f(x)}: {o['sub'](x,v)}; F({f(x)}) = {f(F(x))}")
        P = F(b)-F(a) if t=='bt' else 1-F(a) if t=='ge' else F(a)
        langkah.append(f"{q} = " + (f"F({f(b)}) − F({f(a)})" if t=='bt' else f"1 − F({f(a)})" if t=='ge' else f"F({f(a)})"))
        lo, hi = o['rng'](v); w = (hi-lo)/200
        xs = [lo+(i+.5)*w for i in range(200)]; ys = [o['pdf'](x,v) for x in xs]
        for i in range(11):
            x = lo+(hi-lo)*i/10; tabel.append([f(x), f(o['pdf'](x,v)), f(F(x))])
    E, V = o['m'](v)
    langkah += [f"Hasil: {q} = {f(P)} ({f(P*100)}%)", f"Rata-rata = {f(E)}, varian = {f(V)}, standar deviasi = {f(sqrt(V))}"]
    return dict(diskrit=o['d'], q=q, P=P, E=E, V=V, lo=lo, hi=hi, xs=xs, ys=ys, tabel=tabel, langkah=langkah,
                L=None if t=='le' else a, H=None if t=='ge' else b,
                teks=f"{o['nama']} {({k: f(v[k]) for k in v})}: {q} = {f(P)}, rata-rata {f(E)}, varian {f(V)}")

def simulasi(data):
    o, v = baca(data); k = data['dist']
    if not data.get('satu'): return dict(sampel=[o['r'](v) for _ in range(2000)])
    if k in ('binomial','hyper'):
        urut = bern(v['p'],v['n']) if k=='binomial' else tanpa_balik(v); x = sum(urut)
    elif k=='geom':
        x = geo(v['p']); urut = [False]*min(x-1,199) + [True]
    else:
        x = o['r'](v); urut = [True]*x if k=='poisson' else [True]
    return dict(x=x, urut=urut[:200])

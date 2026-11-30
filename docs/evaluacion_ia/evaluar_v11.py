import sys, csv, json, numpy as np
from PIL import Image
from sentence_transformers import SentenceTransformer
from vocabulario_ia import V
import os
# Carpeta con las fotos de prueba (Wikimedia Commons, ver fuentes_commons_v11.json); no van en el repositorio.
FR = os.environ.get('FOTOS_PRUEBA', 'fotos_reales').rstrip('/') + '/'
T = {FR+'MUR_b_2.jpg': ('R21', 0), FR+'MUR_d_0.jpg': ('R21', 3), FR+'MUR_d_1.jpg': ('R21', 1), FR+'MUR_d_2.jpg': ('R21', 1), FR+'SAN_b_0.jpg': ('R10', 0),
     FR+'TEC_b_0.jpg': ('R01', 0), FR+'TEC_b_2.jpg': ('R01', 1), FR+'TEC_d_1.jpg': ('R01', 4), FR+'VEN_b_0.jpg': ('R05', 0), FR+'VEN_b_3.jpg': ('R05', 0),
     FR+'VEN_d_1.jpg': ('R05', 3), FR+'VEN_d_2.jpg': ('R05', 3)}
N = {'D02_b_0': ('D10', 0), 'D02_b_2': ('D02', 0), 'D10_b_0': ('D10', 0), 'D10_b_1': ('D04', 0), 'D10_b_2': ('D04', 0), 'D16_b_0': ('D16', 0), 'D16_b_1': ('D16', 0),
     'D16_d_1': ('D16', 3), 'R01_b_0': ('R01', 1), 'R01_b_1': ('R01', 3), 'R04_d_0': ('R04', 3), 'R04_d_2': ('R04', 3), 'R06_d_0': ('R06', 0), 'R06_b_2': ('R06', 0),
     'R09_d_0': ('R21', 2), 'R09_d_1': ('R21', 2), 'R09_d_2': ('R09', 2), 'R15_b_0': ('R15', 0), 'R15_b_1': ('R15', 0), 'R15_b_2': ('R15', 0), 'R15_d_0': ('R15', 3), 'R17_b_0': ('R17', 1)}
for k, v in N.items(): T[f'fotos/{k}.jpg'] = v
cat = {r['id']: r for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'datos', 'catalogo.csv'), encoding='utf-8'))}
ids = [i for i in cat if cat[i].get('solo_costo') != '1']
def viejo(en): return [[f'a photo of a {en} in good condition, clean and intact'], [f'a photo of a {en} with minor wear, stains or scratches'],
    [f'a photo of a {en} with visible damage, cracks, rust or missing parts'], [f'a photo of a broken {en} that cannot be used'], [f'a photo of a {en} that is destroyed, collapsing and dangerous']]
def nuevo(i):
    n, d = V[i]; d1, d2 = [x.strip() for x in d.split(';')]
    return [[f'a photo of a {n} in good condition', f'a photo of a new, clean and well maintained {n}', f'a photo of an intact {n} that works well'],
            [f'a photo of a {n} with minor wear', f'a photo of an old but functional {n}', f'a photo of a slightly dirty or faded {n}'],
            [f'a photo of a damaged {n}', f'a photo of a {n} with {d1}', f'a photo of a {n} in poor condition'],
            [f'a photo of a broken {n} that cannot be used', f'a photo of a badly damaged {n} with {d2}', f'a photo of an abandoned, unusable {n}'],
            [f'a photo of a destroyed {n}', f'a photo of a collapsed, ruined {n}', f'a photo of a {n} in ruins, dangerous']]
def sm(x): x = x - x.max(); e = np.exp(x); return e / e.sum()
for nombre in (sys.argv[1:] if __name__ == "__main__" else []):
    m = SentenceTransformer(nombre)
    fs = list(T); ie = m.encode([Image.open(f).convert('RGB') for f in fs], normalize_embeddings=True)
    te = lambda l: m.encode(l, normalize_embeddings=True)
    res = {}
    for met in ('viejo', 'nuevo', 'nuevo_esp', 'nuevo_bin'):
        ex = c1 = bi = grave = 0; det = []
        for k, f in enumerate(fs):
            i, ref = T[f]; g = viejo(cat[i]['en_clip']) if met == 'viejo' else nuevo(i)
            fl = [x for gg in g for x in gg]; p = sm(100 * te(fl) @ ie[k]); 
            pg = []; a = 0
            for gg in g: pg.append(p[a:a+len(gg)].sum()); a += len(gg)
            pg = np.array(pg)
            if met in ('viejo', 'nuevo'): niv = int(pg.argmax())
            elif met == 'nuevo_esp': niv = int(round(float((pg * np.arange(5)).sum())))
            else:  # primero dañado o no; luego el nivel dentro del lado ganador
                niv = int(pg[:2].argmax()) if pg[:2].sum() >= 0.5 else 2 + int(pg[2:].argmax())
            ex += niv == ref; c1 += abs(niv - ref) <= 1; bi += (niv >= 2) == (ref >= 2); grave += abs(niv - ref) >= 3; det.append(niv)
        res[met] = det; n = len(fs)
        print(f'{nombre:28s} {met:10s} exacto {ex}/{n}  ±1 {c1}/{n}  dañado/no {bi}/{n}  errores de 3+ niveles {grave}')
    # reconocer el renglón
    for met in ('viejo', 'nuevo'):
        tx = [f"a photo of a {cat[i]['en_clip']}" for i in ids] if met == 'viejo' else [f'a photo of a {V[i][0]}' for i in ids]
        E = te(tx); t1 = t3 = 0
        for k, f in enumerate(fs):
            o = np.argsort(-(E @ ie[k])); t1 += ids[o[0]] == T[f][0]; t3 += T[f][0] in [ids[j] for j in o[:3]]
        print(f'{nombre:28s} renglón {met:6s} top1 {t1}/{len(fs)}  top3 {t3}/{len(fs)}')
    json.dump({'fotos': fs, 'ref': [T[f] for f in fs], 'res': res}, open(f'res_{nombre.split("/")[-1]}.json', 'w'))

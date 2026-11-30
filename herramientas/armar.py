#!/usr/bin/env python3
"""armar.py — arma escuelas_en_buen_estado.html: app/plantilla.html con los datos, las letras, las plantillas de Excel,
los códigos de acceso (su huella) y el arte incrustados. El resultado es un solo archivo que funciona sin servidor.

    python3 herramientas/armar.py            # escribe dist/escuelas_en_buen_estado.html (o ESCUELAS_DESCARGABLE)

Antes: descargable/armar_descargable.py. Solo cambian las rutas (relativas al repositorio, ver config.py) y que la tabla
de códigos de acceso se llena aquí, desde ESCUELAS_CODIGOS, en vez de venir escrita en la plantilla.
"""
import base64, csv, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import config, codigos_acceso, geometria_plantillas, arte as _arte

leer = lambda n: list(csv.DictReader(open(os.path.join(config.DATOS_APP, n), encoding='utf-8')))
cat = leer('catalogo.csv')
for r in cat:
    r['orden_manual'] = int(r['orden_manual']); r['grupo'] = int(r['grupo']); r['importancia'] = int(r['importancia'])
    r['renglon'] = int(r['renglon']) if r.get('renglon') else None
    r['solo_costo'] = r.get('solo_costo') == '1'
ids = {r['id'] for r in cat}
guia = {}
for r in leer('guia_danos.csv'):
    assert r['elemento_id'] in ids and r['nivel'] in '1234', r
    guia.setdefault(r['elemento_id'], {})[r['nivel']] = r['criterio']
js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
s = open(os.path.join(config.APP, 'plantilla.html'), encoding='utf-8').read()
assert s.count('/*CATALOGO*/[]') == 1 and s.count('/*GUIA*/{}') == 1 and s.count('/*FUENTES*/') == 1 and s.count('/*TERRITORIO*/[]') == 1
# Letra DM Sans (licencia OFL, la misma del SIBE de Fabricio Mencos), incrustada para que funcione sin internet.
fuentes = open(os.path.join(config.APP, 'fuentes_dmsans.css'), encoding='utf-8').read()
# Departamentos y municipios en el orden del INE (el de los códigos del MINEDUC).
territorio = json.load(open(os.path.join(config.DATOS_APP, 'territorio.json'), encoding='utf-8'))
assert len(territorio) == 22 and sum(len(t['municipios']) for t in territorio) == 340
s = s.replace('/*TERRITORIO*/[]', js(territorio))
# Padrón incorporado: establecimientos del departamento de Guatemala (herramientas/armar_padron.py).
padron = json.load(open(os.path.join(config.DATOS_APP, 'padron_guatemala.json'), encoding='utf-8'))
assert s.count('/*PADRON*/null') == 1 and len(padron['filas']) == 2588
s = s.replace('/*PADRON*/null', js(padron))
# Plantillas oficiales en Excel (PRA-FOR-122, 123 y 137, en blanco) con sus medidas para colocar las fotos.
assert s.count('/*PLANTILLAS_XLSX*/{}') == 1
s = s.replace('/*PLANTILLAS_XLSX*/{}', js(geometria_plantillas.todas()))
s = s.replace('/*CATALOGO*/[]', js(cat)).replace('/*GUIA*/{}', js(guia)).replace('/*FUENTES*/', fuentes)
# Códigos de acceso: en la página va solo la huella de cada código. Si no hay archivo de códigos, se crea uno nuevo.
if not os.path.exists(config.CODIGOS):
    codigos_acceso.crear()
    print(f'Se crearon códigos de acceso nuevos en {config.CODIGOS} (no se publican; se entregan a cada persona).')
assert s.count('/*CODIGOS*/{}') == 1
s = s.replace('/*CODIGOS*/{}', codigos_acceso.tabla_js())
# El arte del SIBE con el logotipo oficial del MINEDUC va en la aplicación misma (herramientas/arte.py).
# Si una versión nueva no encaja con el arte, se arma sin él y se avisa, para no detener el trabajo.
nota_arte = ''
try:
    s = _arte.aplicar_arte(s, 'data:image/png;base64,' + base64.b64encode(open(_arte.LOGO, 'rb').read()).decode())
    nota_arte = ', con el arte del SIBE y el logotipo del MINEDUC'
except Exception as e:
    print(f'AVISO: la versión nueva no encaja con el arte ({e!r}); se arma SIN el arte. Revisar herramientas/arte.py.')
destino = config.DESCARGABLE
os.makedirs(os.path.dirname(destino), exist_ok=True)
open(destino + '.tmp', 'w', encoding='utf-8').write(s)
os.replace(destino + '.tmp', destino)
print(f'{destino}: {len(cat)} renglones ({sum(r["tipo"] == "escolar" for r in cat)} escolares, {sum(r["tipo"] == "deportivo" for r in cat)} deportivos), {sum(len(v) for v in guia.values())} criterios de la guía, {os.path.getsize(destino)/1024:.0f} KB{nota_arte}')

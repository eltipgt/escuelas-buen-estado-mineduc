#!/usr/bin/env python3
"""probar_armado.py — arma la página en una carpeta temporal y comprueba que quedó completa.

    python3 pruebas/probar_armado.py

Usa códigos de acceso nuevos en la carpeta temporal: no toca config/ ni dist/.
"""
import json, os, re, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bien = mal = 0


def comprobar(nombre, ok):
    global bien, mal
    print(('  ok  ' if ok else ' FALLA ') + nombre)
    bien, mal = bien + bool(ok), mal + (not ok)


with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR_PRUEBAS')) as t:
    env = dict(os.environ, ESCUELAS_CODIGOS=os.path.join(t, 'codigos.txt'), ESCUELAS_DESCARGABLE=os.path.join(t, 'app.html'),
               ESCUELAS_WEB=os.path.join(t, 'web'))
    r = subprocess.run([sys.executable, 'herramientas/armar.py'], cwd=RAIZ, env=env, capture_output=True, text=True)
    comprobar('armar.py termina sin error', r.returncode == 0)
    comprobar('armar.py aplica el arte', 'con el arte del SIBE' in r.stdout and 'AVISO' not in r.stdout)
    s = open(env['ESCUELAS_DESCARGABLE'], encoding='utf-8').read()
    for marca in ('/*CATALOGO*/', '/*GUIA*/', '/*FUENTES*/', '/*TERRITORIO*/', '/*PADRON*/', '/*PLANTILLAS_XLSX*/', '/*CODIGOS*/'):
        comprobar(f'no queda el marcador {marca}', marca not in s)
    m = re.search(r'const CODIGOS = (\{[^;\n]*\});', s)
    comprobar('la tabla de códigos lleva 12 huellas nuevas (4 por usuario)',
              bool(m) and all(m.group(1).count(f"['{rol}'") == 4 for rol in ('director', 'opf', 'infra')))
    codigos = open(env['ESCUELAS_CODIGOS'], encoding='utf-8').read()
    comprobar('ningún código en claro dentro de la página', not any(c in s for c in re.findall(r'\b(?:DIR|OPF|INF)-[A-Z0-9]{6}\b', codigos)))
    comprobar('archivo de códigos solo legible por su dueño', oct(os.stat(env['ESCUELAS_CODIGOS']).st_mode & 0o777) == '0o600')
    comprobar('logotipo del MINEDUC incrustado', 'class="logo-min" src="data:image/png;base64,' in s)
    comprobar('padrón incrustado (corte 2026-10-01)', '"corte": "2026-10-01"' in s or '"corte":"2026-10-01"' in s)
    comprobar('tamaño razonable (> 1 MB)', len(s) > 1_000_000)
    r = subprocess.run([sys.executable, 'herramientas/publicar.py'], cwd=RAIZ, env=env, capture_output=True, text=True)
    comprobar('publicar.py termina sin error', r.returncode == 0)
    web = env['ESCUELAS_WEB']
    idx = open(os.path.join(web, 'index.html'), encoding='utf-8').read()
    comprobar('index.html con noindex', '<meta name="robots" content="noindex,nofollow">' in idx[:400])
    ej = json.load(open(os.path.join(web, 'solicitudes_ejemplo.json'), encoding='utf-8'))
    comprobar('6 solicitudes de ejemplo junto a la página', len(ej['solicitudes']) == 6)

print(f'\n{bien} de {bien + mal} comprobaciones correctas')
sys.exit(1 if mal else 0)

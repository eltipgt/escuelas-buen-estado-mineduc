#!/usr/bin/env python3
"""probar_servidor.py — levanta el servidor de solicitudes con una base y unos códigos temporales y prueba la API.

    python3 pruebas/probar_servidor.py            # puerto libre elegido solo
    PUERTO_PRUEBAS=8861 python3 pruebas/probar_servidor.py

No toca config/, datos/ ni dist/: todo va a una carpeta temporal que se borra al terminar.
"""
import json, os, re, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bien = mal = 0


def comprobar(nombre, ok):
    global bien, mal
    print(('  ok  ' if ok else ' FALLA ') + nombre)
    bien, mal = bien + bool(ok), mal + (not ok)


def puerto_libre():
    if os.environ.get('PUERTO_PRUEBAS'):
        return int(os.environ['PUERTO_PRUEBAS'])
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def pedir(base, ruta, cuerpo=None, ficha=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    r = urllib.request.Request(base + ruta, data=datos, method='POST' if datos is not None else 'GET')
    r.add_header('Content-Type', 'application/json')
    if ficha:
        r.add_header('Authorization', 'Bearer ' + ficha)
    try:
        with urllib.request.urlopen(r, timeout=10) as x:
            b = x.read(); tipo = x.headers.get('Content-Type', '')
            return x.status, (json.loads(b) if tipo.startswith('application/json') else b)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')


FOTO = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='

with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR_PRUEBAS')) as t:
    puerto = puerto_libre()
    env = dict(os.environ, ESCUELAS_CODIGOS=os.path.join(t, 'codigos.txt'), ESCUELAS_DESCARGABLE=os.path.join(t, 'app.html'),
               ESCUELAS_WEB=os.path.join(t, 'web'), ESCUELAS_DATOS=os.path.join(t, 'datos'), ESCUELAS_PUERTO=str(puerto), ESCUELAS_HOST='127.0.0.1')
    for paso in ('herramientas/armar.py', 'herramientas/publicar.py'):
        subprocess.run([sys.executable, paso], cwd=RAIZ, env=env, check=True, capture_output=True)
    codigos = {}
    for l in open(env['ESCUELAS_CODIGOS'], encoding='utf-8'):
        m = re.match(r'(DIR|OPF|INF)-[A-Z0-9]{6}', l)
        if m:
            codigos.setdefault(m.group(1), m.group(0))
    proc = subprocess.Popen([sys.executable, 'servidor/servidor_solicitudes.py'], cwd=RAIZ, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{puerto}/'
    try:
        for _ in range(50):
            try:
                if pedir(base, 'api/estado')[0] == 200:
                    break
            except OSError:
                time.sleep(0.1)
        st, j = pedir(base, 'api/estado')
        comprobar('api/estado responde', st == 200 and j.get('ok') and j.get('servicio') == 'solicitudes')
        st, b = pedir(base, '')
        comprobar('entrega la página (index.html)', st == 200 and b'Escuelas en buen estado' in b and b'noindex' in b[:600])
        st, _ = pedir(base, 'solicitudes_ejemplo.json')
        comprobar('entrega solicitudes_ejemplo.json', st == 200)
        st, _ = pedir(base, '../herramientas/config.py')
        comprobar('no sale de la carpeta web', st == 404)
        st, j = pedir(base, 'api/sesion', {'codigo': 'INF-ZZZZZZ', 'nombre': 'Prueba'})
        comprobar('código inventado rechazado', st == 401)
        st, j = pedir(base, 'api/sesion', {'codigo': codigos['INF'].lower().replace('-', ''), 'nombre': 'Revisora de prueba'})
        comprobar('infraestructura entra (código sin guion y en minúsculas)', st == 200 and j['rol'] == 'infra')
        inf = j.get('ficha')
        st, j = pedir(base, 'api/solicitudes', ficha=inf)
        comprobar('la bandeja trae las 6 solicitudes de ejemplo', st == 200 and len(j['solicitudes']) == 6 and all(x['ejemplo'] for x in j['solicitudes']))
        st, b = pedir(base, 'api/solicitudes.csv', ficha=inf)
        comprobar('infraestructura descarga el CSV', st == 200 and b.decode('utf-8-sig').startswith('numero,tipo,estado'))
        st, j = pedir(base, 'api/solicitudes')
        comprobar('sin sesión no se ve la bandeja', st == 401)
        st, j = pedir(base, 'api/sesion', {'codigo': codigos['DIR'], 'nombre': 'Directora de prueba', 'escuela': '01-01-9901-43'})
        comprobar('el director entra con su establecimiento', st == 200 and j['rol'] == 'director')
        dire = j.get('ficha')
        st, _ = pedir(base, 'api/solicitudes.csv', ficha=dire)
        comprobar('el director no descarga el CSV', st == 403)
        envio = {'programa': 'escolar', 'escuela': {'codigo': '01-01-9901-43', 'nombre': 'Escuela de prueba (ficticia)', 'municipio': 'Guatemala'},
                 'necesidades': [{'renglon': 'R01', 'nivel': 3, 'foto': FOTO}], 'solicitud': {'bloques': [{'items': [{'cantidad': '2', 'precio': '150'}]}]}}
        st, j = pedir(base, 'api/solicitudes', envio, ficha=dire)
        comprobar('el director envía una solicitud y recibe su número', st == 200 and re.fullmatch(r'MINEDUC-01-\d{4}', j.get('numero', '')))
        num = j.get('numero')
        st, j = pedir(base, 'api/solicitudes', envio, ficha=inf)
        comprobar('infraestructura no envía solicitudes', st == 403)
        st, j = pedir(base, f'api/solicitudes/{num}/estado', {'estado': 'aprobada'}, ficha=dire)
        comprobar('el director no puede aprobar', st == 403)
        st, j = pedir(base, f'api/solicitudes/{num}/estado', {'estado': 'observada', 'comentario': ''}, ficha=inf)
        comprobar('observar exige comentario', st == 400)
        st, j = pedir(base, f'api/solicitudes/{num}/estado', {'estado': 'aprobada', 'comentario': 'Prueba'}, ficha=inf)
        comprobar('infraestructura aprueba', st == 200 and j['estado'] == 'aprobada')
        st, j = pedir(base, 'api/solicitudes', ficha=dire)
        comprobar('el director ve su solicitud aprobada', st == 200 and any(x['numero'] == num and x['estado'] == 'aprobada' for x in j['solicitudes']))
        st, j = pedir(base, 'api/sesion', {'codigo': codigos['OPF'], 'nombre': 'OPF de otro lugar', 'escuela': '01-01-9902-43'})
        st, j = pedir(base, 'api/solicitudes', ficha=j.get('ficha'))
        comprobar('la OPF de otro establecimiento no la ve', st == 200 and not any(x['numero'] == num for x in j['solicitudes']))
        st, j = pedir(base, f'api/solicitudes/{num}', ficha=inf)
        comprobar('total calculado (Q 300.00)', st == 200 and j['total'] == 300.0)
    finally:
        proc.terminate()
        proc.wait(timeout=10)

print(f'\n{bien} de {bien + mal} comprobaciones correctas')
sys.exit(1 if mal else 0)

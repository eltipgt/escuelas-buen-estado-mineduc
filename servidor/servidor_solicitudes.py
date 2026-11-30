#!/usr/bin/env python3
"""servidor_solicitudes.py — base de datos compartida de solicitudes de «Escuelas en buen estado» (beta, 24-nov-2026).

    python3 servidor/servidor_solicitudes.py                       # 127.0.0.1:8813, sirve la página de dist/web
    python3 servidor/servidor_solicitudes.py --puerto 8813 --estatico otra/carpeta

Configuración por variables de entorno (ver .env.ejemplo y herramientas/config.py): ESCUELAS_HOST, ESCUELAS_PUERTO,
ESCUELAS_WEB, ESCUELAS_DATOS y ESCUELAS_CODIGOS. Las opciones de la línea de comandos mandan sobre ellas.

Para qué: el director(a) y el encargado(a) de la OPF envían su solicitud desde la página y le llega al personal de
infraestructura, que la revisa, la marca como revisada y la aprueba u observa. Antes, cada dispositivo guardaba lo suyo.

- Base: datos/solicitudes.sqlite (ESCUELAS_DATOS; se crea sola). La primera vez se cargan las 6 solicitudes ficticias de
  ejemplos/bandeja/solicitudes_ejemplo.json, marcadas como ejemplo.
- Entrar: con los códigos de acceso de config/codigos_acceso.txt (ESCUELAS_CODIGOS; el mismo archivo con el que se armó la página).
  El servidor devuelve una ficha de sesión que dura 7 días.
- Solo la biblioteca estándar de Python. Escucha en 127.0.0.1 por defecto: desde fuera se llega por nginx (deploy/).

API (JSON, rutas relativas a la página: api/...):
  GET  api/estado                         ¿hay servidor?  (sin sesión)
  POST api/sesion       {codigo, nombre, escuela}  → {ficha, rol, etiqueta, nombre} (escuela: código del establecimiento del director u OPF)
  POST api/solicitudes  {envío}           director u OPF: guarda la solicitud → {numero}
  GET  api/solicitudes[?programa=]        infraestructura: todas; director u OPF: las suyas y las de su establecimiento (sin fotos)
  GET  api/solicitudes/<numero>           la solicitud completa, con fotos
  POST api/solicitudes/<numero>/estado    infraestructura: {estado: revisada|aprobada|observada, comentario}
  GET  api/solicitudes.csv                infraestructura: la base en CSV (una fila por solicitud)
"""
import argparse, csv, io, json, mimetypes, os, re, secrets, sqlite3, sys, threading, time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs, unquote

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, 'herramientas'))
import config
DATOS = config.DATOS_SERVIDOR
CODIGOS = config.CODIGOS
EJEMPLOS = config.EJEMPLOS
GT = timezone(timedelta(hours=-6))
MAX_CUERPO = 40 * 1024 * 1024
ESTADOS = ('recibida', 'revisada', 'aprobada', 'observada')
ROLES = {'DIR': 'director', 'OPF': 'opf', 'INF': 'infra'}
CANDADO = threading.Lock()


class Fallo(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje); self.codigo = codigo; self.mensaje = mensaje


def ahora():
    return datetime.now(GT).strftime('%Y-%m-%dT%H:%M:%S')


def normal(c):
    return re.sub(r'[^A-Z0-9]', '', str(c or '').upper())


def leer_codigos():
    """{código normalizado: (rol, etiqueta)}; se relee en cada inicio de sesión, por si se crean códigos nuevos."""
    out = {}
    for l in open(CODIGOS, encoding='utf-8'):
        p = [x.strip() for x in l.split('|')]
        if len(p) == 3 and p[0][:3] in ROLES:
            out[normal(p[0])] = (ROLES[p[0][:3]], p[2])
    return out


def conectar():
    os.makedirs(DATOS, exist_ok=True)
    con = sqlite3.connect(os.path.join(DATOS, 'solicitudes.sqlite'), timeout=15)
    con.row_factory = sqlite3.Row
    con.execute('pragma journal_mode=wal')
    return con


def crear(con):
    con.executescript('''
      create table if not exists solicitudes (
        numero text primary key, programa text not null, estado text not null, fecha_envio text not null,
        codigo text, establecimiento text, municipio text, enviado_nombre text, enviado_rol text, enviado_etiqueta text,
        necesidades integer, total real, datos text not null, historial text not null default '[]', ejemplo integer default 0, actualizado text);
      create table if not exists sesiones (ficha text primary key, rol text, etiqueta text, nombre text, vence text, escuela text default '');
      create table if not exists correlativo (clave text primary key, n integer);''')
    if 'escuela' not in [c[1] for c in con.execute('pragma table_info(sesiones)')]:
        con.execute("alter table sesiones add column escuela text default ''")
    if not con.execute('select count(*) from solicitudes').fetchone()[0] and os.path.exists(EJEMPLOS):
        sembrar(con)
    con.commit()


# ------------------------------------------------------------------ ejemplos ficticios
def sembrar(con):
    """Carga las solicitudes ficticias (las arma ../bandeja_ejemplo/armar_ejemplos.py en el mismo formato que envía la página)."""
    for x in json.load(open(EJEMPLOS, encoding='utf-8'))['solicitudes']:
        guardar(con, x['numero'], x['datos'], x['estado'], x['historial'], etiqueta='ejemplo', ejemplo=True)


# ------------------------------------------------------------------ guardar y leer
def total_de(sol):
    t = 0.0
    for b in (sol or {}).get('bloques', []):
        for it in b.get('items', []):
            try:
                t += float(str(it.get('cantidad') or 0).replace(',', '')) * float(str(it.get('precio') or 0).replace(',', ''))
            except ValueError:
                pass
    return round(t, 2)


def guardar(con, numero, envio, estado, historial, etiqueta, ejemplo=False):
    e = envio['escuela']
    con.execute('insert or replace into solicitudes values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (numero, envio['programa'], estado, envio['fecha_envio'], e.get('codigo', ''), e.get('nombre', ''), e.get('municipio', ''),
                 envio['enviado_por'].get('nombre', ''), envio['enviado_por'].get('rol', ''), etiqueta, len(envio['necesidades']),
                 total_de(envio.get('solicitud')), json.dumps(envio, ensure_ascii=False), json.dumps(historial, ensure_ascii=False), 1 if ejemplo else 0, ahora()))


def resumen(r):
    return {'numero': r['numero'], 'programa': r['programa'], 'estado': r['estado'], 'fecha_envio': r['fecha_envio'], 'codigo': r['codigo'],
            'establecimiento': r['establecimiento'], 'municipio': r['municipio'], 'enviado_por': {'nombre': r['enviado_nombre'], 'rol': r['enviado_rol']},
            'necesidades': r['necesidades'], 'total': r['total'], 'historial': json.loads(r['historial']), 'ejemplo': bool(r['ejemplo']), 'actualizado': r['actualizado']}


def numero_nuevo(con, programa):
    """Correlativo por tipo de solicitud y año: MINEDUC-01-2026, DIGEF-01-2026."""
    anio, pref = datetime.now(GT).year, 'DIGEF' if programa == 'deportivo' else 'MINEDUC'
    n = (con.execute('select n from correlativo where clave=?', (f'{anio}|{pref}',)).fetchone() or [0])[0] + 1
    con.execute('insert or replace into correlativo values (?,?)', (f'{anio}|{pref}', n))
    return f'{pref}-{n:02d}-{anio}'


def validar_envio(j, ses):
    if not isinstance(j, dict):
        raise Fallo(400, 'El envío no es válido.')
    if j.get('programa') not in ('escolar', 'deportivo'):
        raise Fallo(400, 'Falta el tipo de solicitud (MINEDUC o DIGEF).')
    e = j.get('escuela')
    if not isinstance(e, dict) or not str(e.get('nombre', '')).strip():
        raise Fallo(400, 'Falta el establecimiento.')
    necs = j.get('necesidades')
    if not isinstance(necs, list) or not necs or len(necs) > 80:
        raise Fallo(400, 'La solicitud no tiene necesidades registradas.')
    for n in necs:
        for f in [n.get('foto')] + list(n.get('fotos_extra') or []):
            if f and not re.match(r'^data:image/(jpeg|png|webp);base64,', str(f)):
                raise Fallo(400, 'Una foto no tiene un formato válido.')
    limpio = {k: j.get(k) for k in ('programa', 'escuela', 'necesidades', 'solicitud', 'croquis')}
    limpio['fecha_envio'] = datetime.now(GT).strftime('%Y-%m-%d')
    limpio['enviado_por'] = {'nombre': ses['nombre'], 'rol': ses['rol']}
    limpio['ejemplo'] = False
    return limpio


def csv_base(filas):
    b = io.StringIO(); w = csv.writer(b)
    w.writerow(['numero', 'tipo', 'estado', 'fecha_envio', 'codigo', 'establecimiento', 'municipio', 'enviada_por', 'rol', 'necesidades', 'total_q',
                'ultima_revision_por', 'ultima_revision_fecha', 'ultimo_comentario', 'ejemplo'])
    for r in filas:
        h = json.loads(r['historial']); u = h[-1] if h else {}
        w.writerow([r['numero'], 'MINEDUC' if r['programa'] == 'escolar' else 'DIGEF', r['estado'], r['fecha_envio'], r['codigo'], r['establecimiento'], r['municipio'],
                    r['enviado_nombre'], r['enviado_rol'], r['necesidades'], f"{r['total']:.2f}", u.get('por', ''), u.get('fecha', ''), u.get('comentario', ''),
                    'sí' if r['ejemplo'] else 'no'])
    return '﻿' + b.getvalue()


# ------------------------------------------------------------------ HTTP
class Manejador(BaseHTTPRequestHandler):
    server_version = 'EscuelasSolicitudes/1'
    estatico = None

    def log_message(self, fmt, *a):
        sys.stderr.write('%s %s\n' % (ahora(), fmt % a))

    def responder(self, codigo, cuerpo, tipo='application/json; charset=utf-8', extra=None):
        datos = cuerpo if isinstance(cuerpo, bytes) else (json.dumps(cuerpo, ensure_ascii=False).encode() if not isinstance(cuerpo, str) else cuerpo.encode())
        self.send_response(codigo)
        self.send_header('Content-Type', tipo); self.send_header('Content-Length', str(len(datos)))
        self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(datos)

    def cuerpo(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > MAX_CUERPO:
            raise Fallo(413, 'La solicitud pesa demasiado (más de 40 MB). Quita algunas fotos.')
        try:
            return json.loads(self.rfile.read(n) or b'{}')
        except ValueError:
            raise Fallo(400, 'El cuerpo no es JSON.')

    def sesion(self, con, roles=None):
        f = (self.headers.get('Authorization') or '').removeprefix('Bearer ').strip()
        r = con.execute('select * from sesiones where ficha=? and vence>?', (f, ahora())).fetchone() if f else None
        if not r:
            raise Fallo(401, 'Entra con tu código de acceso.')
        if roles and r['rol'] not in roles:
            raise Fallo(403, 'Tu usuario no puede hacer esto.')
        return dict(r)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        self.atender('GET')

    def do_POST(self):
        self.atender('POST')

    def atender(self, metodo):
        ruta = urlsplit(self.path); p = unquote(ruta.path)
        i = p.find('/api/')
        try:
            if i < 0:
                if metodo != 'GET':
                    raise Fallo(405, 'Método no permitido.')
                return self.archivo(p)
            api = p[i + 5:].strip('/'); q = parse_qs(ruta.query)
            con = conectar()
            try:
                with CANDADO:
                    out = self.api(con, metodo, api, q)
                    con.commit()
            finally:
                con.close()
            if isinstance(out, tuple):
                return self.responder(200, out[0], out[1], out[2] if len(out) > 2 else None)
            self.responder(200, out)
        except Fallo as f:
            self.responder(f.codigo, {'error': f.mensaje})
        except Exception as x:  # noqa: BLE001
            self.log_message('ERROR %r', x)
            self.responder(500, {'error': 'Error del servidor.'})

    def api(self, con, metodo, api, q):
        if metodo == 'GET' and api == 'estado':
            return {'ok': True, 'servicio': 'solicitudes', 'hora': ahora()}
        if metodo == 'POST' and api == 'sesion':
            j = self.cuerpo(); c = leer_codigos().get(normal(j.get('codigo')))
            if not c:
                time.sleep(0.6)
                raise Fallo(401, 'Ese código no existe.')
            nombre = str(j.get('nombre') or '').strip()[:80]
            if len(nombre) < 3:
                raise Fallo(400, 'Escribe tu nombre.')
            f = secrets.token_urlsafe(24)
            con.execute('delete from sesiones where vence<?', (ahora(),))
            esc = str(j.get('escuela') or '').strip()[:13] if c[0] != 'infra' else ''
            esc = esc if re.fullmatch(r'\d{2}-\d{2}-\d{4}-\d{2}', esc) else ''
            con.execute('insert into sesiones (ficha, rol, etiqueta, nombre, vence, escuela) values (?,?,?,?,?,?)',
                        (f, c[0], c[1], nombre, (datetime.now(GT) + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%S'), esc))
            return {'ficha': f, 'rol': c[0], 'etiqueta': c[1], 'nombre': nombre}
        if api == 'solicitudes' and metodo == 'POST':
            ses = self.sesion(con, ('director', 'opf')); envio = validar_envio(self.cuerpo(), ses); num = numero_nuevo(con, envio['programa'])
            guardar(con, num, envio, 'recibida', [{'estado': 'recibida', 'por': ses['nombre'], 'fecha': envio['fecha_envio'], 'comentario': 'Solicitud enviada.'}], ses['etiqueta'])
            return {'numero': num, 'estado': 'recibida'}
        if api in ('solicitudes', 'solicitudes.csv') and metodo == 'GET':
            ses = self.sesion(con); sql, par = 'select * from solicitudes where 1=1', []
            if ses['rol'] != 'infra':
                if api.endswith('.csv'):
                    raise Fallo(403, 'Tu usuario no puede hacer esto.')
                # el director y la OPF del mismo establecimiento ven las mismas solicitudes
                sql += ' and (enviado_etiqueta=? or (?<>\'\' and codigo=?))'; par += [ses['etiqueta'], ses['escuela'] or '', ses['escuela'] or '']
            if q.get('programa', [''])[0] in ('escolar', 'deportivo'):
                sql += ' and programa=?'; par.append(q['programa'][0])
            filas = con.execute(sql + ' order by fecha_envio desc, numero desc', par).fetchall()
            if api.endswith('.csv'):
                return (csv_base(filas), 'text/csv; charset=utf-8', {'Content-Disposition': f'attachment; filename="solicitudes_{datetime.now(GT):%Y-%m-%d}.csv"'})
            return {'solicitudes': [resumen(r) for r in filas]}
        m = re.fullmatch(r'solicitudes/([A-Z0-9-]{4,30})(/estado)?', api)
        if m:
            ses = self.sesion(con); r = con.execute('select * from solicitudes where numero=?', (m.group(1),)).fetchone()
            if not r or (ses['rol'] != 'infra' and r['enviado_etiqueta'] != ses['etiqueta'] and not (ses['escuela'] and r['codigo'] == ses['escuela'])):
                raise Fallo(404, 'No existe esa solicitud.')
            if metodo == 'GET' and not m.group(2):
                return dict(resumen(r), datos=json.loads(r['datos']))
            if metodo == 'POST' and m.group(2):
                if ses['rol'] != 'infra':
                    raise Fallo(403, 'Solo el personal de infraestructura revisa las solicitudes.')
                j = self.cuerpo(); est = j.get('estado'); com = str(j.get('comentario') or '').strip()[:1000]
                if est not in ('revisada', 'aprobada', 'observada'):
                    raise Fallo(400, 'Estado no válido.')
                if est == 'observada' and len(com) < 5:
                    raise Fallo(400, 'Escribe qué hay que corregir.')
                h = json.loads(r['historial']) + [{'estado': est, 'por': ses['nombre'], 'fecha': datetime.now(GT).strftime('%Y-%m-%d'), 'comentario': com}]
                con.execute('update solicitudes set estado=?, historial=?, actualizado=? where numero=?', (est, json.dumps(h, ensure_ascii=False), ahora(), r['numero']))
                return resumen(con.execute('select * from solicitudes where numero=?', (r['numero'],)).fetchone())
        raise Fallo(404, 'Ruta no encontrada.')

    def archivo(self, p):
        if not self.estatico:
            raise Fallo(404, 'No encontrado.')
        rel = p.lstrip('/')
        destino = os.path.realpath(os.path.join(self.estatico, rel))
        if os.path.isdir(destino):
            destino = os.path.join(destino, 'index.html')
        if not destino.startswith(os.path.realpath(self.estatico) + os.sep) and destino != os.path.realpath(self.estatico):
            raise Fallo(404, 'No encontrado.')
        if not os.path.isfile(destino):
            raise Fallo(404, 'No encontrado.')
        tipo = mimetypes.guess_type(destino)[0] or 'application/octet-stream'
        if tipo.startswith('text/') or tipo in ('application/javascript', 'application/json'):
            tipo += '; charset=utf-8'
        self.responder(200, open(destino, 'rb').read(), tipo, {'X-Robots-Tag': 'noindex, nofollow'})


def main():
    global DATOS
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--host', default=config.HOST)
    a.add_argument('--puerto', type=int, default=config.PUERTO)
    a.add_argument('--estatico', default=config.WEB)
    a.add_argument('--datos', default=DATOS, help='carpeta de la base (para pruebas, una aparte)')
    o = a.parse_args()
    DATOS = os.path.abspath(o.datos)
    con = conectar(); crear(con); n = con.execute('select count(*) from solicitudes').fetchone()[0]; con.close()
    Manejador.estatico = os.path.realpath(o.estatico) if o.estatico else None
    print(f'Solicitudes en {o.host}:{o.puerto} · {n} en la base · página: {Manejador.estatico}', flush=True)
    ThreadingHTTPServer((o.host, o.puerto), Manejador).serve_forever()


if __name__ == '__main__':
    main()

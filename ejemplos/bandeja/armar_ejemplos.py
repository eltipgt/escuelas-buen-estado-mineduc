#!/usr/bin/env python3
"""armar_ejemplos.py — solicitudes de ejemplo (datos ficticios) para la bandeja de infraestructura (24-nov-2026).

    python3 armar_ejemplos.py     # rehace ejemplos.json y solicitudes_ejemplo.csv

Seis solicitudes inventadas: cinco de MINEDUC y una de DIGEF, en estados distintos (por revisar, revisada, aprobada y observada),
para que el personal de infraestructura pruebe la revisión. Los establecimientos, las personas, los teléfonos y los montos son
ficticios; los códigos de establecimiento usan la serie 99xx, que no existe en el padrón del MINEDUC (se comprueba abajo).
Las fotos son de Wikimedia Commons, con licencia libre; su fuente y licencia están en fuentes_fotos.json y viajan con cada foto.
La página carga solicitudes_ejemplo.json desde su misma carpeta (herramientas/publicar.py lo copia ahí); ejemplos.json es la fuente.
"""
import base64, csv, io, json, os
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = json.load(open(os.path.join(AQUI, 'fuentes_fotos.json'), encoding='utf-8'))
PADRON = {f[0] for f in json.load(open(os.path.join(AQUI, '..', '..', 'app', 'datos', 'padron_guatemala.json'), encoding='utf-8'))['filas']}


def foto(n, lado=640):
    im = Image.open(os.path.join(AQUI, 'fotos', n + '.jpg')).convert('RGB'); im.thumbnail((lado, lado))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def nec(el, foto_, dano, ubic, cant, precio, desc_foto, signos=None):
    """Una necesidad: renglón, foto, daño en la escala CONRED (0 a 4), ubicación, cantidad y precio unitario de referencia."""
    return {'elemento_id': el, 'foto': foto_, 'dano': dano, 'ubicacion': ubic, 'cantidad': cant, 'precio': precio, 'desc_foto': desc_foto, 'signos': signos or []}


E = [
    {'numero': 'MINEDUC-EJ01-2026', 'programa': 'escolar', 'estado': 'recibida', 'fecha_envio': '2026-11-20',
     'escuela': {'codigo': '01-02-9901-43', 'nombre': 'EORM Caserío Los Pinos (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'Santa Catarina Pinula',
                 'direccion': 'Caserío Los Pinos, km 18', 'area': 'Rural', 'ninos': 96, 'ninas': 104, 'director': 'Rosa Elena Pérez (ficticia)', 'telefono': '0000-0001',
                 'opf_propia': True, 'opf_codigo': 'OPF-EJ-0101', 'lat': 14.5600, 'lon': -90.4720},
     'enviado_por': {'nombre': 'Rosa Elena Pérez (ficticia)', 'rol': 'director'},
     'necesidades': [nec('R01', 'TEC_d_1', 4, 'Aula 2', 24, 185, 'Láminas dobladas y caídas sobre el aula', ['colapso']),
                     nec('R05', 'VEN_d_1', 3, 'Aula 1, ventanal norte', 6, 320, 'Vidrios quebrados en el piso del corredor'),
                     nec('R10', 'SAN_d_3', 2, 'Sanitario de niñas', 1, 1450, 'Inodoro flojo y con fuga')]},
    {'numero': 'MINEDUC-EJ02-2026', 'programa': 'escolar', 'estado': 'recibida', 'fecha_envio': '2026-11-21',
     'escuela': {'codigo': '01-08-9902-42', 'nombre': 'EOUM Colonia El Mirador (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'Mixco',
                 'direccion': '4.ª avenida 3-20, colonia El Mirador', 'area': 'Urbana', 'ninos': 212, 'ninas': 198, 'director': 'Julio César Ajcú (ficticio)', 'telefono': '0000-0002',
                 'opf_propia': True, 'opf_codigo': 'OPF-EJ-0802', 'lat': 14.6330, 'lon': -90.6060},
     'enviado_por': {'nombre': 'Ana Lucía Morales (ficticia)', 'rol': 'opf'},
     'necesidades': [nec('R21', 'MUR_d_0', 3, 'Muro del patio', 18, 140, 'Repello caído y ladrillo expuesto'),
                     nec('R09', 'R09_d_2', 2, 'Pasillo principal', 60, 38, 'Pintura descascarada')]},
    {'numero': 'MINEDUC-EJ03-2026', 'programa': 'escolar', 'estado': 'revisada', 'fecha_envio': '2026-11-18',
     'escuela': {'codigo': '01-06-9903-45', 'nombre': 'INEB Aldea Las Flores (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'Chinautla',
                 'direccion': 'Aldea Las Flores, sector 2', 'area': 'Rural', 'ninos': 77, 'ninas': 81, 'director': 'Marta Lidia Coc (ficticia)', 'telefono': '0000-0003',
                 'opf_propia': False, 'opf_codigo': '', 'lat': 14.7220, 'lon': -90.5150},
     'enviado_por': {'nombre': 'Marta Lidia Coc (ficticia)', 'rol': 'director'},
     'historial': [{'estado': 'revisada', 'por': 'Ing. Pedro Sic (ficticio)', 'fecha': '2026-11-22', 'comentario': 'Fotos y cantidades completas. Pasa a aprobación.'}],
     'necesidades': [nec('R15', 'R15_d_0', 3, 'Cerco del lado del barranco', 35, 210, 'Malla caída en 35 metros'),
                     nec('R04', 'R04_d_0', 3, 'Portón de la bodega', 1, 2300, 'Hoja de madera desprendida')]},
    {'numero': 'MINEDUC-EJ04-2026', 'programa': 'escolar', 'estado': 'aprobada', 'fecha_envio': '2026-11-16',
     'escuela': {'codigo': '01-10-9904-43', 'nombre': 'EORM Caserío El Naranjo (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'San José del Golfo',
                 'direccion': 'Caserío El Naranjo', 'area': 'Rural', 'ninos': 58, 'ninas': 63, 'director': 'Edgar Raúl Tum (ficticio)', 'telefono': '0000-0004',
                 'opf_propia': True, 'opf_codigo': 'OPF-EJ-1004', 'lat': 14.7610, 'lon': -90.3770},
     'enviado_por': {'nombre': 'Edgar Raúl Tum (ficticio)', 'rol': 'director'},
     'historial': [{'estado': 'revisada', 'por': 'Inga. Lucía Xol (ficticia)', 'fecha': '2026-11-19', 'comentario': 'Completa.'},
                   {'estado': 'aprobada', 'por': 'Inga. Lucía Xol (ficticia)', 'fecha': '2026-11-20', 'comentario': 'Aprobada para la asignación de este año.'}],
     'necesidades': [nec('R05', 'VEN_d_2', 3, 'Dirección', 4, 320, 'Ventana de la dirección quebrada'),
                     nec('R09', 'R09_d_0', 2, 'Fachada', 45, 38, 'Repello con agujeros y pintura gastada')]},
    {'numero': 'MINEDUC-EJ05-2026', 'programa': 'escolar', 'estado': 'observada', 'fecha_envio': '2026-11-19',
     'escuela': {'codigo': '01-15-9905-42', 'nombre': 'EOUM Barrio San José (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'Villa Nueva',
                 'direccion': '2.ª calle 5-10, barrio San José', 'area': 'Urbana', 'ninos': 301, 'ninas': 289, 'director': 'Silvia Beatriz Chávez (ficticia)', 'telefono': '0000-0005',
                 'opf_propia': True, 'opf_codigo': 'OPF-EJ-1505', 'lat': 14.5270, 'lon': -90.5880},
     'enviado_por': {'nombre': 'Carlos Humberto Yat (ficticio)', 'rol': 'opf'},
     'historial': [{'estado': 'observada', 'por': 'Ing. Pedro Sic (ficticio)', 'fecha': '2026-11-21',
                    'comentario': 'La grieta del marco no justifica el renglón de repello; falta la medida del cerco en metros lineales. Corregir y volver a enviar.'}],
     'necesidades': [nec('R21', 'MUR_d_1', 1, 'Aula 5, marco de la puerta', 2, 140, 'Grieta fina junto al marco'),
                     nec('R15', 'R15_d_2', 2, 'Cerco frontal', 0, 210, 'Malla floja y lona provisional')]},
    {'numero': 'DIGEF-EJ01-2026', 'programa': 'deportivo', 'estado': 'recibida', 'fecha_envio': '2026-11-22',
     'escuela': {'codigo': '01-14-9906-43', 'nombre': 'EOUM Las Brisas, cancha escolar (ejemplo)', 'departamento': 'Guatemala', 'municipio': 'Amatitlán',
                 'direccion': 'Colonia Las Brisas', 'area': 'Urbana', 'ninos': 180, 'ninas': 175, 'director': 'Óscar Iván Ramírez (ficticio)', 'telefono': '0000-0006',
                 'opf_propia': True, 'opf_codigo': 'OPF-EJ-1406', 'lat': 14.4800, 'lon': -90.6170},
     'enviado_por': {'nombre': 'Óscar Iván Ramírez (ficticio)', 'rol': 'director'},
     'necesidades': [nec('D05', 'D05_d_0', 3, 'Graderío oriente', 25, 260, 'Graderío con vegetación y concreto dañado'),
                     nec('D16', 'D16_d_1', 3, 'Área de juegos', 2, 1800, 'Columpios sin asientos ni cadenas'),
                     nec('D10', 'D10_b_1', 1, 'Cancha polideportiva', 420, 18, 'Marcaje gastado')]},
]


def main():
    for x in E:
        assert x['escuela']['codigo'] not in PADRON, x['escuela']['codigo']
        for n in x['necesidades']:
            assert n['foto'] in FUENTES, n['foto']
    fotos = sorted({n['foto'] for x in E for n in x['necesidades']})
    out = {'version': 1, 'creado': '2026-11-24', 'nota': 'Datos ficticios de ejemplo para probar la revisión de solicitudes.',
           'fotos': {n: {'img': foto(n), **FUENTES[n]} for n in fotos}, 'solicitudes': E}
    s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(AQUI, 'ejemplos.json'), 'w', encoding='utf-8').write(s)
    # la misma base, en una tabla, sin fotos: una fila por necesidad
    with open(os.path.join(AQUI, 'solicitudes_ejemplo.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['solicitud', 'tipo', 'estado', 'fecha_envio', 'codigo', 'establecimiento', 'municipio', 'enviada_por', 'renglon', 'ubicacion', 'dano_conred', 'cantidad', 'precio_q', 'subtotal_q', 'foto_fuente', 'licencia'])
        for x in E:
            for n in x['necesidades']:
                w.writerow([x['numero'], 'MINEDUC' if x['programa'] == 'escolar' else 'DIGEF', x['estado'], x['fecha_envio'], x['escuela']['codigo'], x['escuela']['nombre'], x['escuela']['municipio'],
                            x['enviado_por']['nombre'], n['elemento_id'], n['ubicacion'], n['dano'], n['cantidad'], n['precio'], n['cantidad'] * n['precio'], FUENTES[n['foto']]['url'], FUENTES[n['foto']]['licencia']])
    # las mismas solicitudes ya en el formato de envío de la página: las carga el servidor la primera vez y la página sin servidor
    cat = {r['id']: r for r in csv.DictReader(open(os.path.join(AQUI, '..', '..', 'app', 'datos', 'catalogo.csv'), encoding='utf-8'))}
    envios = []
    for x in E:
        esc = dict(x['escuela'], uid='ej-' + x['numero'].lower(), origen='muestra')
        necs, bloques = [], []
        for k, n in enumerate(x['necesidades']):
            f = out['fotos'][n['foto']]; el = cat[n['elemento_id']]
            necs.append({'uid': f"{esc['uid']}-{k}", 'elemento_id': n['elemento_id'], 'elemento': el['elemento'], 'renglon': int(el['renglon']), 'dano': n['dano'],
                         'ubicacion': n['ubicacion'], 'cantidad': n['cantidad'], 'foto': f['img'], 'fotos_extra': [], 'fotos_desc': [n['desc_foto']],
                         'fuente_foto': {'titulo': f['titulo'], 'url': f['url'], 'licencia': f['licencia']},
                         'rapida': {'signos': n['signos'], 'etiqueta': 'insegura'} if n['signos'] else None, 'fecha': x['fecha_envio']})
            bloques.append({'uid': f'b{k}', 'renglon': int(el['renglon']), 'titulo': n['ubicacion'], 'tipo': 'remozamiento',
                            'items': [{'desc': el['elemento'] + ': reparación', 'unidad': el.get('unidad') or 'global', 'cantidad': n['cantidad'], 'precio': n['precio']}]})
        mat = sum(n['cantidad'] * n['precio'] for n in x['necesidades'])
        bloques.append({'uid': 'mo', 'renglon': 19, 'titulo': '', 'tipo': 'remozamiento', 'items': [{'desc': 'Mano de obra calificada con factura', 'unidad': 'global', 'cantidad': 1, 'precio': round(mat * 0.25)}]})
        hist = [{'estado': 'recibida', 'por': x['enviado_por']['nombre'], 'fecha': x['fecha_envio'], 'comentario': 'Solicitud enviada.'}] + x.get('historial', [])
        envios.append({'numero': x['numero'], 'estado': x['estado'], 'historial': hist, 'ejemplo': True,
                       'datos': {'programa': x['programa'], 'fecha_envio': x['fecha_envio'], 'escuela': esc, 'enviado_por': x['enviado_por'], 'necesidades': necs,
                                 'solicitud': {'programa': x['programa'], 'bloques': bloques, 'mo_nc': None, 'fecha': x['fecha_envio']}, 'croquis': None, 'ejemplo': True}})
    json.dump({'app': 'escuelas-en-buen-estado', 'tipo': 'solicitudes_ejemplo', 'nota': out['nota'], 'solicitudes': envios},
              open(os.path.join(AQUI, 'solicitudes_ejemplo.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    nn = sum(len(x['necesidades']) for x in E)
    tot = sum(n['cantidad'] * n['precio'] for x in E for n in x['necesidades'])
    print(f'ejemplos.json: {len(E)} solicitudes, {nn} necesidades, {len(fotos)} fotos, {len(s) // 1024} KB · total de materiales Q {tot:,} · solicitudes_ejemplo.csv y solicitudes_ejemplo.json')


if __name__ == '__main__':
    main()

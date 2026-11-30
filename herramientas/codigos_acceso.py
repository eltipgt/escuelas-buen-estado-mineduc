#!/usr/bin/env python3
"""codigos_acceso.py — códigos de acceso de prueba de «Escuelas en buen estado» (24-nov-2026).

    python3 herramientas/codigos_acceso.py            # muestra los códigos vigentes (los crea la primera vez)
    python3 herramientas/codigos_acceso.py --nuevos   # crea otros códigos; después hay que volver a armar (herramientas/armar.py)

Los códigos quedan en claro solo en config/codigos_acceso.txt (o ESCUELAS_CODIGOS), que no se publica ni entra a git. En la página va su huella
(cyrb53), no el código. Es un control de acceso de prototipo: separa lo que ve cada usuario, no protege datos."""
import os, secrets, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
TXT = config.CODIGOS
LETRAS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'          # sin I, L, O, 0 ni 1, que se confunden
ROLES = [('director', 'DIR', 'Director(a) del establecimiento'), ('opf', 'OPF', 'Encargado(a) de la OPF'), ('infra', 'INF', 'Personal de infraestructura')]
POR_ROL = 4
M = 0xFFFFFFFF


def cyrb53(t):
    """La misma huella que calcula la página (función cyrb53 en JavaScript)."""
    h1, h2 = 0xdeadbeef, 0x41c6ce57
    for ch in t:
        h1 = ((h1 ^ ord(ch)) * 2654435761) & M
        h2 = ((h2 ^ ord(ch)) * 1597334677) & M
    h1 = ((h1 ^ (h1 >> 16)) * 2246822507) & M
    h1 ^= ((h2 ^ (h2 >> 13)) * 3266489909) & M
    h2 = ((h2 ^ (h2 >> 16)) * 2246822507) & M
    h2 ^= ((h1 ^ (h1 >> 13)) * 3266489909) & M
    return 4294967296 * (2097151 & h2) + h1


def normal(c):
    return ''.join(x for x in c.upper() if x.isalnum())


def leer():
    """[(rol, etiqueta, código)] del archivo de texto."""
    out = []
    for l in open(TXT, encoding='utf-8'):
        p = [x.strip() for x in l.split('|')]
        if len(p) == 3 and p[0][:3] in ('DIR', 'OPF', 'INF'):
            out.append(({'DIR': 'director', 'OPF': 'opf', 'INF': 'infra'}[p[0][:3]], p[2], p[0]))
    return out


def crear():
    import datetime
    lineas = ['Escuelas en buen estado · códigos de acceso de prueba', f'Creados el {datetime.date.today().isoformat()}. No se publican: se entregan a cada persona.', '',
              'Código      | Usuario                          | Etiqueta', '----------- | -------------------------------- | ---------------------']
    for rol, pre, nombre in ROLES:
        for k in range(1, POR_ROL + 1):
            cod = pre + '-' + ''.join(secrets.choice(LETRAS) for _ in range(6))
            lineas.append(f'{cod:11s} | {nombre:32s} | {nombre.split("(")[0].split(" del")[0].strip()} {k}')
    lineas += ['', 'Cómo entrar: abrir la página, escribir el código (con o sin guion, mayúsculas o minúsculas) y el nombre.',
               'El director(a) y el encargado(a) de la OPF pueden escribir además el código de su establecimiento.']
    os.makedirs(os.path.dirname(TXT), exist_ok=True)
    fd = os.open(TXT, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lineas) + '\n')


def tabla_js():
    return '{' + ', '.join(f"{cyrb53(normal(c))}: ['{rol}', '{et}']" for rol, et, c in leer()) + '}'


if __name__ == '__main__':
    if '--nuevos' in sys.argv or not os.path.exists(TXT):
        crear()
    print(open(TXT, encoding='utf-8').read())

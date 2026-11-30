"""config.py — rutas y opciones de «Escuelas en buen estado», todas relativas a la raíz del repositorio.

Cada valor se puede cambiar con una variable de entorno (ver .env.ejemplo). Si la variable trae una ruta relativa,
se toma desde la raíz del repositorio.
"""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ruta(variable, por_defecto):
    valor = os.environ.get(variable) or por_defecto
    valor = os.path.expanduser(valor)
    return valor if os.path.isabs(valor) else os.path.join(RAIZ, valor)


APP = os.path.join(RAIZ, 'app')
DATOS_APP = os.path.join(APP, 'datos')
# Página armada (un solo HTML que funciona sin servidor ni internet).
DESCARGABLE = ruta('ESCUELAS_DESCARGABLE', 'dist/escuelas_en_buen_estado.html')
# Carpeta que sirve el servidor de solicitudes o nginx (index.html + solicitudes_ejemplo.json).
WEB = ruta('ESCUELAS_WEB', 'dist/web')
# Códigos de acceso en claro: NO se publican ni entran a git. Se crean con herramientas/codigos_acceso.py.
CODIGOS = ruta('ESCUELAS_CODIGOS', 'config/codigos_acceso.txt')
# Base de datos del servidor de solicitudes.
DATOS_SERVIDOR = ruta('ESCUELAS_DATOS', 'datos')
EJEMPLOS = os.path.join(RAIZ, 'ejemplos', 'bandeja', 'solicitudes_ejemplo.json')
PUERTO = int(os.environ.get('ESCUELAS_PUERTO') or 8813)
HOST = os.environ.get('ESCUELAS_HOST') or '127.0.0.1'

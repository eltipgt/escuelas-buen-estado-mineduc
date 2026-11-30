#!/usr/bin/env python3
"""publicar.py — deja lista la carpeta web que sirve el servidor de solicitudes (o nginx directamente).

    python3 herramientas/armar.py      # primero: arma dist/escuelas_en_buen_estado.html
    python3 herramientas/publicar.py   # después: escribe dist/web/ (o ESCUELAS_WEB)

Qué deja en la carpeta web:
- index.html: la aplicación, con <meta name="robots" content="noindex,nofollow"> (prototipo: que no la indexen los buscadores);
- escuelas_en_buen_estado.html: la misma aplicación sin esa marca, para descargarla y usarla sin internet;
- solicitudes_ejemplo.json: las 6 solicitudes ficticias que carga la bandeja de infraestructura cuando no hay servidor.

Antes: la parte «página sola» de tablero_beta/armar_beta.py, que escribía en la carpeta del tablero K'atun. Aquí no se arma
el tablero ni se enlazan sus archivos.
"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

if not os.path.exists(config.DESCARGABLE):
    sys.exit(f'Falta {config.DESCARGABLE}: correr antes python3 herramientas/armar.py')
app = open(config.DESCARGABLE, encoding='utf-8').read()
assert app.index('<head>') < 200   # el primero es el de la página; los demás son de los documentos que arma
pagina = app.replace('<head>', '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
os.makedirs(config.WEB, exist_ok=True)


def escribir(nombre, texto):
    destino = os.path.join(config.WEB, nombre)
    open(destino + '.tmp', 'w', encoding='utf-8').write(texto)
    os.replace(destino + '.tmp', destino)


escribir('index.html', pagina)
escribir('escuelas_en_buen_estado.html', app)
shutil.copyfile(config.EJEMPLOS, os.path.join(config.WEB, 'solicitudes_ejemplo.json.tmp'))
os.replace(os.path.join(config.WEB, 'solicitudes_ejemplo.json.tmp'), os.path.join(config.WEB, 'solicitudes_ejemplo.json'))
print(f'{config.WEB}: index.html ({len(pagina) // 1024} KB), escuelas_en_buen_estado.html y solicitudes_ejemplo.json')

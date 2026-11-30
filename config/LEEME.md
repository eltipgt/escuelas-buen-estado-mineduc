# config/

Aquí van los archivos locales que **no entran a git**:

- `codigos_acceso.txt`: los códigos de acceso en claro (director, OPF e infraestructura). Los crea
  `python3 herramientas/codigos_acceso.py` la primera vez (o `deploy/instalar.sh`); con `--nuevos` se crean otros y hay que
  volver a armar la página (`herramientas/armar.py`), porque la página lleva la huella de cada código.

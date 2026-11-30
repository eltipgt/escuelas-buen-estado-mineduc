# Revisión antes de subir (para Diego Izaguirre)

Este repositorio se armó el 30 de noviembre de 2026 a partir de la carpeta de trabajo del hackatón. La carpeta original no
se tocó. Antes de subirlo a GitHub hace falta tu visto bueno: revisa esta lista y anota lo que haya que cambiar.

## Qué cambió respecto al original

- [ ] **Organización de los archivos:**

  | Original | Ahora |
  |---|---|
  | `descargable/plantilla.html` | `app/plantilla.html` |
  | `catalogo.csv`, `guia_danos.csv`, `territorio.json` y `padron/padron_guatemala.json` | `app/datos/` |
  | `descargable/plantillas_excel/` | `app/plantillas_excel/` |
  | `tablero_beta/arte/` | `app/arte/` |
  | `bandeja_ejemplo/` | `ejemplos/bandeja/` |
  | `evaluacion_ia/` | `docs/evaluacion_ia/` |

- [ ] **`descargable/armar_descargable.py` pasa a `herramientas/armar.py`:**
  - usa rutas relativas al repositorio;
  - ya no lee el logotipo de `/var/www/html/marca/`, que la plantilla no usaba;
  - llena la tabla de códigos de acceso (ver el punto siguiente).
- [ ] **Códigos de acceso:**
  - en la plantilla, `const CODIGOS = {…}` pasa a ser el marcador `/*CODIGOS*/{}`;
  - el armado lo llena con las huellas de `config/codigos_acceso.txt`, que no entra a git;
  - si ese archivo no existe, el armado crea 12 códigos nuevos;
  - con tu archivo de códigos actual, la página que sale es **idéntica byte por byte** a la v22b publicada (comprobado con
    `cmp`, también contra `index.html` y `solicitudes_ejemplo.json` de la carpeta web).
- [ ] **`tablero_beta/armar_propuesta_arte.py` pasa a `herramientas/arte.py`:** queda solo la función `aplicar_arte`, sin la
  parte que escribía la copia de propuesta del tablero.
- [ ] **La parte «página sola» de `tablero_beta/armar_beta.py` pasa a `herramientas/publicar.py`:**
  - escribe `dist/web/`: `index.html` con noindex, la copia para descargar y las solicitudes de ejemplo;
  - no arma el tablero K'atun ni enlaza sus archivos.
- [ ] **Servidor de solicitudes:**
  - host, puerto, carpeta web, base y códigos vienen de variables de entorno (`.env`);
  - las opciones de la línea de comandos siguen funcionando y agregué `--host`;
  - no cambió ninguna regla de la API.
- [ ] **`armar_padron.py`:** recibe la ruta del Excel como argumento.
- [ ] **`evaluar_v11.py`:**
  - la carpeta de fotos sale de `FOTOS_PRUEBA`;
  - importa `vocabulario_ia`, porque `vocab` no existía.
- [ ] **Archivos nuevos:**
  - documentación: `LEEME.md` de entrega y `CAMBIOS.md`;
  - configuración: `.env.ejemplo`, `.gitignore`, `requirements*.txt` y `VERSION`;
  - arranque e instalación: `iniciar.sh`, `deploy/instalar.sh` y las plantillas de systemd y nginx;
  - pruebas: `pruebas/probar_armado.py` (18 comprobaciones) y `pruebas/probar_servidor.py` (19 comprobaciones).

## Qué se dejó fuera

- **Datos y secretos:**
  - `descargable/codigos_acceso_prueba*.txt`, porque son los códigos en claro;
  - `servidor/datos/solicitudes.sqlite` y `datos/escuelas.db`, las bases;
  - `datos/servidor.log`.
- **Material del evento:**
  - `insumos_desafio/`, el material del desafío, que solo se cita;
  - `padron/matricula_Departamento_de_Guatemala.xlsx`, el Excel de origen del padrón.
- **Versiones anteriores:**
  - las `plantilla_v*.html` y los `parche_v*.py`;
  - `catalogo_v8..v10.csv` y `guia_danos_v8..v9.csv`;
  - `ejemplos_v10/` y `ejemplos_v11/`;
  - las copias `escuelas_en_buen_estado_*` viejas y los `.zip`.
- **Primera versión con servidor (v1):** `servidor.py`, `iniciar.sh` y `static/`.
- **Piezas del tablero y de los correos del evento:**
  - `tablero_beta/`: `web/`, `web_propuesta/`, `mineduc_vista*.py`, `armar_beta*.py`, `ver*.sh` y `correo_carlos_*.md`;
  - `descargable/correo.md` y `fuentes_katun.css`.

## Preguntas abiertas

1. **¿Va el logotipo oficial del MINEDUC en un repositorio que puede ser público?** El destino que se habló es la cuenta de
   El Taller de Innovación Pública en GitHub. Lo mismo vale para las plantillas oficiales PRA-FOR-122, 123 y 137. Si no
   deben ir, la página se arma sin el arte y los formatos se piden aparte.
2. **¿El padrón puede publicarse?** Trae nombres de establecimientos y conteos de inscritos por sexo, sin datos de personas.
   Sale del informe de matrícula que subiste el 24 de noviembre.
3. **Reparto de permisos entre director y OPF (v17):** fue una propuesta. ¿Lo confirmas o lo confirma el MINEDUC?
4. **Las pruebas de navegador** del hackatón (102 de 102 y otras) no se guardaron como archivos. ¿Quieres que se rehagan como
   pruebas automáticas?
5. **Licencia del código:** ¿cuál se pone? Todavía no hay archivo `LICENSE`.
6. **`docs/evaluacion_ia/`:** el nivel de referencia de las fotos lo puso un asistente de IA, no personal técnico, y así lo
   dice el texto. ¿Lo dejamos así o lo quitamos de la entrega?

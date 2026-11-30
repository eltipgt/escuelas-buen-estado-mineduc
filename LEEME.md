# Escuelas en buen estado

Prototipo para el desafío del **Ministerio de Educación (MINEDUC)** en el hackatón **InnovaCon 2026** (23 al 25 de noviembre
de 2026, Universidad Rafael Landívar). La pregunta del desafío era:

> «¿Cómo podríamos identificar y registrar oportunamente las necesidades de mantenimiento de los edificios escolares?»

Fuente del desafío: eltip.gt/innovacon-2026, sección de desafíos, consultada el 23 de noviembre de 2026.

- **Responsable:** Diego Izaguirre · Programador SEGEPLAN
- **Versión:** v22b (ver `VERSION` y `CAMBIOS.md`)
- **Estado:** prototipo de hackatón. No es un sistema oficial del MINEDUC.

## Qué hace

Una página web que el director o la directora de un establecimiento, el encargado o la encargada de la OPF y el personal de
infraestructura usan desde el teléfono o la computadora:

1. **Nueva solicitud:** se toma la foto del daño. La IA, que corre dentro del navegador, sugiere el renglón de trabajo y el
   nivel de daño. La persona los confirma, con la escala de evaluación rápida de CONRED, y elige el establecimiento del padrón.
2. **Prioridades:** un índice ordena qué atender primero (daño, importancia del renglón y frecuencia de uso). Infraestructura
   revisa y aprueba u observa cada necesidad.
3. **Formatos oficiales en Excel:** PRA-FOR-122 (solicitud), PRA-FOR-123 (registro fotográfico) y PRA-FOR-137 (croquis, con
   imagen satelital). Se llenan en el navegador sobre las plantillas oficiales en blanco.
4. **Solicitudes:** el director o la OPF envía la solicitud e infraestructura la recibe en una bandeja, con sus fases:
   Solicitado › Revisado › Aprobado u Observado.
5. **Seguimiento y evaluación de la mejora:** las etapas del trámite y el antes, durante y después de la obra.

Dos programas separados: **MINEDUC** (edificios escolares, 22 renglones del instructivo PRA-INS-20) y **DIGEF** (áreas
deportivas, 31 renglones del Glosario de Renglones de Trabajo).

Se puede usar de dos maneras:

| Modo | Cómo funciona | Qué hace falta |
|---|---|---|
| **Sin servidor** | Un solo archivo HTML. Los datos se guardan en el navegador de cada dispositivo y la solicitud viaja como archivo. | Abrir `dist/escuelas_en_buen_estado.html` o servir `dist/web/` como archivos estáticos |
| **Con servidor de solicitudes** | Las solicitudes llegan solas a la bandeja de infraestructura, que es compartida. | Python 3.9 o más nuevo, sin otras dependencias |

## Estructura

```
app/                plantilla de la página, letra, datos de partida, plantillas Excel oficiales y logotipo
  plantilla.html      la aplicación (HTML, CSS y JavaScript) con marcadores que llena el armado
  datos/              catálogo de renglones, guía de daños, territorio (INE) y padrón de establecimientos
  plantillas_excel/   PRA-FOR-122, 123 y 137 en blanco
  arte/               logotipo del MINEDUC (original y reducido)
herramientas/       armado y utilidades
  armar.py            arma dist/escuelas_en_buen_estado.html (un solo archivo, funciona sin internet)
  publicar.py         deja dist/web/ (index.html + ejemplos) para el servidor o nginx
  codigos_acceso.py   crea los códigos de acceso (director, OPF, infraestructura)
  arte.py             aplica el diseño del SIBE y el logotipo del MINEDUC
  config.py           rutas y opciones (variables de entorno)
  armar_padron.py     rehace el padrón desde el Excel de matrícula del MINEDUC
servidor/           servidor de solicitudes (solo biblioteca estándar de Python)
ejemplos/bandeja/   6 solicitudes ficticias para practicar la revisión
deploy/             instalar.sh, plantilla del servicio de systemd y plantilla de nginx
pruebas/            pruebas del armado y de la API
docs/evaluacion_ia/ medición de la IA con fotos de prueba
config/             archivos locales que no entran a git (códigos de acceso)
```

## Instalación

Requisitos: Linux o macOS, Python 3.9 o más nuevo y git. No hace falta instalar paquetes.

```bash
git clone <dirección-del-repositorio> escuelas-buen-estado-mineduc
cd escuelas-buen-estado-mineduc
deploy/instalar.sh
```

`instalar.sh` hace lo siguiente:

1. Crea `.env` a partir de `.env.ejemplo`.
2. Crea los códigos de acceso en `config/codigos_acceso.txt`. Son 4 por cada tipo de usuario y no entran a git.
3. Arma la página en `dist/escuelas_en_buen_estado.html`.
4. Prepara `dist/web/`.

No usa sudo ni toca el sistema.

Para dejar el servidor de solicitudes como servicio de usuario de systemd:

```bash
deploy/instalar.sh --systemd
curl -s http://127.0.0.1:8813/api/estado      # {"ok": true, "servicio": "solicitudes", ...}
```

Para publicarlo en internet, quien administra el servidor copia `deploy/nginx-escuelas.conf.plantilla`, cambia `@PREFIJO@`
y `@PUERTO@` y lo incluye en el sitio. La página usa rutas relativas, así que funciona con cualquier prefijo.

### Configuración (`.env`)

| Variable | Por defecto | Qué es |
|---|---|---|
| `ESCUELAS_HOST` | `127.0.0.1` | Dirección en la que escucha el servidor |
| `ESCUELAS_PUERTO` | `8813` | Puerto del servidor |
| `ESCUELAS_DATOS` | `datos` | Carpeta de la base `solicitudes.sqlite` |
| `ESCUELAS_CODIGOS` | `config/codigos_acceso.txt` | Códigos de acceso en claro |
| `ESCUELAS_DESCARGABLE` | `dist/escuelas_en_buen_estado.html` | Página armada |
| `ESCUELAS_WEB` | `dist/web` | Carpeta que sirve el servidor |

Las rutas relativas se toman desde la raíz del repositorio.

### Códigos de acceso

Para entrar se escribe un código. El código dice qué usuario es la persona: `DIR-…` para el director o la directora,
`OPF-…` para el encargado o la encargada de la OPF e `INF-…` para infraestructura. Se escribe con o sin guion.

- La página lleva solo la **huella** de cada código, no el código. El servidor lee el archivo en claro.
- Para cambiarlos: `python3 herramientas/codigos_acceso.py --nuevos` y volver a armar con `herramientas/armar.py` y
  `herramientas/publicar.py`.
- **Límite:** es un control de acceso de prototipo. Separa lo que ve cada usuario, pero no protege datos. Para un uso real
  hacen falta cuentas con contraseña.

## Cómo probar

```bash
./iniciar.sh                         # arma y levanta el servidor en primer plano (Ctrl+C para salir)
# abrir http://127.0.0.1:8813/ y entrar con un código de config/codigos_acceso.txt

python3 pruebas/probar_armado.py     # arma en una carpeta temporal y revisa la página (18 comprobaciones)
python3 pruebas/probar_servidor.py   # levanta el servidor con base temporal y prueba la API (19 comprobaciones)
```

Ninguna de las dos pruebas toca `config/`, `datos/` ni `dist/`.

Las pruebas de la interfaz en el navegador se hicieron con Firefox durante el hackatón; las cifras están en `CAMBIOS.md`.
Esos guiones no se conservaron.

## De dónde salen los datos

| Archivo | Fuente |
|---|---|
| `app/datos/padron_guatemala.json` | 2,588 establecimientos del departamento de Guatemala, con 426,979 inscritos (niños y niñas por separado). Viene del informe de matrícula del MINEDUC con corte al 1 de octubre de 2026. Solo trae datos del establecimiento: código, nombre, municipio, zona, departamental, nivel, sector y conteos. Se rehace con `herramientas/armar_padron.py <Excel>`. El Excel original no va en el repositorio. |
| `app/datos/territorio.json` | 22 departamentos y 340 municipios en el orden del INE, que es el orden de los códigos del MINEDUC. |
| `app/datos/catalogo.csv` | Renglones de trabajo: los 22 del instructivo PRA-INS-20 (DIPLAN) y los 31 del Glosario de la DIGEF. Lleva la importancia, la frecuencia y las frases para la IA. |
| `app/datos/guia_danos.csv` | Criterios por renglón y nivel de daño. Es una base inicial que debe validar el MINEDUC. |
| `app/plantillas_excel/` | Formatos PRA-FOR-122, 123 y 137 en blanco, del material oficial del desafío. Pertenecen al Sistema de Gestión de la Calidad del MINEDUC. |
| `app/arte/logo_mineduc_*.png` | Logotipo del encabezado de mineduc.gob.gt, consultado el 24 de noviembre de 2026. |
| `ejemplos/bandeja/` | 6 solicitudes **ficticias**. Los códigos son de la serie 99xx, que no existe en el padrón, y los teléfonos son 0000-000n. Las fotos son de Wikimedia Commons con licencia libre (`fuentes_fotos.json`). |

La IA usa CLIP ViT-B/32 con transformers.js. La primera vez que se activa, el navegador descarga unos 180 MB desde
jsdelivr y Hugging Face. Las fotos no salen del dispositivo. Su precisión es baja y sirve solo de orientación (ver
`docs/evaluacion_ia/LEEME.md`). La imagen satelital es de Esri World Imagery, la búsqueda de lugares usa OpenStreetMap y la
letra se carga de Google Fonts, con una copia incrustada para cuando no hay internet.

## Qué no incluye y por qué

- **Bases de datos con solicitudes**, porque pueden traer datos de personas y de establecimientos reales. La base se crea al
  usar el servidor, en `datos/`, que está fuera de git.
- **Códigos de acceso**, porque son secretos. Cada instalación crea los suyos.
- **El material del desafío**: ficha, dossier, acuerdo ministerial, instructivo y herramientas de mesa. Es material del evento
  y se cita aquí como fuente.
- **El Excel de matrícula** del que sale el padrón. Va solo el resumen por establecimiento.
- **Versiones anteriores de la plantilla y los parches** con los que se fue armando cada versión (v1 a v22b). El historial
  está resumido en `CAMBIOS.md`.
- **La integración con el tablero institucional donde se publicó durante el evento.** Es propia de ese servidor.

## Pendientes conocidos

- Que el MINEDUC valide los dos catálogos de renglones, la guía de daños, la equivalencia con la escala de CONRED, los
  pesos y los umbrales.
- Probar en teléfonos reales, sobre todo en iPhone (los ajustes v22 y v22b solo se probaron simulados).
- Probar la IA con fotos reales de escuelas, con el nivel puesto por personal técnico.
- Cuentas con contraseña, respaldo automático de la base y fotos fuera de la base para volúmenes grandes.

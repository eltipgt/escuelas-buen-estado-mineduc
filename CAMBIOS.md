# Cambios

Historial resumido de «Escuelas en buen estado». Todas las versiones se hicieron durante el hackatón InnovaCon 2026. Cada
versión se armaba aplicando un parche a la plantilla anterior. Esas plantillas y parches intermedios (v1 a v22b) no van en el
repositorio: aquí queda la plantilla vigente y este resumen.

## Entrega · 30 nov 2026 (repositorio)
- Se reorganizó en `app/`, `herramientas/`, `servidor/`, `ejemplos/`, `deploy/`, `pruebas/` y `docs/`, con rutas relativas
  al repositorio y configuración por variables de entorno (`.env.ejemplo`).
- La tabla de huellas de los códigos de acceso ya no viene escrita en la plantilla. La llena `herramientas/armar.py` desde
  el archivo de códigos de cada instalación.
- Con los mismos códigos, la página que arma el repositorio es idéntica, byte por byte, a la v22b con arte que se publicó
  durante el evento.
- Se agregaron un instalador (`deploy/instalar.sh`), plantillas de systemd y nginx, y pruebas del armado y de la API.

## v22b · 24 nov 2026 · arte del SIBE y arreglos para iPhone
- **Arte:** diseño del SIBE de Fabricio Mencos con el logotipo oficial del MINEDUC (`herramientas/arte.py`). Va dentro de la
  aplicación, también en la copia para usar sin internet.
- **iPhone:**
  - se reescribió la sintaxis `x ||= y`, que Safari solo entiende desde iOS 14;
  - la IA ya no se activa sola en iPhone;
  - si algo falla, la página muestra un cuadro con el error;
  - con `#diagnostico` al final de la dirección se ve el diagnóstico del navegador.
- Pruebas en Firefox: 102 de 102, 18 de 18 (croquis) y la simulación de iPhone. **No se probó en un iPhone real.**

## v21 y v22 · 24 nov 2026
- **Croquis:** siete niveles de acercamiento, con botones «−» y «+».
- **Búsqueda por coordenadas:** decimales, grados, minutos y segundos, o enlaces de Google Maps.
- **Códigos:** quedan 11 códigos de acceso.
- **iPhone, iPad y equipos con poca memoria:** la IA ya no se activa sola.

## v19 y v20 · 24 nov 2026
- **Pestaña «Solicitudes»:** el director y la OPF envían la solicitud e infraestructura la revisa en una bandeja, con
  filtros, búsqueda y CSV.
- **Servidor de solicitudes** (`servidor/`). Sin el servidor, la solicitud viaja como archivo.
- **Número correlativo:** `MINEDUC-01-2026` y `DIGEF-01-2026`.
- **PRA-FOR-122 de DIGEF:** va dirigido a la Dirección General de Educación Física.
- **Sin emojis.**

## v18 · 24 nov 2026
- Diseño del SIBE de Fabricio Mencos.
- La página va sola, sin el tablero institucional alrededor.

## v17 · 24 nov 2026
- Códigos de acceso por usuario: director, OPF e infraestructura.
- Tabla de permisos que decide qué ve cada usuario.

## v16 · 24 nov 2026
- **Daño:** escala de evaluación rápida de CONRED (niveles 0 a 4, con su habitabilidad) y 9 signos observables que suben el
  nivel mínimo.
- **Población estudiantil:** niños y niñas por separado, tomados del padrón.
- **OPF:** casilla «Tiene OPF propia» y código de la OPF.
- **Croquis automático:** la imagen satelital se pone sola si el establecimiento tiene ubicación.

## v15 · 24 nov 2026
- MINEDUC y DIGEF con sus propios renglones, en una lista desplegable.
- Código del establecimiento con o sin guiones.
- Usuarios por dispositivo.
- «Nueva inspección» pasa a llamarse «Nueva solicitud».

## v14 · 24 nov 2026
- La institución se elige al empezar.
- Lo que queda a medias se recupera.
- Los datos se llenan solos con el código o el nombre del establecimiento, desde el padrón.

## v13 · 24 nov 2026
- Solo se piden los datos que terminan en los formatos.

## v12 · 24 nov 2026
- La IA se activa por defecto.
- Una sola función de ubicación GPS, con respaldo por red y con la causa exacta cuando falla.

## v11 · 24 nov 2026
- **Padrón incorporado:** 2,588 establecimientos del departamento de Guatemala.
- **Dos programas** separados en una franja fija.
- **Croquis** con imagen satelital de Esri.
- **Vista previa** de los documentos.
- **Evaluación rápida** de seguridad.
- **IA más precisa:** nivel exacto en 19 de 34 fotos (antes 11).

## v10 · 24 nov 2026
- Formatos oficiales en Excel: PRA-FOR-122, 123 y 137, y el expediente en .zip.
- Inversión separada en remozamiento e innovación.
- Hasta 20 fotos por necesidad.
- Pestaña de seguimiento con 8 etapas.

## v9 · 23 nov 2026
- Alineada con el programa de mantenimiento: 22 renglones del PRA-INS-20 y las 7 condiciones del literal E.2.
- Revisión del técnico.
- Tope de Q75,000 y mano de obra no calificada de 10 % como máximo.

## v4 a v8 · 23 nov 2026
- **Flujo:** empieza por la foto.
- **Varias fotos por inspección,** con cruce de la IA entre ellas.
- **Pestaña «Antes · Durante · Después»** y registro fotográfico PRA-FOR-123.
- **Datos del inmueble:** con el formato del portal de remozamientos y deducción por código.
- **Documento Word.**
- **Verificación de la foto:** C2PA, IPTC y EXIF.
- **Prioridades:** jerarquía y ponderación, con su informe de análisis.
- **Tutorial.**

## v1 a v3 · 23 nov 2026
- Primera versión, con un servidor propio y CLIP en el servidor.
- Le siguió una página de un solo archivo que funciona sin servidor ni internet.
- La primera versión quedó reemplazada y no va en el repositorio.

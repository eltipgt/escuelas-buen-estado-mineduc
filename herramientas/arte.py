"""arte.py — arte de «Escuelas en buen estado»: diseño del SIBE de Fabricio Mencos con el logotipo oficial del MINEDUC (24-nov-2026).

Lo aplica herramientas/armar.py al armar la página (función aplicar_arte). Cambia solo el estilo:
- Logotipo oficial del Ministerio de Educación en la barra marina, como el del MINFIN en el SIBE: 58 px de alto (44 px en
  teléfono), mezcla «screen», filete vertical y nombre del sistema a la derecha. Sustituye al texto «Ministerio de Educación».
  El logotipo va incrustado (la página se descarga y se usa sin internet). Original: app/arte/logo_mineduc_oficial_1248x500.png,
  de https://www.mineduc.gob.gt/mineduc/images/logo.png (el del encabezado del sitio oficial), consultado el 24-nov-2026.
- Letra DM Sans cargada igual que en el SIBE (Google Fonts, mismo enlace y pesos 400 a 700 con tamaño óptico). La copia
  incrustada se conserva con otro nombre («DM Sans sin internet») para que la página siga igual sin conexión.
- Medidas del SIBE en barra, héroe, tarjetas, paneles y botones.
No cambia textos, datos, pestañas ni programa. Antes: tablero_beta/armar_propuesta_arte.py (aquí sin la parte que escribía
la copia de propuesta del tablero).
"""
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(RAIZ, "app", "arte", "logo_mineduc_blanco_174.png")   # el oficial reducido a 434 x 174 (3 veces los 58 px)

FUENTES_SIBE = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&display=swap" rel="stylesheet">\n')

MARCA_ANTES = '<span class="min"><small>Ministerio de</small><b>Educación</b></span>'
MARCA_LOGO = '<img class="logo-min" src="{}" alt="Ministerio de Educación, Gobierno de la República de Guatemala">'

CSS_ARTE = """
/* ===== Arte (propuesta 24-nov-2026): medidas del SIBE de Fabricio Mencos y logotipo del MINEDUC ===== */
/* barra: logotipo de 58 px con mezcla «screen», filete y nombre del sistema, como el MINFIN en el SIBE */
.barra-in{padding:12px 20px 0;row-gap:0}
.barra .marca{min-height:68px;gap:18px;line-height:1.15}
.marca .logo-min{height:58px;width:auto;display:block;flex:none;mix-blend-mode:screen}
.marca .nombre{padding-left:18px;border-left:1px solid rgba(191,199,217,.35)}
.marca .nombre b{display:block;font-size:24px;font-weight:700;letter-spacing:.01em}
.marca .nombre span{display:block;font-size:12px;color:var(--niebla)}
.barra .cta{font-size:15px;padding:11px 22px}
.barra nav{margin-top:4px;padding:6px 0 12px}
/* héroe, secciones, tarjetas y paneles con las medidas del SIBE */
.heroe{padding:84px 0 72px}
h2.sec{margin:72px 0 36px}
.pasos4{gap:24px}
.paso-c{padding:32px;display:flex;flex-direction:column;gap:10px}.paso-c b{margin:0}
.panel{padding:32px}
.btn{padding:11px 22px}.btn.peq{padding:6px 14px}.btn.grande{font-size:16px;padding:14px 28px}
@media (max-width:860px){
  .marca .logo-min{height:44px}
  .marca .nombre span{display:none}
  .heroe{padding:52px 0 48px}
  h2.sec{font-size:27px;margin:52px 0 24px}
  .panel{padding:22px}.paso-c{padding:32px}.pasos4{gap:24px}
}
@media (max-width:760px){
  .barra-in{padding:10px 16px 0}
  .barra .marca{flex-direction:row;align-items:center;gap:12px;min-height:48px}
  .marca .nombre{padding-left:12px;border-left:1px solid rgba(191,199,217,.35)}
  .marca .nombre b{font-size:17px;line-height:1.15}
  .barra nav{margin-top:6px}
  .barra .cta{margin:0 0 10px;font-size:13.5px;padding:8px 14px}
  .panel{padding:20px 16px}
  .btn{padding:10px 16px}.btn.grande{padding:13px 24px}
}
"""


def aplicar_arte(s, logo_uri):
    if "DM Sans sin internet" in s:   # ya lleva el arte (desde armar_descargable.py): no se aplica dos veces
        return s
    def una(a, b):
        nonlocal s
        assert s.count(a) == 1, (s.count(a), a[:90])
        s = s.replace(a, b)
    # 1. letra: el enlace de Google Fonts del SIBE, después del título de la página
    fin_titulo = s.index("</title>") + len("</title>")
    assert fin_titulo < 20000 and "fonts.googleapis.com" not in s[:fin_titulo]   # v22b trae antes del título un script de avisos
    s = s[:fin_titulo] + "\n" + FUENTES_SIBE + s[fin_titulo:]
    # 2. la DM Sans incrustada queda como respaldo sin conexión, con otro nombre, en el primer bloque de estilo
    ini = s.index("<style>")
    fin = s.index("</style>", ini)
    css = s[ini:fin]
    assert css.count("font-family: 'DM Sans';") == 1
    css = css.replace("font-family: 'DM Sans';", "font-family: 'DM Sans sin internet';")
    css, n = re.subn(r"'DM Sans'(?! sin internet)", "'DM Sans','DM Sans sin internet'", css)
    assert n >= 5, n
    css += CSS_ARTE
    s = s[:ini] + css + s[fin:]
    # 3. logotipo en la marca de la barra
    una(MARCA_ANTES, MARCA_LOGO.format(logo_uri))
    return s

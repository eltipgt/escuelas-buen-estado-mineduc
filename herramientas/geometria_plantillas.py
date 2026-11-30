"""Lee las plantillas de app/plantillas_excel/ y devuelve sus partes y medidas para incrustarlas en la página."""
import base64, os, re, zipfile
PLANTILLAS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'plantillas_excel')
def _px_col(w): return int((256 * w + int(128 / 7)) / 256 * 7)
def leer(nombre):
    z = zipfile.ZipFile(os.path.join(PLANTILLAS, nombre))
    partes = {}
    for n in z.namelist():
        d = z.read(n)
        if n.endswith(('.xml', '.rels', '.vml')): partes[n] = {'t': 'txt', 'd': d.decode('utf-8')}
        else: partes[n] = {'t': 'b64', 'd': base64.b64encode(d).decode()}
    s = partes['xl/worksheets/sheet1.xml']['d']
    fmt = re.search(r'<sheetFormatPr[^>]*>', s).group(0)
    defw = float((re.search(r'defaultColWidth="([\d.]+)"', fmt) or re.search(r'baseColWidth="([\d.]+)"', fmt) or [0, '8.43'])[1])
    defh = float(re.search(r'defaultRowHeight="([\d.]+)"', fmt).group(1))
    cols = [_px_col(defw) * 9525] * 60
    for c in re.findall(r'<col [^>]*>', s):
        a, b, w = int(re.search(r'min="(\d+)"', c).group(1)), int(re.search(r'max="(\d+)"', c).group(1)), float(re.search(r'width="([\d.]+)"', c).group(1))
        for k in range(a, min(b, 60) + 1): cols[k - 1] = _px_col(w) * 9525
    filas = [int(defh * 12700)] * 400
    for m in re.finditer(r'<row r="(\d+)"([^>]*)>', s):
        h = re.search(r'ht="([\d.]+)"', m.group(2))
        if h and int(m.group(1)) <= 400: filas[int(m.group(1)) - 1] = int(float(h.group(1)) * 12700)
    return {'partes': partes, 'geo': {'cols': cols, 'filas': filas}}
def todas(): return {k: leer(f'{k}.xlsx') for k in ('PRA-FOR-122', 'PRA-FOR-123', 'PRA-FOR-137')}

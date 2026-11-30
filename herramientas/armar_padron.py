#!/usr/bin/env python3
"""Arma app/datos/padron_guatemala.json desde el informe de matrícula del MINEDUC (Excel; el del 24-nov-2026 no va en el repositorio).
Una fila por establecimiento (código): suma hombres y mujeres. Necesita openpyxl (requirements-herramientas.txt):
    python herramientas/armar_padron.py ruta/al/matricula_Departamento_de_Guatemala.xlsx"""
import json, os, re, sys, collections, openpyxl
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) != 2:
    sys.exit(__doc__)
ws = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True).active
filas = [r[1:] for k, r in enumerate(ws.iter_rows(values_only=True)) if k >= 4 and r[4]]
NIVEL = {'PRIMARIA': 'Primaria', 'PARVULOS': 'Párvulos', 'BASICO': 'Básico', 'DIVERSIFICADO': 'Diversificado', 'PRIMARIA DE ADULTOS': 'Primaria de adultos',
         'PREPRIMARIA BILINGUE': 'Preprimaria bilingüe', 'INICIAL': 'Inicial'}
SECTOR = {'OFICIAL': 'Oficial', 'COOPERATIVA': 'Cooperativa'}
MUNI = {'GUATEMALA': 'Guatemala', 'SANTA CATARINA PINULA': 'Santa Catarina Pinula', 'SAN JOSE PINULA': 'San José Pinula', 'SAN JOSE DEL GOLFO': 'San José del Golfo',
        'PALENCIA': 'Palencia', 'CHINAUTLA': 'Chinautla', 'SAN PEDRO AYAMPUC': 'San Pedro Ayampuc', 'MIXCO': 'Mixco', 'SAN PEDRO SACATEPEQUEZ': 'San Pedro Sacatepéquez',
        'SAN JUAN SACATEPEQUEZ': 'San Juan Sacatepéquez', 'SAN RAYMUNDO': 'San Raymundo', 'CHUARRANCHO': 'Chuarrancho', 'FRAIJANES': 'Fraijanes', 'AMATITLAN': 'Amatitlán',
        'VILLA NUEVA': 'Villa Nueva', 'VILLA CANALES': 'Villa Canales', 'SAN MIGUEL PETAPA': 'San Miguel Petapa'}
est = collections.OrderedDict(); corte = set()
for dideduc, cc, muni, cod, nombre, nivel, sector, fecha, sexo, n in filas:
    assert re.fullmatch(r'\d\d-\d\d-\d{4}-\d\d', cod), cod
    assert muni in MUNI and nivel in NIVEL and sector in SECTOR and sexo in ('HOMBRES', 'MUJERES') and isinstance(n, int), (muni, nivel, sector, sexo, n)
    corte.add(fecha)
    e = est.setdefault(cod, [cod, str(nombre).strip(), MUNI[muni], cc.title() if cc != muni else '', dideduc.title(), NIVEL[nivel], SECTOR[sector], 0, 0, 0])
    e[7] += n; e[8 if sexo == 'HOMBRES' else 9] += n
assert len(corte) == 1
total = sum(e[7] for e in est.values())
assert total == sum(r[9] for r in filas) and all(e[7] == e[8] + e[9] for e in est.values())
salida = {'fuente': 'MINEDUC, informe de matrícula del departamento de Guatemala (inscritos vigentes)', 'corte': '2026-10-01', 'nota_corte': corte.pop(),
          'columnas': ['codigo', 'nombre', 'municipio', 'zona', 'departamental', 'nivel', 'sector', 'matricula', 'ninos', 'ninas'], 'filas': list(est.values())}
json.dump(salida, open(os.path.join(RAIZ, 'app', 'datos', 'padron_guatemala.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{len(est)} establecimientos, {total} inscritos, {len(filas)} filas de origen; municipios: {len({e[2] for e in est.values()})}')

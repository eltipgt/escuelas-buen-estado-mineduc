# Prueba del modelo de IA con fotos reales (23/11/2026)

Pregunta: ¿el modelo de la aplicación determina bien el nivel de daño?

## Cómo se probó
- **Modelo:** el mismo que usa la aplicación publicada: CLIP ViT-B/32 (Xenova/clip-vit-base-patch32, transformers.js 3.0.2),
  dentro de Firefox, con la función `analizarIA` de la versión 4.
- **Fotos:** 13 fotos de Wikimedia Commons con licencia libre (CC0, CC BY, CC BY-SA y dominio público). Sus títulos y
  licencias están en `fuentes_commons.json`. Las fotos no se guardan aquí: solo se usaron para la prueba.
- **Nivel de referencia:** lo puso Claude a la vista, con la guía de la aplicación. No es el juicio de un ingeniero.
  Se dejó fuera una foto que no mostraba el elemento.

## Resultado (13 fotos)
| Medida | Aciertos | % |
|---|---:|---:|
| Nivel exacto (0 a 4) | 5 de 13 | 38 % |
| A un nivel o menos | 9 de 13 | 69 % |
| Dañado (nivel 2 o más) o no dañado | 8 de 13 | 62 % |
| Reconoce el elemento de la foto | 6 de 13 | 46 % |

Al azar se acertaría el 20 % en el nivel exacto y el 50 % en dañado o no dañado.

Errores graves:
- Una fachada en buen estado salió como **crítico** (67 %).
- Una puerta de vidrio en buen estado salió como **grave**.
- En 7 de 13 fotos no reconoció el elemento: tomó muros por techo, drenaje o pintura.

| Foto | Elemento | Referencia | IA | Reconoce el elemento |
|---|---|---:|---:|---|
| Fachada en buen estado | Muros | 0 | 4 | No (techo) |
| Muro de ladrillo con grieta que lo atraviesa | Muros | 3 | 2 | No (drenaje) |
| Esquina con fisura leve | Muros | 1 | 1 | No (pintura) |
| Fisura fina en el repello | Muros | 1 | 2 | No (drenaje) |
| Aula con escritorios en buen estado | Pupitres | 0 | 0 | Sí |
| Inodoro en buen estado | Sanitarios | 0 | 2 | Sí |
| Techo plano en buen estado | Techo | 0 | 1 | Sí |
| Techo con musgo y desgaste | Techo | 1 | 0 | Sí |
| Láminas de techo retorcidas | Techo | 4 | 4 | No (columnas) |
| Puerta de vidrio decorada | Ventanas | 0 | 3 | Sí |
| Ventana circular | Ventanas | 0 | 4 | No (puertas) |
| Vidrios hechos añicos (1) | Ventanas | 3 | 3 | Sí |
| Vidrios hechos añicos (2) | Ventanas | 3 | 3 | No (malla) |

## Conclusión
El modelo carga y responde, pero **no es confiable para determinar el daño**. Rinde algo mejor que el azar y comete falsas
alarmas graves. Sirve, como mucho, de orientación; el nivel lo debe decidir quien inspecciona. Es una muestra pequeña:
hay que repetir la prueba con fotos reales de escuelas e instalaciones deportivas, con el nivel puesto por personal técnico.


## Segunda medición (24/11/2026): frases nuevas de la v11
- **Fotos:** 34 con licencia libre de Wikimedia Commons: 12 de la primera prueba y 22 nuevas (`fuentes_commons_v11.json`), de 11 renglones escolares y deportivos. El nivel de referencia lo puso Claude a la vista.
- **Cómo:** en Python, con los mismos pesos del modelo (CLIP ViT-B/32) y `evaluar_v11.py`; el vocabulario está en `vocabulario_ia.py`. No es idéntico al navegador, que usa el modelo comprimido.

| Medida (34 fotos) | Frases de la v10 | Frases de la v11 con freno |
|---|---:|---:|
| Nivel exacto | 11 | 19 |
| A un nivel o menos | 29 | 29 |
| Dañado o no dañado | 28 | 26 |
| Errores de 3 o más niveles | 1 | 1 |
| Reconoce el renglón (primer lugar), dentro del programa | 14 | 17 |
| Reconoce el renglón (entre los tres primeros), dentro del programa | 25 | 29 |

- El modelo más grande (ViT-B/16) no mejoró: 15 o 16 de 34 en nivel exacto. Se mantiene el ViT-B/32.
- Sin el freno, el nivel exacto era 20 de 34, pero con 3 errores graves; por eso se dejó el freno.
- **Conclusión:** mejora el nivel exacto, pero baja un poco en «dañado o no». Sigue sin ser confiable para decidir: orienta, y el nivel lo confirma la persona. La muestra es pequeña y las frases se ajustaron con parte de estas mismas fotos, así que el resultado real puede ser menor.


## Tercera medición (24/11/2026): frases con las palabras de CONRED
Diego pidió que la IA usara los criterios de CONRED. Con las mismas 34 fotos y el mismo freno (`ia11/conred.py`, en el área de trabajo):

| Frases | Nivel exacto | A un nivel o menos | Dañado o no | Errores de 3 o más |
|---|---:|---:|---:|---:|
| Las de la v11 (vigentes) | 19 | 29 | 26 | 1 |
| La tercera frase de cada nivel cambiada por una de CONRED | 15 | 29 | 26 | 1 |
| Una frase de CONRED agregada por nivel | 17 | 28 | 25 | 1 |
| Solo frases de CONRED | 6 | 22 | 18 | 4 |

Las palabras de CONRED (porcentajes, colapso parcial o total) no ayudan al modelo. Se mantienen las frases de la v11. CONRED se aplica en la escala con que se expresa el nivel y en los signos, que suben el nivel mínimo.

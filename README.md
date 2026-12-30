# Atlas de Faerûn

Mapa interactivo en español de Faerûn, el continente de los Reinos Olvidados, con planos de sus ciudades.

- 617 lugares del continente, cada uno con su ficha
- Planos de Aguas Profundas (122 lugares), Menzoberranzan (41), Carradoon (19), la Biblioteca Edificante (16), Mithril Hall (24), la región de Diez Ciudades (23), Bryn Shander (26), Calimport (41), Luna Plateada (43), Luskan (48), Puerta de Baldur (53) y Nuncainvierno (40)
- Buscador en español e inglés, filtros, medición de distancias y marcadores propios
- Hechos de novelas posteriores ocultos en un desplegable

## Ver la web

La carpeta `docs/` es la web completa y no necesita compilarse. Para probarla en local:

```
python3 -m http.server -d docs
```

Para publicarla con GitHub Pages: Settings > Pages > Deploy from a branch > `main` y `/docs`.

Los marcadores propios se guardan en el navegador de cada dispositivo.

## Cómo está organizado

| Ruta | Qué es |
|---|---|
| `docs/index.html` | El programa del atlas |
| `docs/mapas.json` | Lista de ciudades disponibles |
| `docs/lugares.json` y `docs/caminos.json` | Datos del continente |
| `docs/<ciudad>.json` | Fichas de cada ciudad |
| `docs/m`, `docs/c`, `docs/mz`, `docs/ca`, `docs/be`, `docs/mh`, `docs/dc`, `docs/bs`, `docs/cl`, `docs/lp`, `docs/lk`, `docs/pb`, `docs/ni` | Imágenes del continente, Aguas Profundas, Menzoberranzan, Carradoon, la Biblioteca Edificante, Mithril Hall, Diez Ciudades, Bryn Shander, Calimport, Luna Plateada, Luskan, Puerta de Baldur y Nuncainvierno |
| `generador/` | Programas y textos con los que se dibuja todo |

## Generar los mapas

Se ejecuta desde `generador/`, después de `pip install -r requirements.txt`:

- Continente: `python3 tiles.py`, `python3 merge.py` y `python3 build.py`
- Aguas Profundas: `python3 ciudad.py`
- Menzoberranzan: `python3 c_menzo.py`
- Carradoon: `python3 c_carradoon.py`
- Biblioteca Edificante: `python3 c_biblioteca.py`
- Mithril Hall: `python3 c_mithril.py`
- Diez Ciudades: `python3 c_diez.py`
- Bryn Shander: `python3 c_bryn.py`
- Calimport: `python3 c_calimport.py`
- Luna Plateada: `python3 c_luna.py`
- Luskan: `python3 c_luskan.py`
- Puerta de Baldur: `python3 c_baldur.py`
- Nuncainvierno: `python3 c_nunca.py`

Si solo cambian las fichas, basta con `python3 build.py`, `python3 ciudad.py datos` o `python3 c_menzo.py datos`.

## Añadir una ciudad

1. Escribe sus fichas en un `.txt`, con el formato de `menzo.txt`.
2. Crea un `c_<ciudad>.py` que use `motor.py`, con `c_carradoon.py` como modelo si está al aire libre o `c_menzo.py` si es subterránea.
3. Al ejecutarlo se dibujan las imágenes y la ciudad se añade sola a `mapas.json`. La clave debe coincidir con el identificador del lugar en `lugares.json`.

En las fichas, lo que va detrás de `##` se oculta como posible destripe.

## Aviso

Atlas de Faerûn is unofficial Fan Content permitted under the Fan Content Policy. Not approved/endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. ©Wizards of the Coast LLC.

El dibujo de los mapas y los textos son propios. La posición de los lugares se tomó como referencia de los mapas de Mike Schley y Jason Engle, consultados en [AideDD](https://www.aidedd.org/).

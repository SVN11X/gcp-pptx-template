# tests

Pruebas de regresión del renderizado y del linter.

- Va aquí: un script por tipo de lámina o regla en `tests/cases/case_<tema>.py`, que renderiza un mazo pequeño con `harness.py` y comprueba con `assert` lo que se ve y cuándo aparece en cada clic.
- No va aquí: mazos generados ni imágenes de prueba.
- Se ejecutan todas con `python -m unittest discover -s tests` desde la raíz del repositorio. Cada script también corre solo con `python tests/cases/<archivo>.py`.

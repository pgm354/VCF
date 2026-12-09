# Contexto para Claude

Proyecto de Pablo Jesús Galera Martínez para la asignatura Sistemas Multimedia (Máster en Ingeniería
Informática, UAL). Fork `pgm354/VCF` del repositorio de la asignatura `Sistemas-Multimedia/VCF`.

## El proyecto
- Enunciado oficial: `TODO.md`. Implementar `src/IPP.py`, un códec de vídeo con compensación de movimiento
  que extiende III (frames I/P, GOP `-G`, block matching `-M`/`-S`, bucle cerrado, optimización `J = R + λ·D`)
  y que debe mejorar las curvas tasa-distorsión de III.
- Plan en 8 pasos: `proyecto/Plan_proyecto_IPP.pdf` (generado con `proyecto/make_plan_pdf.py`).
- Se avanza **paso a paso**: Pablo quiere entender cada paso y enseñárselo al profesor, no recibirlo todo hecho.
- Entrega: un notebook a finales de enero de 2027.

## Estado actual (actualizar al terminar cada paso)
- **Paso 0 hecho** (2026-12-09): III reproduce la referencia del enunciado (2,4992 bpp, RMSE 14,4515 con
  `q = 32`). Curva RD de III en `proyecto/resultados/III_mobile32.csv` y en la sección 0 de la memoria.
- **Siguiente: paso 1**, esqueleto de `src/IPP.py` (hereda de `video_coding.CoDec`, opción `-G`, sin importar
  `III.py`); validación: `IPP.py -G 1` da lo mismo que III.
- El profesor dijo que IPP se basa en III "pero no lo llamamos": `IPP.py` no debe importar ni llamar a `III.py`.
- **2026-12-10: reunión con el profesor.** Pablo le explica el paso 0 y el plan de 8 pasos para que lo valide.
  No empezar el paso 1 hasta conocer su opinión; preguntar a Pablo qué le dijo y anotarlo en el diario.
- La memoria se ejecuta entera desde cero en los dos equipos (sobremesa unos 50 s, portátil unos 105 s) sin
  errores y con los mismos resultados; Smart App Control del portátil no bloquea nada. Las celdas dependen de
  las anteriores: ejecutar en orden desde arriba (Run All).
- Al hacer push, GitHub muestra en el repo del profesor el aviso "pgm354:ipp had recent pushes · Compare & pull
  request". Solo lo ve Pablo; no hay que pulsarlo (nunca se abren pull requests al repo del profesor).

## Documentación (mantener al día al terminar cada paso o sesión)
- **Al terminar cada paso**: actualizar "Estado actual" de este fichero, el diario y la memoria, y hacer commit
  y `git push origin ipp`. Pablo alterna entre equipos y el Claude del otro equipo solo sabe lo que está en git.
- `notebooks/memoria_IPP.ipynb`: memoria de entrega. Cada paso rellena su sección con explicación,
  código ejecutable y resultados. Se ejecuta con
  `python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=vcf memoria_IPP.ipynb`
  desde `notebooks/`. Las figuras con fotos se muestran en JPEG para que el notebook no crezca.
- `proyecto/DIARIO.md`: una entrada por sesión (fecha, hecho, decisiones, problemas, dudas, siguiente paso).
  Leerlo al empezar para saber por dónde va el proyecto.
- `proyecto/rd.py`: prepara la secuencia (`prepare_sequence`) y saca curvas RD de cualquier códec de vídeo de VCF
  (`rd_curve("III.py" | "IPP.py", ...)`). Los ficheros de trabajo van a `../trabajo` (fuera del repo) y los
  CSV de resultados a `proyecto/resultados/`.

## Ramas y sincronización entre equipos
- Se trabaja en la rama `ipp`. `main` es una copia limpia del profesor (remoto `upstream`, solo lectura).
- Pablo trabaja desde un portátil y un PC de sobremesa. Al **empezar** una sesión: `git pull`. Al **terminar**:
  actualizar el diario, commit y `git push origin ipp`, para que el otro equipo lo tenga.
- Traer cambios del profesor: `git fetch upstream`, actualizar `main` y fusionar `main` en `ipp`.

## Entorno (Windows)
- Entorno virtual fuera del repo, en `../envs/VCF`. Se prepara con `proyecto/setup_windows.ps1`.
- Smart App Control puede bloquear binarios: usar `av==17.0.0` (la 18 está bloqueada) y lanzar Jupyter con
  `python -m jupyterlab` (no `jupyter.exe`).
- Los notebooks y el README del profesor asumen Linux (`/tmp`, `wget`, `%%bash`): adaptar rutas en Windows.
- Los scripts de `src` llevan el subcomando primero: `python III.py encode ...`.
- No subir archivos de prueba (vídeos, frames, notebooks sueltos) ni `.vscode/`.

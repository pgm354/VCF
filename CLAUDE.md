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

## Documentación (mantener al día al terminar cada paso o sesión)
- `notebooks/memoria_IPP.ipynb`: memoria de entrega. Cada paso rellena su sección con explicación,
  código ejecutable y resultados.
- `proyecto/DIARIO.md`: una entrada por sesión (fecha, hecho, decisiones, problemas, dudas, siguiente paso).
  Leerlo al empezar para saber por dónde va el proyecto.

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

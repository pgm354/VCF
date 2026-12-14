# Contexto para Claude

Proyecto de Pablo Jesús Galera Martínez para la asignatura Sistemas Multimedia (Máster en Ingeniería
Informática, UAL). Fork `pgm354/VCF` del repositorio de la asignatura `Sistemas-Multimedia/VCF`.

## El proyecto
- Enunciado oficial: `TODO.md`. Implementar `src/IPP.py`, un códec de vídeo con compensación de movimiento
  que extiende III (frames I/P, GOP `-G`, block matching `-M`/`-S`, bucle cerrado, optimización `J = R + λ·D`)
  y que debe mejorar las curvas tasa-distorsión de III.
- Plan en 8 pasos: `proyecto/Plan_proyecto_IPP.pdf` (generado con `proyecto/make_plan_pdf.py`).
- Se avanza **paso a paso**: Pablo quiere entender cada paso y enseñárselo al profesor, no recibirlo todo hecho.
- **Entrega: el notebook `notebooks/IPP.ipynb`** el día del examen (primera semana de febrero de 2027). No hay
  presentación aparte ni extensión mínima o máxima: "la que necesitemos", explicando bien las cosas.

## Requisitos del profesor (reunión del 2026-12-10, detalle en el diario)
- El plan de 8 pasos le parece bien: pasos separados para ver cuánto se gana en cada uno.
- **El profesor lo ejecuta en Linux**: el notebook debe funcionar igual en Linux y Windows. Decisión: todo en
  Python (nada de `%%bash`, `!wget`, `ls` ni comandos nativos), sin preguntar el sistema operativo.
- **El notebook no puede depender del fork**: si no está dentro de una copia de VCF, descarga el VCF del profesor
  (patrón de `notebooks/download_VCF.ipynb`, pero en Python).
- **El código de `IPP.py` va dentro del notebook**: celdas `%%writefile` que escriben `src/IPP.py` por trozos,
  con la explicación entre trozo y trozo. Además se guarda `src/IPP.py` en el fork como copia de seguridad
  (es el fichero que genera el notebook; ejecutar el notebook antes de hacer commit para que coincidan).
- Ficheros de trabajo en `/tmp`, con las rutas por defecto de VCF, como en el README y sus notebooks
  (en Windows `/tmp` es `C:\tmp`).
- Parámetros: los de III más los nuevos (README: `IPP [N,G,M,S,...]`). Las letras cortas no pueden chocar con
  las de los módulos 2D. Usadas: `B H L N T a b c d e f g i l m n o p q s t w x` (y `-h`). Libres:
  `A C D E F G I J K M O P Q R S U V W X Y Z j k r u v y z`. El viejo `IPP_DCT.ipynb` del profesor usaba
  `-G -M -S -R`.
- Residuos con signo (paso 2): le da igual la interfaz en memoria o la imagen de 16 bits con offset; mejor la
  que ahorre memoria, o probar las dos.
- Secuencia de prueba: *mobile*; si encontramos otras, se pueden añadir.

## Estado actual (actualizar al terminar cada paso)
- **Paso 0 hecho** (2026-12-09): III reproduce la referencia del enunciado (2,4992 bpp, RMSE 14,4515 con
  `q = 32`). Curva RD en la sección 0 de la memoria. Verificado en los dos equipos (Windows).
- IPP se basa en III "pero no lo llamamos": `IPP.py` no debe importar ni llamar a `III.py`.
- Las celdas de la memoria dependen de las anteriores: ejecutar en orden desde arriba (Run All).

### Checklist hasta terminar el paso 1 (marcar al hacer cada punto)
1. [x] Traer los cambios del profesor a `main` y fusionarlos en `ipp` (2026-12-14, hasta `2203170`). III sigue
   dando 2,4992 / 14,4515. Instalado `jupyterlab_rise` (presentaciones RISE en JupyterLab, lo pidió el
   profesor; ya está en `setup_windows.ps1`). **En el portátil**: `git pull` y
   `..\envs\VCF\Scripts\python.exe -m pip install jupyterlab_rise`.
2. [ ] Renombrar `notebooks/memoria_IPP.ipynb` a `notebooks/IPP.ipynb` (y actualizar referencias).
3. [ ] Notebook portable (Linux primero):
   - Celda de arranque en Python: usar `../src` si existe; si no, descargar el zip del VCF del profesor
     (urllib + zipfile) e instalar requisitos con `sys.executable -m pip` (como `download_VCF.ipynb`).
   - Meter las funciones de `proyecto/rd.py` en el notebook y borrar `rd.py` (el notebook no puede depender
     del fork).
   - Extraer frames con PyAV (`av`) en vez de ffmpeg y comprobar que salen los mismos píxeles y resultados.
   - Ficheros en `/tmp` con las rutas por defecto de VCF.
4. [ ] Probar en Linux. Pendiente de decidir: WSL (no instalado en el sobremesa: `wsl --install`, aviso de
   administrador y reinicio) y/o Google Colab. Pablo: "probablemente las dos, si WSL no es mucho lío".
5. [ ] Paso 1 en el notebook: `IPP.py` en celdas `%%writefile` (hereda de `video_coding.CoDec`, mismas opciones
   que III, nueva `-G`; en este paso los P se codifican como I). Explicar cada trozo.
6. [ ] Validar: `IPP.py -G 1` (y cualquier `-G` en este paso) da los mismos ficheros, BPP y RMSE que III;
   `IPP.py encode -h` muestra todas las opciones.
7. [ ] Copia `src/IPP.py` en el fork, sección 1 de la memoria, diario, este fichero, commit y push.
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
  CSV de resultados a `proyecto/resultados/`. **Se va a meter en el notebook** (punto 3 de la checklist).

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

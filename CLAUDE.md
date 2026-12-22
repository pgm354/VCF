# Contexto para Claude

Proyecto de Pablo Jesús Galera Martínez para la asignatura Sistemas Multimedia (Máster en Ingeniería
Informática, UAL). Fork `pgm354/VCF` del repositorio de la asignatura `Sistemas-Multimedia/VCF`.

## El proyecto
- Enunciado oficial: `TODO.md`. Implementar `src/IPP.py`, un códec de vídeo con compensación de movimiento
  que extiende III (frames I/P, GOP `-G`, block matching `-M`/`-S`, bucle cerrado, optimización `J = R + λ·D`)
  y que debe mejorar las curvas tasa-distorsión de III.
- Plan en 8 pasos: `proyecto/Plan_proyecto_IPP.pdf` (generado con `proyecto/make_plan_pdf.py`).
- Explicación para Pablo con comparaciones futboleras (lo hecho y los pasos futuros):
  `proyecto/Explicacion_proyecto.pdf`, generado con `proyecto/make_explicacion_pdf.py` (necesita `reportlab`;
  usa los frames de `/tmp` si existen). Actualizarlo cuando avancen los pasos, si Pablo lo pide.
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
- **Paso 1 hecho** (2026-12-14): `IPP.py` escrito en 4 trozos `%%writefile` en la sección 1 del notebook
  (copia en `src/IPP.py`). Opciones `-T`, `-N`, `-G` (por defecto 16) en encode y decode; el manifest
  `<-e>_IPP.txt` guarda `GOP_size` y `frame_types` (`IPPP...`). Los P aún se codifican como I. Con `-G 1` y
  `-G 16` da los mismos ficheros, frames, BPP y RMSE que III (también con `-T 2D-DWT -l 3 -c PNG -q 48`).
- **Paso 2 hecho** (2026-12-22): los P codifican el residuo respecto al frame anterior reconstruido (bucle
  cerrado), sin movimiento. Todo en `IPP.py`, sin tocar módulos de VCF: `FrameCoDec` hereda del códec 2D de `-T`,
  lo hace trabajar en memoria, guarda la salida de `to_RGB` sin recortar y satura los índices del residuo.
  Con `-G 16` y `q = 32`: 2,0363 bpp, RMSE 14,4592 (−18,5 % de bytes frente a III; de −11 % con `q = 8` a −35 % con
  `q = 128`). La imagen de 16 bits con offset se descartó: los códecs 2D recortan a 8 bits al decodificar.
  Limitación: un cambio de plano con `q < 16` puede estropear un frame P (resolver en el paso 5).
- **Paso 3 hecho** (2026-12-22): *block matching* con `-M` (16) y `-S` (8; `-S 0` = paso 2), búsqueda completa
  vectorizada en NumPy, SAD de la luminancia, bordes replicados. `predict()` lee los vectores del code-stream en el
  codificador y en el decodificador. Con `q = 32`: 1,4475 bpp, RMSE 14,1227 (−42,1 % de bytes frente a III).
- **Siguiente: paso 4**, comprimir los vectores: ahora van en `<-e>_NNNN_mv.bin` como int8 sin comprimir (23 760
  bytes con `-M 16`; el 26 % de la tasa con `q = 128`). Se escriben en `encode()` y se leen en `predict()`.
- En el notebook, cada sección conserva el principio de `IPP.py` y reescribe el resto: la 2 desde `class CoDec`, la
  3 desde `class CoDec(EVC.CoDec)`. El notebook completo tarda unos 4 minutos.
- IPP se basa en III "pero no lo llamamos": `IPP.py` no debe importar ni llamar a `III.py`.
- Las celdas de la memoria dependen de las anteriores: ejecutar en orden desde arriba (Run All).

### Checklist hasta terminar el paso 1 (marcar al hacer cada punto)
1. [x] Traer los cambios del profesor a `main` y fusionarlos en `ipp` (2026-12-14, hasta `2203170`). III sigue
   dando 2,4992 / 14,4515. Instalado `jupyterlab_rise` (presentaciones RISE en JupyterLab, lo pidió el
   profesor; ya está en `setup_windows.ps1`). **En el portátil**: `git pull` y
   `..\envs\VCF\Scripts\python.exe -m pip install jupyterlab_rise`.
2. [x] Renombrar `notebooks/memoria_IPP.ipynb` a `notebooks/IPP.ipynb` (2026-12-14).
3. [x] Notebook portable (2026-12-14). Celda de arranque en Python (usa `../src` o descarga el zip del VCF del
   profesor en `~/VCF` / `$VCF_DIR` e instala requisitos si faltan); funciones `prepare_sequence`, `run_codec` y
   `rd_curve` dentro del notebook (`rd.py` borrado); frames con PyAV (idénticos píxel a píxel a ffmpeg);
   ficheros en `/tmp`; kernel `python3` como los notebooks del profesor. Probado en Windows dentro del repo y
   suelto (descargando VCF). Sin probar aún: Linux y la instalación automática de requisitos.
4. [x] Probado en Linux con **Google Colab** (2026-12-14): Run All sin errores en 1–2 min, descargando VCF e
   instalando requisitos, y coincide con la referencia. Pablo prefiere no instalar WSL. Para repetirlo, abrir
   https://colab.research.google.com/github/pgm354/VCF/blob/ipp/notebooks/IPP.ipynb y Entorno de ejecución →
   Ejecutar todas; el notebook está suelto allí, así que descarga el VCF del profesor e instala requisitos.
5. [x] Paso 1 en el notebook: `IPP.py` en celdas `%%writefile`, explicado por trozos.
6. [x] Validado: `-G 1` y `-G 16` igual que III; `IPP.py encode -h` muestra todas las opciones.
7. [x] Copia `src/IPP.py`, sección 1, diario, este fichero, commit y push. Probado también en Colab (Linux)
   con el paso 1: mismos resultados que en Windows.
- **Cómo editar `IPP.py`**: cambiar las celdas `%%writefile` del notebook (nunca solo `src/IPP.py`) y ejecutar el
  notebook para regenerar la copia antes de hacer commit.
- Al hacer push, GitHub muestra en el repo del profesor el aviso "pgm354:ipp had recent pushes · Compare & pull
  request". Solo lo ve Pablo; no hay que pulsarlo (nunca se abren pull requests al repo del profesor).

## Documentación (mantener al día al terminar cada paso o sesión)
- **Al terminar cada paso**: actualizar "Estado actual" de este fichero, el diario y la memoria, y hacer commit
  y `git push origin ipp`. Pablo alterna entre equipos y el Claude del otro equipo solo sabe lo que está en git.
- `notebooks/IPP.ipynb` (antes `memoria_IPP.ipynb`): memoria de entrega. Cada paso rellena su sección con
  explicación, código ejecutable y resultados. Se ejecuta con
  `python -m jupyter nbconvert --to notebook --execute --inplace IPP.ipynb` desde `notebooks/`, con el Python
  del entorno (su kernel `python3` es el del entorno). Las figuras con fotos se muestran en JPEG para que el
  notebook no crezca. Todo en Python: nada de `!`, `%%bash` ni comandos del sistema. Trabaja en `/tmp`.
  Para probarlo suelto: copiarlo a otra carpeta y ejecutarlo con `VCF_DIR` apuntando a una carpeta nueva.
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

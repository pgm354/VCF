# Contexto para Claude

Proyecto de Pablo Jesús Galera Martínez para la asignatura Sistemas Multimedia (Máster en Ingeniería
Informática, UAL). Fork `pgm354/VCF` del repositorio de la asignatura `Sistemas-Multimedia/VCF`.

## Reglas fijas (en cualquier equipo y chat: PC, portátil, nube o móvil)
1. **Antes de empezar**: `git pull` de `ipp`, y leer este fichero, `docs/rubrica_IPP.md` y el final de `proyecto/DIARIO.md`.
   Pablo usa dos chats que no comparten conversación: solo se enteran de lo que está en git. No trabajar a la vez en los dos.
2. **Responder en español**, hacer todo lo posible y guiar a Pablo solo en lo que tenga que hacer él.
3. **Paso a paso y con permiso**: antes de programar un paso, explicarle qué se va a hacer y esperar su visto bueno. Ir
   contándole lo que se encuentra. No empezar el siguiente paso sin que lo pida.
4. **Si hay que tocar un paso ya hecho o cambiar el plan**, avisarle antes, con el motivo y las medidas, y comprobar que los
   resultados anteriores no cambian.
5. **El mismo código en Windows y en Linux** (el profesor usa Linux): solo Python, sin comandos del sistema, con `/tmp` y
   sin suponer codificación, separadores ni mayúsculas de rutas (`encoding="utf-8"` al abrir ficheros de texto).
6. **La rúbrica manda**: decir a qué criterio ayuda cada cambio y medirlo con y sin él.
7. **Nunca** modificar módulos de VCF, el repo del profesor ni abrirle pull requests. `IPP.py` se cambia desde el notebook.
8. **Comprobar, no suponer**: comparar byte a byte con el paso anterior y probar `-T` 2D-DCT, 2D-DWT, 2D-MDCT y 2D-KLT, sobre
   todo **después de fusionar cambios del profesor**. Decir siempre qué no se ha probado.
9. **Al terminar**: notebook ejecutado entero, este fichero, diario, commit y `git push origin ipp`.

## El proyecto
- Enunciado oficial: `TODO.md`. Implementar `src/IPP.py`, un códec de vídeo con compensación de movimiento
  que extiende III (frames I/P, GOP `-G`, block matching `-M`/`-S`, bucle cerrado, optimización `J = R + λ·D`)
  y que debe mejorar las curvas tasa-distorsión de III.
- Plan en 8 pasos: `proyecto/Plan_proyecto_IPP.pdf` (generado con `proyecto/make_plan_pdf.py`).
- Explicación para Pablo con comparaciones futboleras (lo hecho y los pasos futuros):
  `proyecto/Explicacion_proyecto.pdf`, generado con `proyecto/make_explicacion_pdf.py` (necesita `reportlab`;
  usa los frames de `/tmp` si existen). Actualizarlo cuando avancen los pasos, si Pablo lo pide.
  Usa una sola historia (el narrador = codificador, el amigo con una pizarra = decodificador, la llamada = fichero);
  explica los pasos 0 a 5, y el 6 y el 7 están solo resumidos. `fallo_2D-DWT.jpg` y `mapa_modos.jpg` son figuras suyas.
  También se genera en Linux (con las fuentes Open Sans y Symbola).
- **Cómo explicarle las cosas a Pablo**: sin tecnicismos, con esa historia y con ejemplos de números reales
  (calculados con VCF, no inventados), diciendo en cada número si es lo guardado o solo una medida.
- Se avanza **paso a paso**: Pablo quiere entender cada paso y enseñárselo al profesor, no recibirlo todo hecho.
- **Entrega: `notebooks/IPP_pgm354.ipynb` y el `RD_mobile_pgm354.csv` que genera** (identificador: `pgm354`), el día del examen (primera semana de febrero de 2027). No hay
  presentación aparte ni extensión mínima o máxima: "la que necesitemos", explicando bien las cosas.

## Rúbrica (10 puntos): tenerla en cuenta SIEMPRE, en cualquier equipo
Texto completo en `docs/rubrica_IPP.md` (leerlo antes de diseñar un paso). Si choca con lo de más abajo, manda ella.
**Al proponer o terminar un paso, decir a qué criterio ayuda y medir su aportación con y sin él.**
- **Condiciones para que se evalúe:** integrantes en la primera celda; todo el código en celdas `%%writefile`
  (cada módulo en una celda, sin `.py` sueltos); ejecución de principio a fin en una copia limpia de VCF; CSV válido
  según `tools/collect_RD.ipynb` (300 frames de *mobile*, al menos 6 puntos, todos con `-G 16` escrito en `params`).
- **Corrección y validación (2):** celdas propias para bucle cerrado, `-G 1` = III y secuencia estática. El
  decodificador solo usa `<-e>_*` y toda la información auxiliar cuenta en la tasa.
- **Eficiencia (3):** BD-rate frente a H.264 con la tasa *payload*. Hasta 1,5 veces: 3; 2: 2,5; 3: 2; 4: 1,5; 6: 1.
- **Reutilización (2):** no modificar ni reimplementar módulos de VCF. Lo nuevo que sea general (p. ej. un códec
  entrópico) va en un módulo aparte, reutilizable y seleccionable como los demás.
- **Técnicas (2):** cada una justificada y medida (curva o BD-rate con y sin ella), también las que no funcionen.
- **Documentación (1):** orden final: integrantes, módulos, validaciones, curva, informe. Opciones en `-h` sin
  choques, código legible, valores por defecto razonables.
- Mientras se desarrolla, el notebook sigue por pasos; **se reordena en el paso 7** (`IPP.py` en una sola celda).

### Punto de partida medido (2026-12-23, 300 frames, `-G 16`, q = 8, 16, 32, 64, 96, 128)
- IPP del paso 3: **5,26** veces H.264 con TIFF (1 punto) y **3,30** con `-c SCAAC` (1,5 puntos). Ejemplos del
  profesor: 5,15 y 1,28. Con SCAAC y `q = 128`, los vectores sin comprimir son el 46 % del *payload*.
- El mejor ejemplo del profesor usa SCAAC, y él dice que los bloques *skip* no le compensaron (el residuo se
  codifica como una imagen completa).
- `-r` (deadzone) y `-D` (deblocking, 2D-DCT) solo existen en el decodificador: con nuestro `IPP.py` romperían el
  bucle cerrado. Para usarlos, el codificador debe aplicarlos igual al reconstruir. `deblock()` admite elegir bordes.
- Los índices van en 8 bits: con la 2D-DCT, `-q` menor que 8 se desborda.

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
  las de los módulos 2D. Usadas: `B D H L N T a b c d e f g i j l m n o p q r s t w x` (y `-h`), más
  `G M S R I K` de IPP. Libres: `A C E F J O P Q U V W X Y Z k u v y z`. El viejo `IPP_DCT.ipynb` del profesor usaba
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
- **Paso 4 hecho** (2026-12-27): los vectores se comprimen con `SCAAC` de VCF (sea cual sea `-c`), un fichero por GOP
  (`<-e>_NNNN_mv.scaac`, `NNNN` = su frame I), con `write_vectors()` y `read_vectors()` (sustituyen a `predict()`).
  **Sin predicción**: la mediana y el vecino izquierdo, medidos, ocupan más, porque SCAAC ya usa los vecinos como
  contexto. Misma imagen que el paso 3. Con 32 frames, `-c SCAAC` y `q = 32`: 0,8026 bpp, vectores de 23 760 a 3 896
  bytes. **300 frames: de 3,30 a 3,02 veces H.264** (*payload*; el límite para 2 puntos es 3).
  Revisado en el PC (Windows) el 2026-12-27: mismos resultados, incluidos los 3,02.
- Corregido a la vez un fallo con `-T 2D-DWT`: funcionaba (RMSE 18,6), se rompió al fusionar la versión nueva del profesor
  (`-j single`; 103,7) y ahora da 18,7. Con la 2D-DCT nunca falló. Sin probar: `-T 2D-LBT` (necesita `torch`).
- **Paso 5 hecho** (2027-01-02, en la nube): el codificador minimiza `SSE + R·q²·bits` (`-R` 0,7, medido como pendiente de la
  curva). Vectores con coste (`λ_mv = q·sqrt(R/3)`), frames I con paso `-I` (0,5) × `q`, nunca menor que 8 (solo con
  `-a deadzone`; con `-G 1`, igual que III), y modos de bloque `-K` (`none|intra|skip|both`, por defecto `both`).
  *Intra* = vector marcador (−S−1, −S−1) y predicción 128; más del 50 % de bloques *intra* → frame I y GOP nuevo. *Skip* =
  residuo a 0, solo si baja el coste real del frame. El manifest añade `I_QSS_ratio`. **`-R 0 -I 1 -K none` = paso 4.**
  **300 frames: de 3,02 a 2,73 veces H.264** (2 puntos; los 2,5 están en 2). Una a una: vectores 3,00; frames I 2,82; todo 2,73.
  El *skip* solo no compensa; con frames I mejores, sí. El codificador tarda algo más del doble. Sin revisar en Windows.
  Con `-S 0` no hay *intra* ni detección de cambios de plano.
- **Siguiente: paso 6** (opcional), cuando Pablo lo pida: vectores de medio píxel, etc.
- En el notebook, cada sección conserva el principio de `IPP.py` y reescribe el resto: la 2 desde `class CoDec`, la
  3 desde `class CoDec(EVC.CoDec)`, la 4 desde `MV_SUFFIX =` y la 5 desde `def estimate_motion`. El notebook completo tarda
  unos 20 minutos.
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
   https://colab.research.google.com/github/pgm354/VCF/blob/ipp/notebooks/IPP_pgm354.ipynb y Entorno de ejecución →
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
- `notebooks/IPP_pgm354.ipynb` (antes `IPP.ipynb`): memoria de entrega. Cada paso rellena su sección con
  explicación, código ejecutable y resultados. Se ejecuta con
  `python -m jupyter nbconvert --to notebook --execute --inplace IPP_pgm354.ipynb` desde `notebooks/`, con el Python
  del entorno (su kernel `python3` es el del entorno). Las figuras con fotos se muestran en JPEG para que el
  notebook no crezca. Todo en Python: nada de `!`, `%%bash` ni comandos del sistema. Trabaja en `/tmp`.
  Para probarlo suelto: copiarlo a otra carpeta y ejecutarlo con `VCF_DIR` apuntando a una carpeta nueva.
- `proyecto/DIARIO.md`: una entrada por sesión (fecha, hecho, decisiones, problemas, dudas, siguiente paso).
  Leerlo al empezar para saber por dónde va el proyecto.

## Ramas y sincronización entre equipos
- Se trabaja en la rama `ipp`. `main` es una copia limpia del profesor (remoto `upstream`, solo lectura).
- Pablo trabaja desde un portátil y un PC de sobremesa. Al **empezar** una sesión: `git pull`. Al **terminar**:
  actualizar el diario, commit y `git push origin ipp`, para que el otro equipo lo tenga.
- Traer cambios del profesor: `git fetch upstream`, actualizar `main` y fusionar `main` en `ipp`. Última: `0683d27`
  (2026-12-23). El profesor tiene su propio `CLAUDE.md`: si choca al fusionar, conservar este.

## Entorno (Windows)
- Entorno virtual fuera del repo, en `../envs/VCF`. Se prepara con `proyecto/setup_windows.ps1`.
- Desde el 2026-12-23 VCF pide también `constriction` (SCAAC) y `pandas`. **En el portátil**, tras `git pull`:
  `..\envs\VCF\Scripts\python.exe -m pip install constriction pandas` (sin comprobar con Smart App Control).
- Smart App Control puede bloquear binarios: usar `av==17.0.0` (la 18 está bloqueada) y lanzar Jupyter con
  `python -m jupyterlab` (no `jupyter.exe`).
- Los notebooks y el README del profesor asumen Linux (`/tmp`, `wget`, `%%bash`): adaptar rutas en Windows.
- Los scripts de `src` llevan el subcomando primero: `python III.py encode ...`.
- No subir archivos de prueba (vídeos, frames, notebooks sueltos) ni `.vscode/`.

# Diario de desarrollo del proyecto IPP

Registro informal de cada sesión de trabajo: qué se hizo, qué se decidió y por qué, qué falló y qué dudas
quedan para el profesor. Sirve de base para la memoria final (`notebooks/IPP.ipynb`) y la presentación.

Formato de cada entrada: fecha · hecho · decisiones · problemas · dudas · siguiente paso.

---

## 2026-12-02 · Preparación del entorno

**Hecho**
- Fork `pgm354/VCF` del repositorio de la asignatura y clonado por SSH.
- Entorno virtual `envs/VCF` (Python 3.11) fuera del repositorio, con `requirements.txt` instalado.
- JupyterLab y kernel "Python (VCF)"; extensiones de Python y Jupyter en VS Code.
- `ffmpeg` y `optipng` instalados con winget.

**Problemas y soluciones**
- Smart App Control de Windows bloquea binarios poco conocidos:
  - `av` 18.1.1 no carga → se usa `av==17.0.0`, que funciona (codifica y decodifica vídeo).
  - `jupyter.exe` del entorno bloqueado → se lanza con `python -m jupyterlab`.
  - El instalador de ImageMagick también se bloquea; no hace falta para el proyecto.
- Los notebooks y el README del profesor están pensados para Linux/Colab (`/tmp`, `wget`, `%%bash`).
- Los scripts de `src` necesitan el subcomando antes de las opciones: `python gaussian_blur.py encode -o ...`.

**Información de clase**
- Enunciado oficial: `TODO.md`. Implementar IPP como extensión de III que explote la redundancia temporal.
- Ejemplo del profesor: GOP de 16 = 1 frame I + 15 frames P.
- Se puede hacer en grupo (lo hago individualmente). Entrega: finales de enero de 2027, en un notebook.

---

## 2026-12-09 · Sincronización y plan del proyecto

**Hecho**
- Remoto `upstream` apuntando al repositorio del profesor (solo lectura). Sincronizados `main` local y el fork
  (8 commits nuevos, solo cambios para Colab; no afectan a `src`, `requirements.txt` ni `TODO.md`).
- Plan de desarrollo en 8 pasos: `proyecto/Plan_proyecto_IPP.pdf`.
- Rama `ipp` para el proyecto; `main` queda como copia limpia del repositorio de la asignatura.
- Esqueleto de la memoria (`notebooks/memoria_IPP.ipynb`) y este diario.
- Script `proyecto/setup_windows.ps1` para preparar el entorno en otro equipo.

**Decisiones**
- Documentación: notebook de memoria construido desde el principio + diario informal.
- Trabajo en dos equipos (portátil y PC de sobremesa) sincronizados a través del fork en GitHub.

**Dudas para el profesor**
- ¿Interfaz en memoria o imagen de 16 bits con offset para pasar residuos con signo a los códecs 2D?
- ¿La entrega es solo el notebook o también `IPP.py` en el fork?
- ¿Con qué secuencias se evaluará, además de *mobile*?
- ¿Qué parte del enunciado es mínima y cuál cuenta como mejora?

**Siguiente paso**
- Paso 0: ejecutar III con *mobile* (32 frames) y obtener su curva tasa-distorsión.

---

## 2026-12-09 · Preparación del PC de sobremesa

**Hecho**
- Clave SSH ed25519 propia para este PC (no se copia la del portátil), subida a GitHub.
- Fork clonado en la rama `ipp` y `proyecto/setup_windows.ps1` ejecutado sin errores: entorno `envs/VCF`,
  kernel "Python (VCF)", ffmpeg 9.1, optipng 7.9.1, `.vscode/settings.json` y remoto `upstream` solo lectura.
- Verificado: se importan numpy, cv2, skimage y av; ffmpeg responde; un notebook de prueba se ejecuta con el
  kernel "Python (VCF)" desde un JupyterLab lanzado con `python -m jupyterlab`.

**Diferencias con el portátil**
- Python del sistema 3.13 (en el portátil, 3.11). Todas las dependencias tienen wheels para 3.13.
- Smart App Control está desactivado en este PC: no hubo ningún bloqueo. Se mantiene `av==17.0.0` para que
  los dos equipos usen la misma versión (pip instala primero av 19 y el script la baja a 17).
- ffmpeg no aparece en la terminal donde se ejecuta el script (winget cambia el PATH): hay que abrir una
  terminal nueva, y lo mismo para Jupyter o VS Code si estaban abiertos.

---

## 2026-12-09 · Paso 0: III como referencia

**Hecho**
- *mobile* descargado y sus 32 primeros frames extraídos con ffmpeg en `../trabajo/mobile32` (fuera del repo).
- III con la cadena por defecto (2D-DCT 8×8, YCoCg, deadzone `q = 32`, TIFF): **2,4992 bpp y RMSE 14,4515**,
  igual que el enunciado (2,50 / 14,45). Codificar tarda unos 4 s y decodificar 2,5 s.
- Curva RD de III con `q` = 8, 12, 16, 24, 32, 48, 64, 96, 128: de 6,24 bpp (RMSE 5,3) a 0,55 bpp (RMSE 33,6).
  Guardada en `proyecto/resultados/III_mobile32.csv`.
- `proyecto/rd.py`: módulo reutilizable para preparar secuencias y sacar curvas RD (servirá para IPP).
- Sección 0 de la memoria: explicación de III, comprobación de la referencia, curva RD y comparación visual
  (original, `q = 32` y `q = 128`, donde ya se ven los bloques 8×8).

**Qué he aprendido**
- III comprime cada frame por separado: todos ocupan unos 31,5 KB con `q = 32`, aunque se parezcan al anterior.
  Ese es el margen que tiene que aprovechar IPP.
- Tasa = bytes de todos los ficheros × 8 / (frames × alto × ancho). RMSE sobre todas las muestras de la secuencia.
- Las rutas `/tmp` del enunciado no hacen falta: se pasan `-o`, `-e` y `-d` sin tocar el código.
- Los mensajes `(INFO)` de VCF salen por stderr y PowerShell los pinta en rojo, pero no son errores.

**Decisiones**
- El profesor aclaró que IPP se basa en III "pero no lo llamamos": `IPP.py` no importará `III.py`; heredará de
  `video_coding.CoDec` y usará los códecs 2D, como hace III.

**Siguiente paso**
- Paso 1: esqueleto de `src/IPP.py` con la opción `-G`; validar que `IPP.py -G 1` da lo mismo que III.

---

## Portátil al día

- Traídos los commits del sobremesa (paso 0). La memoria se ejecuta entera en el portátil sin errores
  (unos 105 s) y da los mismos resultados: 2,4992 bpp y RMSE 14,4515 con `q = 32`. Smart App Control no
  bloquea ffmpeg ni ninguna otra parte.

---

## 2026-12-14 · Reunión con el profesor (10/12) y decisiones

**Lo que dijo el profesor**
- Plan: el orden y la distribución de los pasos están bien; separarlos permite ver cuánto se gana en cada uno.
- Memoria: el propio notebook, sin presentación aparte. Sin extensión mínima ni máxima: "la que necesitemos",
  explicando bien las cosas.
- Nombre: `IPP.ipynb`. El código de `IPP.py` va dentro del notebook (o descargado desde él). Si el notebook
  llama a un `IPP.py` que no contiene entero, hay que entregarlo también.
- Entrega: el día del examen (primera semana de febrero, por confirmar).
- **Tiene que poder ejecutarlo en Linux**: no vale un notebook que solo funcione en Windows.
- Parámetros: los de III más los nuevos (`N`, `G`, `M`, `S`...), según el README actualizado. Las letras no
  pueden coincidir con las de las capas inferiores (módulos 2D).
- Residuos con signo (paso 2): le da igual interfaz en memoria o imagen de 16 bits con offset; mejor la que
  ahorre memoria, o probar las dos y quedarnos con la que vaya mejor.
- Secuencias: en principio solo *mobile*; si encontramos otras, podemos probarlas.

**Decisiones**
- Todo el notebook en Python (sin `%%bash`, `wget`, `ls`...), para que funcione igual en Linux y en Windows sin
  preguntar el sistema operativo.
- El notebook no dependerá del fork: si no está dentro de una copia de VCF, descarga el VCF del profesor.
- `IPP.py` se escribe desde el notebook con celdas `%%writefile`, por trozos y explicado. Se guarda también una
  copia `src/IPP.py` en el fork como respaldo.
- Ficheros de trabajo en `/tmp`, como en el README y los notebooks del profesor (en Windows, `C:\tmp`).
- Prueba en Linux: por decidir entre WSL (no instalado en el sobremesa) y Google Colab; probablemente las dos.
- Letras libres para IPP: `G`, `M`, `S` (y otras como `R` o `P` para λ y la precisión de los vectores).

**Cambios del profesor desde la última sincronización**
- III codifica 32 frames por defecto (`-N`), nuevo `sequence_to_video.py` (usa PyAV, sin ffmpeg), `III.ipynb`
  y README actualizados. Hay que traerlos a `main` y a `ipp`.

**Siguiente paso**
- Checklist hasta terminar el paso 1 en `CLAUDE.md`: sincronizar, renombrar a `IPP.ipynb`, hacer el notebook
  portable (Linux primero), probarlo en Linux y después el esqueleto de `IPP.py` dentro del notebook.

---

## 2026-12-14 · Sincronización con el repositorio del profesor

**Hecho**
- Aviso del profesor en el aula virtual: sincronizar por un bug de `src/III.py` (número de imágenes por defecto)
  y por el nuevo `notebooks/III.ipynb`, que enseña a hacer presentaciones con RISE en JupyterLab.
- `main` del fork actualizado al del profesor (`2203170`) y fusionado en `ipp` sin conflictos. Cambios: III
  codifica 32 frames por defecto (`-N`), `video_coding.N_FRAMES = 32`, nuevo `src/sequence_to_video.py`,
  `III.ipynb` como presentación, README y TODO revisados.
- Instalado `jupyterlab_rise` 0.43.1 (la versión de RISE para JupyterLab 4) y añadido a `setup_windows.ps1`.
- La memoria se ejecuta igual con el III nuevo: 2,4992 bpp y RMSE 14,4515 con `q = 32`.

**Observaciones**
- El profesor dice que el paquete nuevo está en `requirements.txt`, pero en su repositorio todavía no aparece.
  Para JupyterLab el paquete es `jupyterlab_rise` (`RISE` a secas es para el Notebook clásico).
- RISE en JupyterLab: el tipo de diapositiva de cada celda (Slide, Sub-slide, Fragment, Skip, Notes) se pone en
  el inspector de propiedades y la presentación se lanza con Ctrl+R. Puede servir para enseñar el proyecto.

**Siguiente paso**
- Punto 2 de la checklist: renombrar la memoria a `IPP.ipynb`.

---

## 2026-12-14 · Puntos 2 y 3: IPP.ipynb portable

**Hecho**
- Memoria renombrada a `notebooks/IPP.ipynb`.
- El notebook funciona sin comandos del sistema (ni `!`, ni `%%bash`), para que corra igual en Linux y Windows:
  - Arranque: usa `../src` si está dentro de una copia de VCF; si está suelto, descarga el zip del repositorio
    del profesor en `~/VCF` (o `$VCF_DIR`) con `urllib` y `zipfile`, e instala los requisitos si faltan.
  - Las funciones de `proyecto/rd.py` están ahora dentro del notebook (`prepare_sequence`, `run_codec`,
    `rd_curve`) y `rd.py` se ha borrado: el notebook no depende del fork.
  - Frames extraídos con PyAV en vez de ffmpeg: comprobado que los 32 frames son idénticos píxel a píxel.
  - Ficheros en `/tmp`, como los notebooks del profesor (en Windows, `C:\tmp`).
  - Kernel `python3` (el estándar, como los notebooks del profesor) en vez de "Python (VCF)", que solo existe
    en mis equipos.
- Probado en Windows dentro del repo (60 s) y suelto, descargando VCF (56 s): 2,4992 bpp y RMSE 14,4515.

**Pendiente**
- Probarlo en Linux (punto 4) y la instalación automática de requisitos en un entorno sin ellos.

**Siguiente paso**
- Punto 4: decidir cómo probar en Linux (WSL y/o Colab).

---

## 2026-12-14 · Punto 4: prueba en Linux con Google Colab

**Hecho**
- `IPP.ipynb` abierto en Colab directamente desde el fork
  (`colab.research.google.com/github/pgm354/VCF/blob/ipp/notebooks/IPP.ipynb`) y ejecutado entero (Run All):
  sin errores, en 1–2 minutos. Descargó el VCF del profesor, instaló los requisitos y coincidió con la
  referencia (2,50 bpp, RMSE 14,45).

**Decisiones**
- Las pruebas en Linux se hacen con Colab en vez de WSL (no hace falta instalar nada en el PC).
- Qué demuestra: que funciona en Linux, suelto y en un entorno limpio, como lo ejecutará el profesor. No
  garantiza sus versiones exactas de Python y paquetes.

**Siguiente paso**
- Punto 5: paso 1, esqueleto de `IPP.py` dentro del notebook.

---

## 2026-12-14 · Paso 1: esqueleto de IPP.py

**Hecho**
- `IPP.py` escrito dentro del notebook (sección 1) en cuatro trozos `%%writefile`, cada uno explicado:
  cabecera y opciones, carga del códec 2D, codificador y decodificador. Al ejecutar el notebook se genera
  `src/IPP.py`, que se guarda en el fork como copia de respaldo.
- `IPP.CoDec` hereda de `video_coding.CoDec` y usa el códec 2D elegido con `-T`; no importa ni llama a III.
- Opciones: `-T`, `-N` (32) y la nueva `-G` (tamaño del GOP, 16 por defecto), en el codificador y en el
  decodificador. El frame `i` es I si `i % G == 0`; los P todavía se codifican como I.
- El manifest `<-e>_IPP.txt` guarda `GOP_size` y `frame_types` (por ejemplo `IPPPPPPPPPPPPPPPIPPP...`).

**Validación**
- `IPP.py encode -h` muestra las opciones de IPP y las de toda la cadena 2D (también con otras cadenas).
- Con `q = 32`, `-G 1` y `-G 16` generan los mismos 64 ficheros comprimidos (byte a byte), los mismos 32 frames
  (píxel a píxel) y el mismo BPP y RMSE que III (2,4992 / 14,4515).
- Comprobado también con otra cadena (`-T 2D-DWT -l 3 -c PNG -q 48`): 320 ficheros idénticos a los de III.

**Qué he aprendido**
- Cómo arranca un códec de VCF: cada módulo añade sus opciones al importarse; `main.main()` crea el `CoDec`,
  llama a `encode()` o `decode()` y luego a `bye()`, que calcula BPP y RMSE.
- Por qué `-h` muestra todas las opciones: la ayuda se procesa cuando ya están importados todos los módulos.

**Siguiente paso**
- Repetir la prueba en Colab con el paso 1. Después, paso 2: frames P con el residuo respecto al frame anterior
  reconstruido (bucle cerrado) y residuos con signo.
- **Colab (Linux):** el notebook con el paso 1 se ejecuta entero y da los mismos resultados que en Windows
  (-G 1 y -G 16 idénticos a III).

---

## 2026-12-14 · PDF explicativo del proyecto

- Nuevo `proyecto/Explicacion_proyecto.pdf` (11 páginas, generado con `proyecto/make_explicacion_pdf.py`):
  explica con comparaciones futboleras qué es IPP, cómo se mide (BPP, RMSE, q, J), las redundancias, la cadena 2D,
  el repositorio, los pasos 0 y 1, el bucle cerrado y los pasos 2 a 7, con un glosario al final.
  No sustituye al plan ni al guion de la reunión.
- En el sobremesa se ha instalado `reportlab` en el entorno (hacía falta para generar los PDF).

---

## 2026-12-22 · Paso 2: frames P con residuo en bucle cerrado

**Hecho** (sesión de Claude en la nube, Linux)
- Los frames P codifican `frame - frame anterior reconstruido`. Codificador y decodificador reconstruyen con la
  misma función, `reconstruct()`.
- `FrameCoDec`, subclase del códec 2D elegido con `-T`, lo hace trabajar con imágenes en memoria.
- Sección 2 del notebook escrita y notebook ejecutado entero sin errores.

**Decisiones**
- Interfaz en memoria y no imagen de 16 bits con offset: todos los códecs 2D recortan a [0, 255] y truncan a 8 bits
  al decodificar, así que la segunda exigiría modificarlos.
- Se guarda la salida de `to_RGB`, antes del recorte. Comparado con usar la salida recortada: con `q = 8`, RMSE 5,29
  en vez de 5,95; con `q = 32`, 14,46 en vez de 14,66.
- El filtro `-f` se aplica solo a la imagen que se muestra, nunca a la referencia (el codificador no lo conoce).

**Resultados** (*mobile*, 32 frames, `-G 16`)
- `q = 32`: 2,0363 bpp y RMSE 14,4592 (III: 2,4992 y 14,4515), un 18,5 % menos de bytes.
- IPP mejora `J` con los nueve `q`: de un 10,8 % menos de bytes (`q = 8`) a un 34,8 % (`q = 128`).
- Con `q = 32`, `-G 4`, `8`, `16` y `32` dan casi la misma tasa; el RMSE sube con el GOP (14,16 / 14,27 / 14,46 / 14,71).

**Validación**
- `-G 1` idéntico a III, referencias del codificador iguales a los frames decodificados y secuencia estática con
  frames P casi gratis (640 bytes frente a 31 470 del I).
- Funciona también con 2D-DWT, KLT y MDCT, YCrCb, color-DCT, sin transformada de color, Huffman y
  `-f gaussian_blur` (secuencia sintética de 4 frames).

**Problemas**
- Un residuo grande con `q` pequeño no cabía en los índices de 8 bits y daba la vuelta: ahora se satura. Aun así, un
  cambio de plano con `q < 16` puede estropear un frame P. Se resolverá en el paso 5.
- Con `-a LloydMax` y la 2D-DCT, III ya da un RMSE enorme (122) en la secuencia sintética; IPP también (143).
- `-T no_spatial_transform` gasta más en IPP que en III (1,78 frente a 1,52 bpp en la secuencia sintética).
- `-f NLM` falla igual en III: su opción `-t` choca con la de la transformada de color.
- 2D-LBT sin probar (necesita torch).

**Siguiente paso**
- Probar el notebook en Colab y en Windows. Después, paso 3: estimación y compensación de movimiento.

---

## 2026-12-22 · Paso 3: estimación y compensación de movimiento

**Hecho** (misma sesión en la nube)
- *Block matching* con bloques `-M` y rango `-S`. Búsqueda completa: el bucle recorre los desplazamientos y NumPy
  calcula la SAD de todos los bloques a la vez (codificar 32 frames tarda unos 6 s con `-S 8`).
- Vectores en `<-e>_NNNN_mv.bin` (2 bytes por vector, sin comprimir hasta el paso 4).
- Sección 3 del notebook escrita y notebook ejecutado entero sin errores.

**Decisiones**
- Por defecto `-M 16 -S 8`, los valores del `IPP_DCT` del profesor. Con `q = 32`, `-S 16` solo ahorra un 0,4 %;
  `-M 8` baja algo `J` (15,50 frente a 15,57) pero gasta un 15 % de la tasa en vectores.
- En los empates gana el vector más corto. La referencia se amplía repitiendo los bordes.
- El codificador escribe los vectores y los lee con la misma función que el decodificador.

**Resultados** (*mobile*, 32 frames, `-G 16`)
- `q = 32`: 1,4475 bpp y RMSE 14,1227. Un 42,1 % menos de bytes que III y un 28,9 % menos que el paso 2.
- Mejora `J` con los nueve `q`: de un 22,8 % menos de bytes que III (`q = 8`) a un 60,3 % (`q = 96`).

**Validación**
- `-G 1` idéntico a III, `-S 0` idéntico al paso 2 y bucle cerrado.
- Con un movimiento conocido, más del 95 % de los vectores interiores son los correctos.
- Funciona con las mismas cadenas 2D que el paso 2 y con tamaños no múltiplos de `M`.

**Pendiente**
- En las zonas lisas los vectores son caóticos: se tratará en el paso 5 (coste de los vectores en la búsqueda).

**Siguiente paso**
- Probar el notebook en Colab y en Windows. Después, paso 4: codificar los vectores.

---

## 2026-12-23 · Rúbrica del profesor y sincronización

**Hecho** (sobremesa)
- Fusionados los cambios del profesor hasta `0683d27`: rúbrica (`docs/rubrica_IPP.md`), `tools/collect_RD.ipynb`
  (compara con H.264), `H264.py`, `SCAAC.py`, `deblocking.py` (`-D`), `deadzone.py -r` y tasa *payload*.
- Identificador de grupo: `pgm354`. Notebook renombrado a `notebooks/IPP_pgm354.ipynb`, con los integrantes en la
  primera celda. La rúbrica queda resumida en `CLAUDE.md` para tenerla en cuenta en los dos equipos.
- Instalados `constriction` y `pandas` en el sobremesa (en el portátil, pendiente).

**Resultados** (*mobile*, 300 frames, `-G 16`, 6 valores de `q`)
- IPP del paso 3: 5,26 veces la tasa de H.264 con TIFF y 3,30 con `-c SCAAC` (1 y 1,5 puntos de 3).
- Con SCAAC y `q = 128`, los vectores sin comprimir son el 46 % del *payload*.

**Validación**
- Notebook ejecutado entero en Windows con el VCF nuevo, sin errores.
- Con `q = 32`, IPP genera los mismos 94 ficheros, byte a byte, con el VCF anterior y con el nuevo.
- Las cifras de IPP cambian en la cuarta cifra decimal entre Linux y Windows (1,4475 y 1,4474 bpp) por el redondeo
  en coma flotante. Las de III son iguales.

**Siguiente paso**
- Paso 4: comprimir los vectores, reutilizando los códecs entrópicos de VCF.

---

## 2026-12-23 · PDF explicativo rehecho

- `proyecto/Explicacion_proyecto.pdf` reescrito (14 páginas) hasta el paso 3 y con el plan del paso 4: una sola
  historia de fútbol y ejemplos con números reales. Los pasos 5 a 7 no cambian.
- Datos medidos para el paso 4 (*mobile*, 32 frames, `q = 32`): el 50 % de los vectores son iguales al de su
  izquierda y el 90 % se diferencian en 1 píxel o menos. Son 792 bytes por frame P sin comprimir.

---

## 2026-12-27 · Paso 4: codificación de los vectores

**Hecho**
- Los vectores de los frames P se comprimen con SCAAC, el códec entrópico de VCF: un fichero por GOP. No se ha
  programado ningún compresor ni se ha tocado ningún módulo de VCF.
- Sección 4 de la memoria: peso de los vectores, comparación de alternativas, código, validaciones y resultados.

**Decisiones**
- Sin predicción. El plan era restar la mediana de los vecinos, pero medido ocupa más (4 316 bytes frente a 3 896
  con `q = 32`): SCAAC ya usa los vecinos como contexto. El vecino izquierdo y el frame anterior son aún peores.
- Un fichero por GOP: por frame ocuparía un 50 % más (5 900 bytes) y todo junto solo un 5 % menos (3 698), pero los
  GOP dejarían de ser independientes.

**Resultados**
- *mobile*, 32 frames, `-c SCAAC`: el fichero baja del 1,6 % (`q = 8`) al 34,4 % (`q = 128`), con la misma imagen.
- 300 frames, tasa *payload*: de 3,30 a 3,02 veces H.264. El límite para subir de 1,5 a 2 puntos es 3.

**Validación**
- Residuos y frames idénticos, byte a byte, a los del paso 3 con los 9 valores de `q`. `-G 1` = III, `-S 0` = paso 2,
  bucle cerrado y secuencia estática. Notebook ejecutado entero en Linux, sin errores.

**Problemas**
- Los frames P salían mal con `-T 2D-DWT` (RMSE 91,8): la versión nueva del profesor suma el 128 en otro sitio.
  Corregido en `FrameCoDec` (paso 2); ahora RMSE 7,9 en la misma secuencia sintética.

**Siguiente paso**
- Paso 5: decisiones con `J = R + λ·D` y bloques *skip*.

---

## 2026-12-27 · Revisión del paso 4 en el PC y PDF actualizado

**Hecho**
- El paso 4 se hizo en el chat de la nube. Revisado aquí de forma independiente y **aceptado**.
- PDF explicativo actualizado (15 páginas): paso 4 hecho y arreglo de la 2D-DWT.
- `CLAUDE.md`: nueva sección de reglas fijas para cualquier equipo y chat.

**Validación (Windows)**
- Con `q` = 8, 32 y 128, TIFF y SCAAC: residuos y frames idénticos, byte a byte, a los del paso 3. `-G 1` = III y
  `-S 0` = paso 2. También con `-G 7 -M 32`.
- Restar el vecino izquierdo (4 928 bytes) o la mediana (4 324) ocupa más que no predecir (3 904), con `q = 32`.
- Notebook ejecutado entero en Windows: 89 celdas, sin errores, y genera el mismo `IPP.py` que está en git.
- 300 frames: 3,02 veces H.264 (*payload*), igual que en Linux.
- 2D-DCT, 2D-DWT, 2D-MDCT y 2D-KLT funcionan (RMSE entre 17,8 y 18,7 con `q = 48`, 8 frames). 2D-LBT, sin probar.

**Problemas**
- El fallo de la 2D-DWT entró al fusionar los cambios del profesor el día 23, porque solo se comprobó la 2D-DCT. Antes
  de la fusión, RMSE 18,6; después, 103,7; con el arreglo, 18,7 (8 frames, `q = 48`).

**Siguiente paso**
- Paso 5, cuando Pablo lo pida. Repasar antes con él el paso 4.

---

## 2027-01-02 · Paso 5: optimización tasa-distorsión

**Hecho**
- `IPP.py` decide mirando lo que ocupa y lo que falla: coste `SSE + R·q²·bits`. Sección 5 del notebook.
- Vectores con coste, frames I con más calidad, bloques *skip* e *intra*, y frame I en los cambios de plano.
- Opciones nuevas: `-R` (0,7), `-I` (0,5) y `-K` (`both`). Con `-R 0 -I 1 -K none` es idéntico al paso 4.
- PDF explicativo actualizado con el paso 5. Su script ya funciona también en Linux.

**Decisiones**
- `R = 0,7` no es un ajuste a ojo: es la pendiente medida de la curva RD, dividida entre `q²`.
- *Intra* no necesita un fichero de modos: usa un vector imposible. *Skip* no necesita avisar al decodificador.
- El *skip* se acepta por frame solo si el coste real, medido tras codificar, baja.

**Resultados**
- 300 frames, *payload*, SCAAC: de 3,02 a 2,73 veces H.264 (de 1,5 a 2 puntos). Una a una: vectores con coste 3,00;
  frames I mejores 2,82; *skip* e *intra* 2,73.
- El *skip* solo empeora un poco (−0,75 % frente a −1,03 % sin él); con frames I mejores ahorra (de −7,8 % a −10,3 %).
- *Intra* es neutro en *mobile*. En un cambio de plano fabricado evita que se estropee el frame con `q` pequeño.

**Validación**
- Todo apagado = paso 4, `-G 1` = III, `-S 0` = paso 2 (byte a byte), bucle cerrado, estática, cambio de plano y objeto que
  aparece. Con todo apagado, también es idéntico al paso 4 con 2D-DWT, 2D-MDCT y 2D-KLT. Notebook ejecutado entero en Linux.
- Sin probar: Windows, Colab y 2D-LBT.

**Problemas**
- El codificador tarda algo más del doble, porque prueba dos versiones de cada frame P. El decodificador, lo mismo.

**Siguiente paso**
- Paso 6 (opcional), cuando Pablo lo pida. Para 2,5 puntos hay que bajar de 2 veces H.264.

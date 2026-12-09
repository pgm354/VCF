# Diario de desarrollo del proyecto IPP

Registro informal de cada sesión de trabajo: qué se hizo, qué se decidió y por qué, qué falló y qué dudas
quedan para el profesor. Sirve de base para la memoria final (`notebooks/memoria_IPP.ipynb`) y la presentación.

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

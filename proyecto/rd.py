'''Curvas tasa-distorsión de los códecs de vídeo de VCF (III, IPP, ...).

Uso desde la línea de comandos (desde la carpeta VCF):

    python proyecto/rd.py                       # III con mobile, 32 frames
    python proyecto/rd.py -q 16 32 64           # otros pasos de cuantización
    python proyecto/rd.py --codec IPP.py --name IPP_G16 -- -G 16

Uso desde un notebook:

    import rd
    frames = rd.prepare_sequence()                 # descarga y extrae los frames
    puntos = rd.rd_curve("III.py", frames, qs=[16, 32, 64])

Los frames, los code-streams y los decodificados se guardan en la carpeta de
trabajo (por defecto ../trabajo, fuera del repositorio), nunca en el repo.
Los resultados (CSV) se guardan en proyecto/resultados/.
'''

import os
import re
import csv
import sys
import argparse
import subprocess
import urllib.request

PROYECTO = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(PROYECTO)
SRC = os.path.join(REPO, "src")
WORK = os.path.join(os.path.dirname(REPO), "trabajo")
RESULTADOS = os.path.join(PROYECTO, "resultados")

VIDEO_URL = "http://www.hpca.ual.es/~vruiz/videos/mobile_352x288x30x420x300.mp4"
DEFAULT_QS = [8, 12, 16, 24, 32, 48, 64, 96, 128]

RATE_RE = re.compile(r"Rate: (\d+) bytes, ([\d.]+) bits/pixel")
RMSE_RE = re.compile(r"Distortion: RMSE = ([\d.]+)")


def prepare_sequence(url=VIDEO_URL, n_frames=32, work=WORK):
    '''Descarga el vídeo (si no está ya) y extrae sus n_frames primeros
    frames como <work>/<nombre><n_frames>/original_NNNN.png.
    Devuelve el prefijo de los frames (<...>/original).'''
    video = os.path.join(work, os.path.basename(url))
    name = os.path.basename(url).split("_")[0]          # "mobile"
    out_dir = os.path.join(work, f"{name}{n_frames}")
    prefix = os.path.join(out_dir, "original")
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.isfile(video):
        print(f"Descargando {url} ...")
        urllib.request.urlretrieve(url, video)
    if not all(os.path.isfile(f"{prefix}_{i:04d}.png") for i in range(n_frames)):
        print(f"Extrayendo {n_frames} frames en {out_dir} ...")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-i", video, "-frames:v", str(n_frames),
                        "-start_number", "0", prefix + "_%04d.png"], check=True)
    return prefix


def run_codec(codec, frames_prefix, q, extra_args=(), tag=None):
    '''Codifica y decodifica la secuencia con <codec> (por ejemplo III.py)
    y paso de cuantización q. Devuelve (bytes, BPP, RMSE).'''
    out_dir = os.path.dirname(frames_prefix)
    tag = tag or os.path.splitext(codec)[0]
    encoded = os.path.join(out_dir, f"{tag}_q{q}_encoded")
    decoded = os.path.join(out_dir, f"{tag}_q{q}_decoded")
    common = ["-q", str(q), *extra_args]
    for cmd in (["encode", "-o", frames_prefix, "-e", encoded, *common],
                ["decode", "-e", encoded, "-d", decoded, *common]):
        p = subprocess.run([sys.executable, codec, *cmd], cwd=SRC,
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"{codec} {cmd[0]} -q {q} ha fallado:\n{p.stderr[-2000:]}")
    log = p.stderr + p.stdout          # VCF escribe los mensajes en stderr
    rate, rmse = RATE_RE.search(log), RMSE_RE.search(log)
    if not (rate and rmse):
        raise RuntimeError(f"No encuentro la tasa o el RMSE en la salida de {codec}:\n{log[-2000:]}")
    return int(rate.group(1)), float(rate.group(2)), float(rmse.group(1))


def rd_curve(codec, frames_prefix, qs=DEFAULT_QS, extra_args=(), tag=None, verbose=True):
    '''Puntos (q, bytes, BPP, RMSE) de la curva RD de <codec>.'''
    points = []
    for q in qs:
        nbytes, bpp, rmse = run_codec(codec, frames_prefix, q, extra_args, tag)
        points.append((q, nbytes, bpp, rmse))
        if verbose:
            print(f"q = {q:4d}   {bpp:7.4f} bits/píxel   RMSE = {rmse:8.4f}")
    return points


def save_csv(points, fn):
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    with open(fn, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["q", "bytes", "BPP", "RMSE"])
        w.writerows(points)


def load_csv(fn):
    with open(fn, newline="") as f:
        return [(int(r["q"]), int(r["bytes"]), float(r["BPP"]), float(r["RMSE"]))
                for r in csv.DictReader(f)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codec", default="III.py", help="Códec de vídeo de src/ (por defecto III.py)")
    ap.add_argument("--name", default=None, help="Nombre del CSV de resultados (por defecto, el del códec)")
    ap.add_argument("-n", "--frames", type=int, default=32, help="Número de frames (por defecto 32)")
    ap.add_argument("-q", "--qs", type=int, nargs="+", default=DEFAULT_QS, help="Pasos de cuantización")
    ap.add_argument("extra", nargs="*", help="Opciones extra para el códec (tras --)")
    a = ap.parse_args()
    name = a.name or os.path.splitext(a.codec)[0]
    prefix = prepare_sequence(n_frames=a.frames)
    pts = rd_curve(a.codec, prefix, a.qs, a.extra, tag=name)
    out = os.path.join(RESULTADOS, f"{name}_mobile{a.frames}.csv")
    save_csv(pts, out)
    print(f"Guardado {out}")

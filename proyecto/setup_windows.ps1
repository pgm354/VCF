# Prepara el entorno de trabajo del proyecto IPP en un equipo Windows.
# Uso (desde la carpeta del repositorio VCF, ya clonado y en la rama ipp):
#   powershell -ExecutionPolicy Bypass -File proyecto\setup_windows.ps1
# Es seguro ejecutarlo varias veces: lo que ya esta hecho se salta.

$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$envDir = Join-Path (Split-Path $repo -Parent) "envs\VCF"
$py = Join-Path $envDir "Scripts\python.exe"

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

Step "Repositorio: $repo"
Step "Entorno virtual: $envDir"

# 1. Python
$ver = & python -c "import sys; print('%d.%d' % sys.version_info[:2])"
if ([version]$ver -lt [version]"3.10") { throw "Hace falta Python 3.10 o superior (encontrado $ver)" }
Write-Host "Python del sistema: $ver"

# 2. Entorno virtual (fuera del repositorio)
if (-not (Test-Path $py)) {
    Step "Creando el entorno virtual"
    & python -m venv $envDir
} else { Write-Host "El entorno virtual ya existe" }

# 3. Paquetes
Step "Instalando requirements.txt"
& $py -m pip install --upgrade pip -q
& $py -m pip install -r (Join-Path $repo "requirements.txt")
Step "Fijando av 17.0.0 (la 18 la bloquea Smart App Control) e instalando JupyterLab y RISE"
& $py -m pip install "av==17.0.0" jupyterlab ipykernel jupyterlab_rise -q

# 4. Kernel de Jupyter "Python (VCF)" dentro del entorno
Step "Registrando el kernel Python (VCF)"
& $py -m ipykernel install --sys-prefix --name vcf --display-name "Python (VCF)"

# 5. Herramientas del sistema (ffmpeg, optipng)
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$env:Path = "$userPath;$env:Path"
foreach ($tool in @(@{cmd="ffmpeg"; id="Gyan.FFmpeg"}, @{cmd="optipng"; id="OptiPNG.OptiPNG"})) {
    if (Get-Command $tool.cmd -ErrorAction SilentlyContinue) { Write-Host "$($tool.cmd) ya instalado" }
    elseif (Get-Command winget -ErrorAction SilentlyContinue) {
        Step "Instalando $($tool.cmd) con winget"
        winget install --id $tool.id -e --accept-source-agreements --accept-package-agreements --disable-interactivity
    } else { Write-Warning "No hay winget: instala $($tool.cmd) a mano" }
}

# 6. VS Code: usar el Python del entorno (ruta relativa, no se sube a git)
Step "Configurando VS Code"
$vs = Join-Path $repo ".vscode"
New-Item -ItemType Directory -Force $vs | Out-Null
@'
{
    "python.defaultInterpreterPath": "${workspaceFolder}\\..\\envs\\VCF\\Scripts\\python.exe",
    "python.terminal.activateEnvironment": true
}
'@ | Set-Content -Encoding ascii (Join-Path $vs "settings.json")
$exclude = Join-Path $repo ".git\info\exclude"
if (-not (Select-String -Path $exclude -Pattern "^\.vscode/$" -Quiet)) { Add-Content -Encoding ascii $exclude ".vscode/" }

# 7. Remoto del profesor (solo lectura)
Push-Location $repo
$ErrorActionPreference = "Continue"
if (-not (git remote | Select-String -Pattern "^upstream$" -Quiet)) {
    Step "Anadiendo el remoto upstream (repositorio de la asignatura, solo lectura)"
    git remote add upstream https://github.com/Sistemas-Multimedia/VCF.git
    git remote set-url --push upstream DISABLED
}
Pop-Location
$ErrorActionPreference = "Stop"

# 8. Comprobacion
Step "Comprobando el entorno"
& $py -c "import numpy, scipy, cv2, skimage, pywt, av, jupyterlab; print('Librerias OK, av', av.__version__)"
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) { Write-Host "ffmpeg OK" } else { Write-Warning "ffmpeg no encontrado (abre una terminal nueva)" }

Write-Host "`nListo. Para abrir Jupyter:" -ForegroundColor Green
Write-Host "  cd `"$repo\notebooks`""
Write-Host "  & `"$py`" -m jupyterlab"

param(
    [switch]$DryRun,
    [switch]$ForceAllDaws,
    [string]$CreatorWorkspace = ""
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== ai-creator-kit Installer (Windows) ===" -ForegroundColor Cyan

function Ensure-WingetPkg {
    param([string]$Bin, [string]$WingetId)
    if (-not (Get-Command $Bin -ErrorAction SilentlyContinue)) {
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            Write-Host "[+] Instalando $WingetId via winget..."
            winget install --id $WingetId -e --accept-source-agreements --accept-package-agreements
        } else {
            Write-Warning "Falta '$Bin' y winget no está disponible. Instálalo manualmente ($WingetId)."
        }
    } else {
        Write-Host "[OK] $Bin encontrado."
    }
}

Ensure-WingetPkg -Bin "uv" -WingetId "astral-sh.uv"
Ensure-WingetPkg -Bin "ffmpeg" -WingetId "Gyan.FFmpeg"
Ensure-WingetPkg -Bin "node" -WingetId "OpenJS.NodeJS.LTS"
Ensure-WingetPkg -Bin "python" -WingetId "Python.Python.3.12"

$pyCmd = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } else { "py" }

Write-Host "[+] Instalando kits externos (ytb-edit-kit, HyperFrames, faster-whisper, yt-dlp)..."
& $pyCmd "$RootDir\scripts\install_external_kits.py"

$syncArgs = @()
if ($DryRun) { $syncArgs += "--dry-run" }
if ($ForceAllDaws) { $syncArgs += "--force-all-daws" }

Write-Host "[+] Sincronizando MCPs y Skills..."
& $pyCmd "$RootDir\scripts\sync_configs.py" @syncArgs

if ($CreatorWorkspace -ne "") {
    Write-Host "[+] Inicializando estudio creativo en: $CreatorWorkspace"
    & $pyCmd "$RootDir\scripts\init_creator_workspace.py" "$CreatorWorkspace"
}

Write-Host "=== Instalación completada ===" -ForegroundColor Green
Write-Host "Tip: Para inicializar tu carpeta 'antigravity edits', ejecuta:"
Write-Host "  $pyCmd `"$RootDir\scripts\init_creator_workspace.py`" `"$env:USERPROFILE\antigravity edits`""

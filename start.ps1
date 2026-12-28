param([switch]$NoShortcut, [switch]$NoBrowser)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$venv = Join-Path $env:USERPROFILE ".venvs\spacerag"
$python = Join-Path $venv "Scripts\python.exe"
$url = "http://localhost:8501"

function Test-Url($address) {
    try { Invoke-WebRequest -UseBasicParsing -Uri $address -TimeoutSec 3 | Out-Null; return $true } catch { return $false }
}

function Assert-Success($step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed. Check your internet connection and run again." }
}

try {
    if (-not $NoShortcut) {
        $desktop = [Environment]::GetFolderPath("Desktop")
        $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desktop "SpaceRAG.lnk"))
        $shortcut.TargetPath = Join-Path $PSScriptRoot "SpaceRAG.bat"
        $shortcut.WorkingDirectory = $PSScriptRoot
        $shortcut.IconLocation = Join-Path $PSScriptRoot "assets\spacerag.ico"
        $shortcut.Save()
    }

    $ollama = Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"
    if (-not (Test-Path $ollama)) {
        $found = Get-Command ollama -ErrorAction SilentlyContinue
        if (-not $found) { throw "Ollama is not installed. Get it from https://ollama.com/download" }
        $ollama = $found.Source
    }
    if (-not (Test-Url "http://127.0.0.1:11434/api/tags")) {
        Write-Host "Starting Ollama..."
        Start-Process -FilePath $ollama -ArgumentList "serve" -WindowStyle Hidden
        $tries = 0
        while (-not (Test-Url "http://127.0.0.1:11434/api/tags")) {
            Start-Sleep -Seconds 1
            if (++$tries -gt 30) { throw "Ollama did not start." }
        }
    }
    $models = (Invoke-RestMethod "http://127.0.0.1:11434/api/tags").models.name
    if ($models -notcontains "qwen2.5:1.5b") {
        Write-Host "Downloading the answer model (about 1 GB)..."
        & $ollama pull qwen2.5:1.5b
        Assert-Success "Model download"
    }

    if (-not (Test-Path $python)) {
        Write-Host "First run: setting up Python packages..."
        python -m venv $venv
        Assert-Success "Environment setup"
        & $python -m pip install -r requirements.txt
        Assert-Success "Package install"
    }
    if (-not (Test-Path "data\index\index.npz")) {
        Write-Host "First run: downloading documents and building the index..."
        & $python scripts\download_documents.py
        Assert-Success "Document download"
        & $python scripts\build_index.py
        Assert-Success "Index build"
    }

    if (Test-Url "$url/_stcore/health") {
        if (-not $NoBrowser) { Start-Process $url }
        return
    }
    Write-Host "SpaceRAG is starting. Keep this window open. Close it to stop the app."
    $headless = if ($NoBrowser) { "true" } else { "false" }
    & $python -m streamlit run app.py --server.port 8501 --server.headless $headless
}
catch {
    Write-Host ""
    Write-Host "Could not start SpaceRAG: $($_.Exception.Message)" -ForegroundColor Red
    Read-Host "Press Enter to close"
    exit 1
}

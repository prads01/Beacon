Param(
    [string]$Path = "C:\Beacon\backend",
    [switch]$Kill = $true,
    [int]$Port = 8000
)

Write-Host "=== Beacon Backend Starter ===" -ForegroundColor Cyan
Write-Host "Target path: $Path" -ForegroundColor DarkCyan

if ($Kill) {
    Write-Host "Killing existing Python backend processes..." -ForegroundColor Yellow
    $names = @('python.exe','uvicorn.exe','gunicorn.exe')
    foreach ($n in $names) {
        try { & taskkill /F /IM $n /T | Out-Null } catch { }
    }
}

if (!(Test-Path -Path $Path)) {
    Write-Error "Backend path not found: $Path"
    exit 1
}

Push-Location $Path
try {
    Write-Host "Working directory: $(Get-Location)" -ForegroundColor DarkCyan

    # Prefer a direct main.py if present
    if (Test-Path -Path "main.py") {
        Write-Host "Starting: python main.py" -ForegroundColor Green
        python main.py
        return
    }

    # Common FastAPI layout: app/main.py with uvicorn
    if (Test-Path -Path "app/main.py") {
        Write-Host "Starting: uvicorn app.main:app --port $Port --reload" -ForegroundColor Green
        python -m uvicorn app.main:app --port $Port --reload
        return
    }

    # Fallback: search for a main.py and run it
    $mainFile = Get-ChildItem -Recurse -Filter main.py -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($mainFile) {
        Write-Host "Starting: python $($mainFile.FullName)" -ForegroundColor Green
        python $mainFile.FullName
        return
    }

    Write-Error "Could not find an entrypoint (main.py). Please start your backend manually."
    exit 2
}
finally {
    Pop-Location | Out-Null
}


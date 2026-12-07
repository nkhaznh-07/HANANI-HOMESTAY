param([switch]$DemoData)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
Set-Location $PSScriptRoot
if (-not (Test-Path '.venv\Scripts\python.exe')) { if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv } else { python -m venv .venv }; if ($LASTEXITCODE -ne 0) { throw 'Cannot create Python venv' } }
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
if (-not (Test-Path 'data\hanani.db')) { & $python scripts/init_db.py --seed --demo; if ($LASTEXITCODE -ne 0) { throw 'Seed failed' } } elseif ($DemoData) { & $python scripts/seed_demo_customers.py; if ($LASTEXITCODE -ne 0) { throw 'Demo data creation failed' } }
if (Test-Path 'data\demo-accounts.csv') { Write-Host 'Demo account passwords: data\demo-accounts.csv' -ForegroundColor Yellow }
Write-Host 'Website: http://127.0.0.1:8000 | Swagger: http://127.0.0.1:8000/docs'
& $python -m uvicorn app.asgi:app --host 127.0.0.1 --port 8000

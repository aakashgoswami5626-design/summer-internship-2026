$ErrorActionPreference = "Stop"

if (-not (Test-Path .\.venv)) {
    .\setup.ps1
}
& .\.venv\Scripts\Activate.ps1
python app.py

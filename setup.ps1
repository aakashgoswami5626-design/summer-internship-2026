$ErrorActionPreference = "Stop"

Write-Host "Setting up SkillMatch AI..."
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt

Write-Host "Setup complete! Run: .\run.ps1"

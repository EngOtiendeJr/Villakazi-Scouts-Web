$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python)) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCommand) {
        throw 'Python was not found. Create the project environment and install requirements.txt first.'
    }
    $python = $pythonCommand.Source
}

Push-Location $projectRoot
try {
    Write-Host 'Checking required Python packages...'
    & $python -c "import django, PIL, dotenv; print(f'Django {django.get_version()} and Pillow {PIL.__version__} are available')"
    if ($LASTEXITCODE -ne 0) {
        throw 'A required package is missing or cannot be loaded. Run: .\.venv\Scripts\python.exe -m pip install -r requirements.txt'
    }

    Write-Host 'Running Django system checks...'
    & $python manage.py check
    if ($LASTEXITCODE -ne 0) { throw 'Django system checks failed.' }

    Write-Host 'Checking that model changes have migrations...'
    & $python manage.py makemigrations --check --dry-run
    if ($LASTEXITCODE -ne 0) { throw 'Migration consistency check failed.' }

    Write-Host 'Preflight passed. You can start the site with: .\.venv\Scripts\python.exe manage.py runserver'
}
finally {
    Pop-Location
}

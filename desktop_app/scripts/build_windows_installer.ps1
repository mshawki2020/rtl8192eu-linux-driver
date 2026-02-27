$ErrorActionPreference = "Stop"

$RepoRoot = Resolve-Path "$PSScriptRoot\..\.."
$AppRoot = Join-Path $RepoRoot "desktop_app"
$DistRoot = Join-Path $RepoRoot "dist"
$ExeName = "BarcodeReconciler"

Write-Host "[1/5] Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r (Join-Path $AppRoot "requirements-build.txt")

Write-Host "[2/5] Running tests..."
$env:PYTHONPATH = $AppRoot
python -m pytest -q (Join-Path $AppRoot "tests")

Write-Host "[3/5] Building executable with PyInstaller..."
pyinstaller --noconfirm --clean --onefile --windowed `
  --name $ExeName `
  --distpath $DistRoot `
  --workpath (Join-Path $RepoRoot "build\pyinstaller") `
  (Join-Path $AppRoot "app.py")

Write-Host "[4/5] Preparing portable package..."
$PackageRoot = Join-Path $RepoRoot "build\package"
if (Test-Path $PackageRoot) { Remove-Item $PackageRoot -Recurse -Force }
New-Item -ItemType Directory -Path $PackageRoot | Out-Null
Copy-Item (Join-Path $DistRoot "$ExeName.exe") -Destination $PackageRoot
Copy-Item (Join-Path $AppRoot "README.md") -Destination $PackageRoot

$PortableZip = Join-Path $DistRoot "${ExeName}-portable.zip"
if (Test-Path $PortableZip) { Remove-Item $PortableZip -Force }
Compress-Archive -Path (Join-Path $PackageRoot "*") -DestinationPath $PortableZip -Force

Write-Host "[5/5] Build complete"
Write-Host "EXE: $DistRoot\$ExeName.exe"
Write-Host "ZIP: $PortableZip"
Write-Host "If Inno Setup is installed, compile desktop_app\\installer\\BarcodeReconciler.iss to create setup installer (.exe)."

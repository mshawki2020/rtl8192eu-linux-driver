# Barcode Reconciliation Desktop App

A Windows-friendly desktop application to compare two Excel exports:

1. **Reference file** from the Italian warehouse system.
2. **SAP export file**.

The app automatically detects likely barcode columns, compares barcodes, and exports two result sheets:

- `existing_barcodes`: rows from SAP that are present in reference.
- `missing_barcodes`: rows from SAP that are not present in reference.

It also stores lightweight learning preferences (column selections) in the user profile so detection improves over time.

## Features

- Two upload buttons (Reference + SAP).
- Automatic barcode-column detection with confidence score.
- Manual override dropdown for each file if needed.
- One-click comparison and export to Excel.
- Learning profile persisted in user home:
  - Windows: `%USERPROFILE%\\.barcode_compare_ai\\profile.json`
  - Linux/macOS: `~/.barcode_compare_ai/profile.json`

## Local run

```bash
pip install -r desktop_app/requirements.txt
python desktop_app/app.py
```


## Can I download the installer directly from this chat?

Not directly. The installable file is produced as a **build artifact**.
Use one of these methods:

1. **GitHub Actions artifact (recommended)**
   - Open your repository on GitHub.
   - Go to **Actions**.
   - Run workflow: **Build BarcodeReconciler Windows artifact**.
   - When it finishes, open the run and download artifact **BarcodeReconciler-windows**.
   - Inside artifact you will find:
     - `BarcodeReconciler.exe`
     - `BarcodeReconciler-portable.zip`
     - `BarcodeReconciler.iss` (installer script for Inno Setup)

2. **Build locally on Windows**
   - Run: `powershell -ExecutionPolicy Bypass -File desktop_app/scripts/build_windows_installer.ps1`
   - Output files will be created in `dist/`.

## Export downloadable Windows install files

### Option A (local on Windows): one command flow

Open **PowerShell** in repository root and run:

```powershell
powershell -ExecutionPolicy Bypass -File desktop_app/scripts/build_windows_installer.ps1
```

This generates:

- `dist/BarcodeReconciler.exe` (standalone executable)
- `dist/BarcodeReconciler-portable.zip` (download/share ready)

If you have **Inno Setup** installed, compile `desktop_app/installer/BarcodeReconciler.iss` to produce:

- `dist/BarcodeReconciler-Setup.exe` (installer)

### Option B (GitHub Actions): downloadable artifact from CI

Run workflow **"Build BarcodeReconciler Windows artifact"** from Actions tab.
Then download the artifact `BarcodeReconciler-windows`.

## Build Windows EXE manually

```bash
pip install -r desktop_app/requirements-build.txt
pyinstaller --noconfirm --onefile --windowed --name BarcodeReconciler desktop_app/app.py
```

The executable will be generated under `dist/BarcodeReconciler.exe`.

## Notes

- Barcode values are normalized before comparison (trim spaces, remove separators like `-`, and preserve digits/letters).
- If your files have unusual headers, select columns manually once; the app remembers your choice.

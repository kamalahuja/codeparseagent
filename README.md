# coderag

Minimal example Python project scaffold. Includes a small package `coderag` with a CLI and tests.

How to run:

1. Create a virtual environment and install editable package:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -e .
```

2. Run the package:

```powershell
python -m coderag
# or use the script:
coderag
```

3. Run tests:

```powershell
pip install pytest; pytest -q
```

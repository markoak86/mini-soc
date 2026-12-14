## Entorno de desarrollo

Requisitos: Python 3.10 o superior y Git.

Desde PowerShell en Windows:

```powershell
git clone https://github.com/markoak86/mini-soc.git
cd mini-soc
py -m venv .venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
```

Para ejecutar los tests:

```powershell
pytest
```

Notas:
- Si PowerShell bloquea la activación del entorno, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.
- Conviene clonar el repo fuera de OneDrive, porque el entorno virtual genera miles de archivos pequeños.
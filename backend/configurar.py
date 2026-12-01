"""Genera una configuración local solo en la primera ejecución."""
from pathlib import Path
from secrets import token_urlsafe

base = Path(__file__).resolve().parent
try:
    with (base / ".env").open("x", encoding="utf-8") as archivo:
        plantilla = (base / ".env.example").read_text(encoding="utf-8")
        archivo.write(plantilla.replace("SECRET_KEY=\n", f"SECRET_KEY={token_urlsafe(48)}\n"))
    print("Configuración local creada.")
except FileExistsError:
    print("Se conserva la configuración existente.")


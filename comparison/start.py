"""Depuis la racine du dépôt, exécuter py -m comparison.start."""
import subprocess
import sys
import webbrowser
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    env = root / ".venv-comparaison"
    python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not python.is_file():
        subprocess.run([sys.executable, "-m", "venv", env], check=True)
    subprocess.run([python, "-m", "pip", "install", "--disable-pip-version-check",
                    "-r", "comparison/requirements.txt"], cwd=root, check=True)
    subprocess.run([python, "-m", "comparison.demo"], cwd=root, check=True)
    webbrowser.open((root / "results/comparaison/dashboard.html").as_uri())


if __name__ == "__main__":
    main()

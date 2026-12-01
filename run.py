"""Prepare the virtual environment and run Flask for the current project."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import venv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parent
    project = Path.cwd().resolve()
    requirements = project / "requirements.txt"
    if project.parent != repo or not requirements.is_file() or not (project / "app.py").is_file():
        parser.error("Open one of the project folders before running this command.")
    if sys.version_info < (3, 11):
        parser.error("Python 3.11 or newer is required.")

    environment = project / ".venv"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    stamp = environment / ".requirements.sha256"
    required_hash = hashlib.sha256(requirements.read_bytes()).hexdigest()

    try:
        if not python.is_file():
            venv.EnvBuilder(with_pip=True).create(environment)
            stamp.unlink(missing_ok=True)
        if not stamp.is_file() or stamp.read_text(encoding="ascii") != required_hash:
            subprocess.run([python, "-m", "pip", "install", "-r", requirements], check=True)
            stamp.write_text(required_hash, encoding="ascii")
        return subprocess.call([python, "-m", "flask", "--app", "app", "run", "--port", str(args.port)])
    except subprocess.CalledProcessError as error:
        return error.returncode
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

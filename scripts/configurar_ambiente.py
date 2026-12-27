#!/usr/bin/env python3
"""Cria uma configuração local de demonstração para scripts/executar.py."""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def executable(value):
    found = shutil.which(value)
    if not found:
        raise argparse.ArgumentTypeError("Executável não encontrado ou sem permissão de execução.")
    # Preserve o caminho do interpretador de um ambiente virtual (não resolva o link).
    return os.path.abspath(found)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", default=sys.executable, type=executable)
    parser.add_argument("--esbmc", type=executable)
    parser.add_argument("--output", type=Path, default=ROOT / "config" / "ambientes.json")
    args = parser.parse_args()
    specs = {name: {"habilitado": False, "comando": [], "ambiente": {}}
             for name in ("python", "esbmc", "crosshair", "mopsa", "nagini")}
    specs["python"] = {"habilitado": True, "comando": [args.python, "{arquivo}"], "ambiente": {}}
    if args.esbmc:
        specs["esbmc"] = {
            "habilitado": True,
            "comando": [args.esbmc, "{arquivo}", "--python", args.python,
                        "--z3", "--floatbv", "--unwind", "20", "--color", "never"],
            "ambiente": {},
        }
    # Modo exclusivo: nunca substitui configuração já existente.
    try:
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(specs, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except FileExistsError:
        parser.error("A configuração já existe; escolha outro arquivo com --output.")
    print("Configuração local criada. O perfil é demonstrativo.")


if __name__ == "__main__":
    main()

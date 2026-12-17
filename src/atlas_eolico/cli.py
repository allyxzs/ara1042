"""Command line interface for ARA 1042 — Wind Energy Atlas."""

import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 1042 Wind Energy Atlas — wind regions, farms and capacity, locally.

Usage: ara1042 <command> [options]

Commands:
  demo [--lang en|pt|es]        deterministic offline demonstration
  mapear [QUERY.json]           map regions from a JSON query file
         [--busca TEXT] [--vento-min MS] [--ordenar vento|capacidade|parques|nome]
         [--lang en|pt|es]
  grafico [FILE]                write the SVG chart (default assets/grafico.svg)
  serve [--porta N]             web UI at 127.0.0.1:10420 (EN/PT/ES)
  --version / --help

Query JSON example (exemplo/consulta.json):
  {"busca": "", "vento_min": 8.0, "ordenar": "vento"}

All data is fictional demonstration data — not an official wind atlas.
Nothing leaves this machine.
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara1042 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara1042 {comando}")
    try:
        if comando == "demo":
            p.add_argument("--lang", default="en", choices=["en", "pt", "es"])
            a = p.parse_args(resto)
            print(json.dumps(core.demo(lang=a.lang),
                             ensure_ascii=False, indent=2))
        elif comando == "mapear":
            p.add_argument("arquivo", nargs="?")
            p.add_argument("--busca")
            p.add_argument("--vento-min", type=float)
            p.add_argument("--ordenar")
            p.add_argument("--lang", default="en", choices=["en", "pt", "es"])
            a = p.parse_args(resto)
            consulta = {}
            if a.arquivo:
                consulta = json.loads(
                    Path(a.arquivo).read_text(encoding="utf-8"))
            if a.busca is not None:
                consulta["busca"] = a.busca
            if a.vento_min is not None:
                consulta["vento_min"] = a.vento_min
            if a.ordenar is not None:
                consulta["ordenar"] = a.ordenar
            print(json.dumps(core.mapear(consulta, lang=a.lang),
                             ensure_ascii=False, indent=2))
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8",
                               newline="")
            print(f"Chart written to {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=10420)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"Unknown command: {comando}\n", file=sys.stderr)
            print(AJUDA, file=sys.stderr)
            return 2
    except (core.ErroAtlas, ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0

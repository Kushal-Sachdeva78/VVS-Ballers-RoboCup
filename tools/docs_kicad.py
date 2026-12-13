#!/usr/bin/env python3
"""Make the schematic PDFs and interactive BOMs that the documentation site publishes.

For each of the five boards it writes, under --out (default kicad-docs/):

  schematics/<Board>.pdf   the schematic, every sheet, in colour (kicad-cli)
  ibom/<Board>.html        the board's Interactive HTML BOM (InteractiveHtmlBom)

tools/docs_hooks.py publishes them with the site at the same paths, for
<Board> in Main_PCB_2.0, IR_PCB, Line_PCB, Power_PCB and Ultrasonic_PCB.

The documentation workflow (.github/workflows/docs.yml) runs this script in the
kicad/kicad:10.0.4-full container. On a laptop with KiCad 10, install
InteractiveHtmlBom into a folder of your choice, then point the script at it and
at KiCad (the paths shown are KiCad's defaults on Windows):

    python -m pip install --no-deps --target <folder> InteractiveHtmlBom==2.12.0
    python tools/docs_kicad.py --ibom-path <folder> --kicad-cli "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe" --kicad-python "C:/Program Files/KiCad/10.0/bin/python.exe"

The KICAD_CLI and KICAD_PYTHON environment variables can stand in for the last
two options. InteractiveHtmlBom reads the board through KiCad's pcbnew Python
module, so it runs under the Python that comes with KiCad (--kicad-python).
--no-deps skips the wxPython it lists as a requirement: it needs it only for its
settings dialog.

The KiCad files are only read, never saved. The script exits 1 if any file
could not be made.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PCB = REPO / "RoboCup Internationals 2025-26" / "PCB"

# (name the site uses, folder, KiCad file base name); the same boards as tools/kicad_checks.py
BOARDS = [
    ("Main_PCB_2.0", "Main", "Main_PCB_2.0"),
    ("IR_PCB", "IR", "IR_PCB"),
    ("Line_PCB", "Line", "Line_PCB"),
    ("Power_PCB", "Power", "Power_PCB"),
    ("Ultrasonic_PCB", "Ultrasonic", "Ultrasonic_PCB"),
]

# InteractiveHtmlBom settings. Tracks and nets make the board view show the
# copper and let a net be highlighted; everything else is InteractiveHtmlBom's default.
IBOM_MODULE = "InteractiveHtmlBom.generate_interactive_bom"
IBOM_OPTIONS = ["--no-browser", "--include-tracks", "--include-nets"]


def run(cmd, env=None):
    cmd = [str(c) for c in cmd]
    print("$ " + " ".join(f'"{c}"' if " " in c else c for c in cmd), flush=True)
    proc = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace")
    if proc.stdout.strip():
        print(proc.stdout.rstrip())
    return proc.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kicad-cli", default=os.environ.get("KICAD_CLI", "kicad-cli"))
    ap.add_argument("--kicad-python", default=os.environ.get("KICAD_PYTHON", sys.executable),
                    help="a Python that can import pcbnew (default: this one)")
    ap.add_argument("--ibom-path", help="folder InteractiveHtmlBom is installed in, "
                                        "if it is not on that Python's path")
    ap.add_argument("--out", default="kicad-docs", help="output folder (default: kicad-docs)")
    ap.add_argument("--only", help="only boards whose name contains this text, e.g. Power")
    args = ap.parse_args()

    out = Path(args.out).resolve()
    (out / "schematics").mkdir(parents=True, exist_ok=True)
    (out / "ibom").mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    # No settings dialog and no KiCad plugin registration: InteractiveHtmlBom as a command.
    env["INTERACTIVE_HTML_BOM_NO_DISPLAY"] = "1"
    env["INTERACTIVE_HTML_BOM_CLI_MODE"] = "1"
    if args.ibom_path:
        # KiCad's own Python on Windows does not read PYTHONPATH, so the folder is
        # put on sys.path by a one-line start-up instead.
        ibom = [args.kicad_python, "-c",
                "import runpy, sys; sys.path.insert(0, sys.argv.pop(1)); "
                f"runpy.run_module('{IBOM_MODULE}', run_name='__main__', alter_sys=True)",
                Path(args.ibom_path).resolve()]
    else:
        ibom = [args.kicad_python, "-m", IBOM_MODULE]

    failed = []
    for name, folder, base in BOARDS:
        if args.only and args.only not in name:
            continue
        sch = PCB / folder / f"{base}.kicad_sch"
        pcb = PCB / folder / f"{base}.kicad_pcb"

        pdf = out / "schematics" / f"{name}.pdf"
        pdf.unlink(missing_ok=True)
        rc = run([args.kicad_cli, "sch", "export", "pdf", "-o", pdf, sch])
        if rc != 0 or not pdf.is_file():
            failed.append(f"{name}: schematic PDF (exit {rc})")

        html = out / "ibom" / f"{name}.html"
        html.unlink(missing_ok=True)
        rc = run([*ibom, pcb, *IBOM_OPTIONS, "--dest-dir", out / "ibom", "--name-format", name], env=env)
        if rc != 0 or not html.is_file():
            failed.append(f"{name}: interactive BOM (exit {rc})")

    made = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    print(f"\n{len(made)} files in {out}:\n" + "\n".join(f"  {m}" for m in made))
    if failed:
        print("\nFailed:\n" + "\n".join(f"  {f}" for f in failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

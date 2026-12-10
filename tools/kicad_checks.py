#!/usr/bin/env python3
"""Run KiCad ERC and DRC on the five boards and export their outputs.

This is the board check that runs in GitHub Actions (.github/workflows/boards.yml),
and the same command works on a laptop with KiCad installed:

    python tools/kicad_checks.py                  # ERC + DRC only
    python tools/kicad_checks.py --export         # also schematic PDF, BOM, Gerbers,
                                                  # drill files and 3D renders
    python tools/kicad_checks.py --only Power     # one board
    python tools/kicad_checks.py --kicad-cli "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"

ERC and DRC report every severity, and DRC also compares the board with its
schematic (--schematic-parity). Errors and warnings are counted with the
severities set in each board's .kicad_pro. Violations excluded in a .kicad_pro
(each exclusion carries a comment saying why) are counted on their own, not as
errors or warnings, as KiCad's DRC dialog does. The script prints one table of
counts per board and exits 1 if any board has an ERC or DRC error, or if an
export fails.

Outputs go to --out (default kicad-out/), one folder per board:
  erc.json/.rpt, drc.json/.rpt        the full reports
  <board>-schematic.pdf               the schematic, all sheets
  <board>-bom.csv                     components grouped by value and footprint
  <board>-gerbers.zip                 Gerbers (the board's own plot settings) + drill files
  <board>-top/bottom/iso.png          3D renders
plus summary.md and kicad-cli.log. The KiCad files are only read, never saved.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PCB = REPO / "RoboCup Internationals 2025-26" / "PCB"

# (name used in reports, folder, KiCad file base name)
BOARDS = [
    ("Main_PCB_2.0", "Main", "Main_PCB_2.0"),
    ("IR_PCB", "IR", "IR_PCB"),
    ("Line_PCB", "Line", "Line_PCB"),
    ("Power_PCB", "Power", "Power_PCB"),
    ("Ultrasonic_PCB", "Ultrasonic", "Ultrasonic_PCB"),
]


def run(cmd, log):
    cmd = [str(c) for c in cmd]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace")
    log.write("$ " + " ".join(f'"{c}"' if " " in c else c for c in cmd) + "\n")
    log.write(proc.stdout + f"[exit {proc.returncode}]\n\n")
    log.flush()
    return proc.returncode, proc.stdout


def severity(v: dict) -> str:
    # an excluded violation is reported with its severity plus "excluded": true
    return "excluded" if v.get("excluded") else v.get("severity", "?")


def count_erc(report: Path):
    data = json.loads(report.read_text(encoding="utf-8"))
    sev, kinds = Counter(), Counter()
    for sheet in data.get("sheets", []):
        for v in sheet.get("violations", []):
            sev[severity(v)] += 1
            kinds[(severity(v), v.get("type", "?"))] += 1
    return sev, kinds


def count_drc(report: Path):
    data = json.loads(report.read_text(encoding="utf-8"))
    sev, kinds, parts = Counter(), Counter(), {}
    for key in ("violations", "unconnected_items", "schematic_parity"):
        items = data.get(key, [])
        parts[key] = sum(1 for v in items if not v.get("excluded"))
        for v in items:
            sev[severity(v)] += 1
            kinds[(severity(v), v.get("type", "?"))] += 1
    return sev, kinds, parts


def kinds_text(kinds: Counter, severity: str) -> str:
    items = sorted(((t, n) for (s, t), n in kinds.items() if s == severity), key=lambda x: -x[1])
    return ", ".join(f"{t} {n}" for t, n in items) or "-"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kicad-cli", default=os.environ.get("KICAD_CLI", "kicad-cli"))
    ap.add_argument("--out", default="kicad-out", help="output folder (default: kicad-out)")
    ap.add_argument("--export", action="store_true",
                    help="also export schematic PDF, BOM, Gerbers + drill (zipped) and 3D renders")
    ap.add_argument("--no-render", action="store_true", help="with --export, skip the 3D renders")
    ap.add_argument("--only", help="only check boards whose name contains this text, e.g. Power")
    args = ap.parse_args()

    kc = args.kicad_cli
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    log = open(out / "kicad-cli.log", "w", encoding="utf-8")

    rc, ver = run([kc, "version"], log)
    version = ver.strip() if rc == 0 else "unknown"

    rows, errors_found, problems, details = [], [], [], []
    for name, folder, base in BOARDS:
        if args.only and args.only not in name:
            continue
        sch = PCB / folder / f"{base}.kicad_sch"
        pcb = PCB / folder / f"{base}.kicad_pcb"
        bdir = out / name
        bdir.mkdir(parents=True, exist_ok=True)

        erc_json, drc_json = bdir / "erc.json", bdir / "drc.json"
        run([kc, "sch", "erc", "--format", "json", "--severity-all", "-o", erc_json, sch], log)
        run([kc, "sch", "erc", "--format", "report", "--severity-all", "-o", bdir / "erc.rpt", sch], log)
        run([kc, "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
             "-o", drc_json, pcb], log)
        run([kc, "pcb", "drc", "--format", "report", "--severity-all", "--schematic-parity",
             "-o", bdir / "drc.rpt", pcb], log)

        if not erc_json.exists() or not drc_json.exists():
            problems.append(f"{name}: kicad-cli did not write an ERC or DRC report (see kicad-cli.log)")
            rows.append((name, "-", "-", "-", "-", "-", "-", "-"))
            continue

        erc, erc_kinds = count_erc(erc_json)
        drc, drc_kinds, parts = count_drc(drc_json)
        if erc["error"]:
            errors_found.append(f"{name}: {erc['error']} ERC errors ({kinds_text(erc_kinds, 'error')})")
        if drc["error"]:
            errors_found.append(f"{name}: {drc['error']} DRC errors ({kinds_text(drc_kinds, 'error')})")
        rows.append((name, erc["error"], erc["warning"], drc["error"], drc["warning"],
                     parts["unconnected_items"], parts["schematic_parity"], drc["excluded"]))
        details.append(f"- **{name}**: ERC warnings: {kinds_text(erc_kinds, 'warning')}; "
                       f"DRC warnings: {kinds_text(drc_kinds, 'warning')}; "
                       f"DRC excluded: {kinds_text(drc_kinds, 'excluded')}")

        if args.export:
            gerbers = bdir / "gerbers"
            gerbers.mkdir(exist_ok=True)
            jobs = [
                [kc, "sch", "export", "pdf", "-o", bdir / f"{base}-schematic.pdf", sch],
                [kc, "sch", "export", "bom", "-o", bdir / f"{base}-bom.csv",
                 "--fields", "Reference,Value,Footprint,${QUANTITY},${DNP}",
                 "--labels", "Refs,Value,Footprint,Qty,DNP",
                 "--group-by", "Value,Footprint", sch],
                [kc, "pcb", "export", "gerbers", "--board-plot-params", "-o", gerbers, pcb],
                # route-mode slots, as in the drill files that went to the fab
                [kc, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
                 "--excellon-oval-format", "route",
                 "--generate-map", "--map-format", "pdf", "-o", gerbers, pcb],
            ]
            if not args.no_render:
                common = ["--quality", "high", "-w", "1920", "-h", "1080"]
                jobs += [
                    [kc, "pcb", "render", "--side", "top", *common, "-o", bdir / f"{base}-top.png", pcb],
                    [kc, "pcb", "render", "--side", "bottom", *common, "-o", bdir / f"{base}-bottom.png", pcb],
                    [kc, "pcb", "render", "--rotate", "-45,0,45", "--perspective", *common,
                     "-o", bdir / f"{base}-iso.png", pcb],
                ]
            for cmd in jobs:
                rc, _ = run(cmd, log)
                target = Path(cmd[cmd.index("-o") + 1])
                made = target.is_dir() and any(target.iterdir()) or target.is_file()
                if rc != 0 or not made:
                    problems.append(f"{name}: `{' '.join(str(c) for c in cmd[1:4])}` failed (exit {rc})")
            if any(gerbers.iterdir()):
                shutil.make_archive(str(bdir / f"{base}-gerbers"), "zip", gerbers)

    log.close()

    table = ["| Board | ERC errors | ERC warnings | DRC errors | DRC warnings | of which unconnected "
             "| of which schematic parity | DRC excluded |",
             "|---|---|---|---|---|---|---|---|"]
    table += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} |" for r in rows]
    summary = (f"### KiCad board checks ({version})\n\n" + "\n".join(table) + "\n\n"
               "Severities are the ones set in each board's .kicad_pro. "
               "Any ERC or DRC error fails the check. Excluded violations are the ones "
               "a board's .kicad_pro excludes, each with a comment saying why.\n\n"
               "Warnings and exclusions by type:\n\n" + "\n".join(details) + "\n")
    if errors_found:
        summary += "\n**Errors:**\n" + "".join(f"- {e}\n" for e in errors_found)
    if problems:
        summary += "\n**Problems:**\n" + "".join(f"- {p}\n" for p in problems)
    print(summary)
    (out / "summary.md").write_text(summary, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(summary)

    return 1 if (errors_found or problems) else 0


if __name__ == "__main__":
    sys.exit(main())

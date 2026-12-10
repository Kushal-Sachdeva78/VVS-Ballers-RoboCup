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
are counted on their own, not as errors or warnings, as KiCad's DRC dialog does.

KiCad ties an exclusion to a pad or footprint and the kind of check, not to the
difference it found, so on its own an exclusion would also hide any later
difference of the same kind on that pad or footprint. Each exclusion's comment
therefore starts with the violation as it was checked,
"Checked: <KiCad's description>. Why: <reason>", and an excluded violation whose
description is no longer the checked one counts as an error.

The script also lists the 3D models that KiCad cannot find on this checkout
(the file is missing, or the path uses a variable that is not defined), so the
gaps in the renders are visible. Missing models are reported, not errors.

The script prints one table of counts per board and exits 1 if any board has an
ERC or DRC error, if an excluded violation no longer matches its check, or if an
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
import re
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

NO_ITEM = "00000000-0000-0000-0000-000000000000"   # KiCad's "no second item" UUID
CHECKED = re.compile(r"Checked: (.*?)\. Why: ", re.S)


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


def check_exclusions(report: Path, project: Path):
    """Compare each excluded DRC violation with the check recorded in its exclusion.

    KiCad stores an exclusion as "type|x|y|item UUID|second item UUID" plus a
    comment. Returns (mismatches, stale): excluded violations whose description is
    not the one quoted in the comment, and exclusions that matched no violation.
    """
    data = json.loads(report.read_text(encoding="utf-8"))
    settings = json.loads(project.read_text(encoding="utf-8"))
    entries = {}
    for e in settings.get("board", {}).get("design_settings", {}).get("drc_exclusions", []):
        key, comment = (e[0], e[1] if len(e) > 1 else "") if isinstance(e, list) else (e, "")
        f = key.split("|")
        ident = (f[0], f[3] if len(f) > 3 else "", f[4] if len(f) > 4 else NO_ITEM)
        entries.setdefault(ident, []).append((key, comment))
    used, mismatches = set(), []
    for section in ("violations", "unconnected_items", "schematic_parity"):
        for v in data.get(section, []):
            if not v.get("excluded"):
                continue
            items = v.get("items", [])
            ident = (v.get("type", ""), items[0].get("uuid", "") if items else "",
                     items[1].get("uuid", NO_ITEM) if len(items) > 1 else NO_ITEM)
            found = entries.get(ident, [])
            used.update(key for key, _ in found)
            comment = v.get("comment")          # KiCad 10 copies the exclusion's comment here
            if comment is None:
                comment = found[0][1] if len(found) == 1 else ""
            desc = v.get("description", "")
            if not comment.startswith(f"Checked: {desc}. Why: "):
                m = CHECKED.match(comment)
                what = items[0].get("description", "?") if items else "?"
                checked = f'"{m.group(1)}"' if m else "nothing (no 'Checked:' text in its comment)"
                mismatches.append(f'{v.get("type")} on {what}: KiCad now says "{desc}", '
                                  f"but the exclusion was checked for {checked}")
    stale = [key for found in entries.values() for key, _ in found if key not in used]
    return mismatches, stale


def sexpr(text: str):
    """Parse KiCad s-expression text into nested lists of strings."""
    stack, cur = [], []
    for m in re.finditer(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+', text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, stack.pop()
            cur.append(done)
        elif t[0] == '"':
            cur.append(re.sub(r"\\(.)", r"\1", t[1:-1]))
        else:
            cur.append(t)
    return cur[0] if cur else []


def shown_models(pcb: Path):
    """(reference, model path) for every 3D model of every footprint that is not hidden."""
    out = []
    for fp in sexpr(pcb.read_text(encoding="utf-8")):
        if not (isinstance(fp, list) and fp and fp[0] == "footprint"):
            continue
        ref = "?"
        for node in fp:
            if isinstance(node, list) and len(node) > 2 and node[:2] in (["property", "Reference"],
                                                                          ["fp_text", "reference"]):
                ref = node[2]
        for node in fp:
            if not (isinstance(node, list) and len(node) > 1 and node[0] == "model"):
                continue
            hidden = "hide" in node[2:] or any(isinstance(n, list) and n[:2] == ["hide", "yes"]
                                               for n in node[2:])
            if not hidden:
                out.append((ref, node[1]))
    return out


def find_model_dir(kicad_cli: str):
    """KiCad's own 3D model library, the folder ${KICAD10_3DMODEL_DIR} points at."""
    if os.environ.get("KICAD10_3DMODEL_DIR") and Path(os.environ["KICAD10_3DMODEL_DIR"]).is_dir():
        return Path(os.environ["KICAD10_3DMODEL_DIR"])
    exe = Path(shutil.which(kicad_cli) or kicad_cli).resolve()
    for cand in (exe.parent.parent / "share" / "kicad" / "3dmodels",
                 Path("/usr/share/kicad/3dmodels"), Path("/usr/local/share/kicad/3dmodels")):
        if cand.is_dir():
            return cand
    return None


def resolve_model(path: str, board_dir: Path, model_dir):
    """The file KiCad would load for a footprint's model path, or None if there is none."""
    def expand(m):
        name = m.group(1)
        if name == "KIPRJMOD":
            return str(board_dir)
        if name in os.environ:
            return os.environ[name]
        # KiCad 10 also reads the older KICAD6..9_3DMODEL_DIR names as its own library
        if re.fullmatch(r"KICAD\d+_3DMODEL_DIR", name) and model_dir:
            return str(model_dir)
        raise KeyError(name)
    try:
        p = Path(re.sub(r"\$\{([^}]*)\}", expand, path))
    except KeyError:
        return None
    if not p.is_absolute():
        p = board_dir / p
    tries = [p]
    if p.suffix.lower() == ".wrl":          # a missing library .wrl falls back to its .step
        tries.append(p.with_suffix(".step"))
    return next((t for t in tries if t.is_file()), None)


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
    model_dir = find_model_dir(kc)

    rows, errors_found, problems, details = [], [], [], []
    missing_models, stale_notes = [], []
    for name, folder, base in BOARDS:
        if args.only and args.only not in name:
            continue
        sch = PCB / folder / f"{base}.kicad_sch"
        pcb = PCB / folder / f"{base}.kicad_pcb"
        pro = PCB / folder / f"{base}.kicad_pro"
        bdir = out / name
        bdir.mkdir(parents=True, exist_ok=True)

        missing = sorted((ref, path) for ref, path in shown_models(pcb)
                         if resolve_model(path, pcb.parent, model_dir) is None)
        if missing:
            missing_models.append(f"- **{name}** ({len(missing)}): " +
                                  "; ".join(f"{ref} `{path}`" for ref, path in missing))

        erc_json, drc_json = bdir / "erc.json", bdir / "drc.json"
        run([kc, "sch", "erc", "--format", "json", "--severity-all", "-o", erc_json, sch], log)
        run([kc, "sch", "erc", "--format", "report", "--severity-all", "-o", bdir / "erc.rpt", sch], log)
        run([kc, "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
             "-o", drc_json, pcb], log)
        run([kc, "pcb", "drc", "--format", "report", "--severity-all", "--schematic-parity",
             "-o", bdir / "drc.rpt", pcb], log)

        if not erc_json.exists() or not drc_json.exists():
            problems.append(f"{name}: kicad-cli did not write an ERC or DRC report (see kicad-cli.log)")
            rows.append((name, "-", "-", "-", "-", "-", "-", "-", len(missing)))
            continue

        erc, erc_kinds = count_erc(erc_json)
        drc, drc_kinds, parts = count_drc(drc_json)
        mismatches, stale = check_exclusions(drc_json, pro)
        if erc["error"]:
            errors_found.append(f"{name}: {erc['error']} ERC errors ({kinds_text(erc_kinds, 'error')})")
        if drc["error"]:
            errors_found.append(f"{name}: {drc['error']} DRC errors ({kinds_text(drc_kinds, 'error')})")
        errors_found += [f"{name}: excluded {m}" for m in mismatches]
        if stale:
            stale_notes.append(f"- **{name}**: {len(stale)} exclusions match no violation any more "
                               f"(the difference is gone; the exclusion can be removed): "
                               + "; ".join(f"`{s}`" for s in stale))
        rows.append((name, erc["error"], erc["warning"], drc["error"], drc["warning"],
                     parts["unconnected_items"], parts["schematic_parity"], drc["excluded"],
                     len(missing)))
        details.append(f"- **{name}**: ERC warnings: {kinds_text(erc_kinds, 'warning')}; "
                       f"DRC warnings: {kinds_text(drc_kinds, 'warning')}; "
                       f"DRC excluded: {kinds_text(drc_kinds, 'excluded')}"
                       f" ({drc['excluded'] - len(mismatches)} still match their check)")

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
             "| of which schematic parity | DRC excluded | 3D models not found |",
             "|---|---|---|---|---|---|---|---|---|"]
    table += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    summary = (f"### KiCad board checks ({version})\n\n" + "\n".join(table) + "\n\n"
               "Severities are the ones set in each board's .kicad_pro. "
               "Any ERC or DRC error fails the check. Excluded violations are the ones "
               "a board's .kicad_pro excludes; each exclusion's comment quotes the violation "
               "as it was checked and says why it is excluded, and an excluded violation that "
               "no longer matches that quote fails the check.\n\n"
               "Warnings and exclusions by type:\n\n" + "\n".join(details) + "\n")
    summary += ("\n3D models KiCad cannot find on this checkout, so these parts are missing "
                f"from the renders (KiCad's model library: `{model_dir or 'not found'}`):\n\n"
                + ("\n".join(missing_models) if missing_models else "- none") + "\n")
    if stale_notes:
        summary += "\nExclusions that no longer match anything:\n\n" + "\n".join(stale_notes) + "\n"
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

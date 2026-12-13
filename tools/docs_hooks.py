"""MkDocs hooks for the documentation site (see "hooks" in mkdocs.yml).

The pages in docs/ are text only. This file adds the files they show and checks
the links they make:

* Photos, diagrams and the BOM are published straight from the season folder,
  so docs/ holds no copies. A page links to media/<path>, and the file
  "RoboCup Internationals 2025-26/Docs/Images/<path>" (or, if there is none,
  "RoboCup Internationals 2025-26/Docs/<path>") is published at that address.
  The theme's logo and favicon can name media/<path> the same way. A link to a
  file that does not exist stops the build.
* The schematic PDFs and interactive BOMs that tools/docs_kicad.py makes are
  published from the folder in DOCS_KICAD_DIR (default kicad-docs/) as
  schematics/<Board>.pdf and ibom/<Board>.html. Make them first, or a strict
  build stops at the links to them:  python tools/docs_kicad.py
* <!-- bom-table --> in a page becomes the bill of materials, read from
  Docs/VVS_Ballers_BOM.csv, so the page always matches the CSV.
* Every link to a file or folder of this repository on GitHub
  (github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup/blob|tree/main/<path>),
  also inside a KiCanvas link, must name one that exists in the checkout, or
  the build reports it (and a strict build fails).

Build the site from the repository root:
    pip install -r tools/docs-requirements.txt
    python tools/docs_kicad.py      # schematic PDFs and interactive BOMs
    mkdocs build --strict           # or: mkdocs serve
"""
import csv
import os
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

from mkdocs.exceptions import PluginError
from mkdocs.plugins import get_plugin_logger
from mkdocs.structure.files import File

log = get_plugin_logger("repo-files")

REPO = Path(__file__).resolve().parent.parent
SEASON_DOCS = REPO / "RoboCup Internationals 2025-26" / "Docs"
BOARDS = ["Main_PCB_2.0", "IR_PCB", "Line_PCB", "Power_PCB", "Ultrasonic_PCB"]
GITHUB = "https://github.com/Kushal-Sachdeva78/VVS-Ballers-RoboCup"

# A relative link or image source that points into media/, from any page depth.
MEDIA_LINK = re.compile(r"""(?:\]\(|src=["'])(?:\.\./)*media/([^)\s"'#?]+)""")
REPO_LINK = re.compile(re.escape(GITHUB) + r"/(blob|tree)/main/([^\s)\]>\"'#?]+)")


def media_source(rel: str) -> Path:
    """The season-folder file published at media/<rel>."""
    candidates = [p for p in (SEASON_DOCS / "Images" / rel, SEASON_DOCS / rel) if p.is_file()]
    if len(candidates) != 1:
        found = "both " + " and ".join(str(c.relative_to(REPO)) for c in candidates) if candidates else "neither"
        raise PluginError(f"media/{rel} must match exactly one of Docs/Images/{rel} and "
                          f"Docs/{rel} in the season folder; found {found}")
    return candidates[0]


def on_files(files, config):
    wanted = set()
    for page in files.documentation_pages():
        text = Path(page.abs_src_path).read_text(encoding="utf-8")
        wanted.update(unquote(m) for m in MEDIA_LINK.findall(text))
    for key in ("logo", "favicon"):
        value = config.theme.get(key) or ""
        if value.startswith("media/"):
            wanted.add(value.removeprefix("media/"))
    for rel in sorted(wanted):
        files.append(File.generated(config, f"media/{rel}", abs_src_path=str(media_source(rel))))

    kicad = Path(os.environ.get("DOCS_KICAD_DIR", REPO / "kicad-docs"))
    found = 0
    for board in BOARDS:
        for sub, ext in (("schematics", "pdf"), ("ibom", "html")):
            src = kicad / sub / f"{board}.{ext}"
            if src.is_file():
                files.append(File.generated(config, f"{sub}/{board}.{ext}", abs_src_path=str(src)))
                found += 1
    if found < 2 * len(BOARDS):
        log.info("%d of %d schematic PDFs and interactive BOMs found in %s; "
                 "run  python tools/docs_kicad.py  to make them", found, 2 * len(BOARDS), kicad)
    return files


def bom_table() -> str:
    """The BOM CSV as a Markdown table, then its totals."""
    with open(SEASON_DOCS / "VVS_Ballers_BOM.csv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    def where(value: str) -> str:
        if not value.startswith("http"):
            return value
        url, _, note = value.partition(" ")
        host = urlparse(url).netloc.removeprefix("www.")
        return f"[{host}]({url}){' ' + note if note else ''}"

    out = ["| Part | Part number | Per robot | Unit cost (EUR) | Line total, 2 robots (EUR) "
           "| Price source | Where to buy |",
           "|---|---|--:|--:|--:|---|---|"]
    totals = {}
    for r in rows:
        if r["Part"].startswith("TOTAL"):
            totals[r["Part"]] = r["Line total (EUR)"]
            continue
        out.append(f"| {r['Part']} | {r['Part number']} | {r['Qty per robot']} | {r['Unit cost (EUR)']} "
                   f"| {r['Line total (EUR)']} | {r['Price source']} | {where(r['Where to buy'])} |")
    both, per_robot = totals.get("TOTAL (2 robots)"), totals.get("TOTAL per robot")
    if not both or not per_robot:
        raise PluginError("VVS_Ballers_BOM.csv has no 'TOTAL (2 robots)' or 'TOTAL per robot' row")
    out += ["", f"**Total: {both} EUR for both robots, {per_robot} EUR per robot.**"]
    return "\n".join(out)


def on_page_markdown(markdown, page, config, files):
    if "<!-- bom-table -->" in markdown:
        markdown = markdown.replace("<!-- bom-table -->", bom_table())

    for kind, raw in REPO_LINK.findall(markdown):
        path = REPO / unquote(raw)
        ok = path.is_file() if kind == "blob" else path.is_dir()
        if not ok:
            log.warning("%s links to %s/%s/main/%s, but the repository has no such %s",
                        page.file.src_uri, GITHUB, kind, raw, "file" if kind == "blob" else "folder")
    return markdown

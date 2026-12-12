#!/usr/bin/env python3
"""Convert Docs/VVS_Ballers_BOM.xlsx into Docs/VVS_Ballers_BOM.csv.

GitHub shows a .csv file as a table, so the CSV is the readable copy of the
bill of materials; the .xlsx stays the source. The CSV keeps every row of the
xlsx "BOM" sheet, with its part number (the xlsx "Part number" column: the
maker's or seller's number given by the buying link, or the part's own name
where that is a part number, and an em dash where neither gives one), and adds:
  * the quantity per robot (the xlsx quantities are for the set of two robots),
  * the line total (quantity x unit cost, the same formula as the xlsx),
  * where each price comes from, as the xlsx "Notes & price sources" sheet
    says: the five PCB prices are from the JLCPCB invoice, the rest are
    researched market estimates, not what the team paid,
  * a total for both robots and a total per robot.
Prices are in EUR, as in the xlsx.

  python tools/bom_to_csv.py          # write the CSV
  python tools/bom_to_csv.py --check  # change nothing; exit 1 if the CSV is out of date

Needs openpyxl (pip install openpyxl).
"""
import argparse
import csv
import io
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import openpyxl

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "RoboCup Internationals 2025-26" / "Docs"
XLSX = DOCS / "VVS_Ballers_BOM.xlsx"
CSV_OUT = DOCS / "VVS_Ballers_BOM.csv"

ROBOTS = 2
INVOICE_ROWS = ("Main PCB", "IR PCB", "Line PCB", "Ultrasonic PCB", "Power PCB")
EXPECTED_HEADER = ["Name of the part", "How many used", "Link where it can be bought",
                   "Cost of one piece", "Total cost per part"]
PART_NUMBER = "Part number"


def money(x) -> str:
    return str(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def build_csv() -> str:
    wb = openpyxl.load_workbook(XLSX, data_only=False)
    notes = " ".join(str(r[0]) for r in wb["Notes & price sources"].iter_rows(values_only=True) if r[0])
    if "Currency: EUR" not in notes or "PCB PRICES CONFIRMED from JLCPCB invoice" not in notes:
        raise SystemExit("The xlsx notes no longer say EUR and JLCPCB-invoice PCB prices; update this script")
    ws = wb["BOM"]
    header = [c.value for c in ws[1]]
    if header[:5] != EXPECTED_HEADER or PART_NUMBER not in header:
        raise SystemExit(f"Unexpected BOM columns: {header}")
    pn_col = header.index(PART_NUMBER)

    rows, total = [], Decimal("0")
    xlsx_total_formula = None
    for r in ws.iter_rows(min_row=2, values_only=True):
        name, qty, link, unit, _ = r[:5]
        if name is None:
            continue
        if str(name).startswith("TOTAL"):
            xlsx_total_formula = r[4]
            continue
        part_number = str(r[pn_col] or "").strip()
        if not part_number:
            raise SystemExit(f"No part number for '{name}' (use an em dash where there is none)")
        qty, unit = int(qty), Decimal(str(unit))
        if qty % ROBOTS:
            raise SystemExit(f"Quantity {qty} for '{name}' is not split evenly over {ROBOTS} robots")
        line_total = unit * qty
        total += line_total
        source = "JLCPCB invoice" if str(name).startswith(INVOICE_ROWS) else "market estimate"
        rows.append([name, part_number, qty // ROBOTS, qty, money(unit), money(line_total), source, link])

    if xlsx_total_formula != f"=SUM(E2:E{len(rows) + 1})":
        raise SystemExit(f"Unexpected total formula in the xlsx: {xlsx_total_formula}")

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Part", "Part number", "Qty per robot", f"Qty ({ROBOTS} robots)", "Unit cost (EUR)",
                "Line total (EUR)", "Price source", "Where to buy"])
    w.writerows(rows)
    w.writerow([f"TOTAL ({ROBOTS} robots)", "", "", "", "", money(total), "", ""])
    w.writerow(["TOTAL per robot", "", "", "", "", money(total / ROBOTS), "", ""])
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the CSV is out of date")
    args = ap.parse_args()
    text = build_csv()
    rel = CSV_OUT.relative_to(REPO).as_posix()
    current = CSV_OUT.read_bytes().decode("utf-8").replace("\r\n", "\n") if CSV_OUT.exists() else None
    if current == text:
        print(f"up to date   {rel}")
        return 0
    if args.check:
        print(f"OUT OF DATE  {rel}\nRun  python tools/bom_to_csv.py  and commit the result.")
        return 1
    CSV_OUT.write_bytes(text.encode("utf-8"))
    print(f"wrote        {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

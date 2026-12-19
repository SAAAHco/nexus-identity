"""Turn selected tables of the 2023 Irrigation and Water Management Survey into one tidy file.

Source: USDA National Agricultural Statistics Service, 2023 Irrigation and Water Management Survey (2022 Census of
Agriculture, Volume 3, Special Studies, Part 1, AC-22-SS-1), CSV edition, file fris_all_tables.csv.

The CSV edition stores each printed page as a block of rows that share a key: 't' rows carry the titles, 'h' rows the
column headings and 'd' rows the data. Geographic areas are rows. Tables that print two survey years carry the year in
the second cell, and the row of the earlier year has an empty first cell.

Output columns: table, area, year, column, value, flag
    value  numeric value, empty when the cell is not a number
    flag   the printed symbol when the cell is not a number: (D) withheld, (Z) less than half the unit shown,
           (NA) not available, (X) not applicable, - zero

Usage:  python -I iwms_tidy.py <fris_all_tables.csv> <output.csv> <table numbers separated by commas>
"""
import csv
import io
import re
import sys


def blocks(path):
    cur = None
    with io.open(path, encoding="latin-1", newline="") as f:
        for row in csv.reader(f):
            if not row:
                continue
            key, kind, cells = row[0], row[1], [c.strip() for c in row[2:]]
            if cur is None or key != cur["key"]:
                if cur is not None:
                    yield cur
                cur = {"key": key, "titles": [], "h": [], "d": []}
            if kind == "t":
                cur["titles"].append(cells[0] if cells else "")
            elif kind == "h":
                cur["h"].append(cells)
            elif kind == "d":
                cur["d"].append(cells)
    if cur is not None:
        yield cur


def table_no(block):
    for t in block["titles"]:
        m = re.match(r"Table\s+(\d+)\.", t)
        if m:
            return int(m.group(1))
    return None


def columns(block):
    width = max(len(r) for r in block["h"] + block["d"])
    names = []
    for j in range(width):
        parts = []
        for r in block["h"]:
            v = r[j] if j < len(r) else ""
            v = re.sub(r"\d/$", "", v).strip()          # footnote marks such as 1/
            if v and (not parts or parts[-1] != v):
                parts.append(v)
        names.append(re.sub(r"\s+", " ", " ".join(parts)))
    return names


def records(path, wanted):
    for b in blocks(path):
        n = table_no(b)
        if n not in wanted or not b["h"]:
            continue
        cols = columns(b)
        area = None
        for r in b["d"]:
            if not any(r):
                continue
            first = r[0]
            two_year = len(r) > 1 and re.match(r"^(19|20)\d\d$", r[1] or "") and (len(cols) < 2 or not cols[1])
            if first:
                if first.upper().endswith("DATA"):      # divider rows such as "2023 DATA"
                    continue
                area = first
            if area is None:
                continue
            if two_year:
                year, start = int(r[1]), 2
            else:
                year, start = 2023, 1
            for j in range(start, len(r)):
                v = r[j]
                if v == "" or j >= len(cols) or not cols[j]:
                    continue
                txt = v.replace(",", "")
                try:
                    num, flag = repr(float(txt)) if "." in txt else str(int(txt)), ""
                except ValueError:
                    num, flag = "", v
                yield (n, area, year, cols[j], num, flag)


def main():
    src, out = sys.argv[1], sys.argv[2]
    wanted = set(int(x) for x in sys.argv[3].split(","))
    n = 0
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["table", "area", "year", "column", "value", "flag"])
        for rec in records(src, wanted):
            w.writerow(rec)
            n += 1
    print("wrote %d records for tables %s to %s" % (n, sorted(wanted), out))


if __name__ == "__main__":
    main()

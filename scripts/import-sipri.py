"""Build the map's 2021–25 research excerpt from SIPRI's revised v1.2 workbook."""

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook

MODULE = Path(__file__).resolve().parents[1]
YEARS = list(range(2021, 2026))
SHEETS = {"usd": "Current US$", "real": "Constant (2024) US$", "gdp": "Share of GDP"}
ALIASES = {
    "Cape Verde": "CPV", "Congo, DR": "COD", "Congo, Republic": "COG",
    "Cote d'Ivoire": "CIV", "Gambia, The": "GMB", "Eswatini": "SWZ",
    "Tanzania": "TZA", "Korea, South": "KOR", "Timor Leste": "TLS",
    "Viet Nam": "VNM", "Kyrgyz Republic": "KGZ", "Serbia": "SRB", "Türkiye": "TUR",
}
FLAGS = {("indexed", 12): "estimate", ("indexed", 10): "uncertain"}


def numeric(cell):
    return type(cell.value) in (int, float)


def read_series(sheet, country_ids, countries, metric):
    rows = list(sheet.rows)
    header = next(index for index, row in enumerate(rows) if row[0].value == "Country")
    columns = {cell.value: i for i, cell in enumerate(rows[header]) if type(cell.value) is int}
    if not set(YEARS) <= columns.keys():
        raise ValueError(f"Missing release years in {sheet.title}")
    available = reproduced = 0
    seen = set()
    for row in rows[header + 1:]:
        if not any(numeric(row[i]) for i in columns.values()):
            continue
        available += sum(numeric(row[i]) for i in columns.values())
        name = row[0].value
        cells = [row[columns[year]] for year in YEARS]
        if name == "European Union" or not any(map(numeric, cells)):
            continue
        code = country_ids.get(name)
        if not code or code in seen:
            raise ValueError(f"Missing or duplicate map code for {name} in {sheet.title}")
        seen.add(code)
        entry = countries.setdefault(code, {"name": name, "series": {}})
        values = []
        for cell in cells:
            if not numeric(cell):
                values.append(None)
                continue
            color = cell.font.color
            flag = FLAGS.get((color.type, color.value)) if color else None
            values.append([cell.value, flag])
            reproduced += 1
        entry["series"][metric] = values
    if not reproduced or reproduced * 10 >= available:
        raise ValueError(f"{sheet.title}: {reproduced}/{available} outside the intended excerpt scope")
    print(f"{sheet.title}: {reproduced}/{available} numeric cells ({reproduced / available:.1%})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    world = json.loads((MODULE.parent / "conflict/site/data/world.json").read_text())
    country_ids = {f["properties"]["name"]: f["properties"]["id"] for f in world["features"]}
    if not set(ALIASES.values()) <= set(country_ids.values()):
        raise ValueError("The basemap lacks a reviewed alias target")
    country_ids.update(ALIASES)
    workbook = load_workbook(args.workbook, read_only=True, data_only=True)
    countries = {}
    for metric, sheet in SHEETS.items():
        read_series(workbook[sheet], country_ids, countries, metric)
    payload = {"years": YEARS, "countries": dict(sorted(countries.items()))}
    output = MODULE / "site/data/sipri.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

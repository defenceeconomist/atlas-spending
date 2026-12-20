"""Snapshot the World Bank's 2024 GDP price level index for the spending map."""

import argparse
import json
import math
from pathlib import Path
from urllib.request import urlopen

DATA = Path(__file__).resolve().parents[1] / "site/data"
INDICATOR = "PA.NUS.GDP.PLI"
YEAR = "2024"
SOURCE = f"https://data.worldbank.org/indicator/{INDICATOR}"
API = f"https://api.worldbank.org/v2/country/all/indicator/{INDICATOR}?format=json&date={YEAR}&per_page=300"
WORLD_BANK_CODES = {"KOS": "XKX", "SDS": "SSD"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response", type=Path, help="Use a saved JSON response from the World Bank API")
    args = parser.parse_args()

    with args.response.open() if args.response else urlopen(API, timeout=30) as response:
        metadata, rows = json.load(response)
    if metadata["pages"] != 1 or metadata["total"] != len(rows):
        raise ValueError("Expected the complete World Bank response in one page")

    values = {}
    for row in rows:
        if row["indicator"]["id"] != INDICATOR or row["date"] != YEAR:
            raise ValueError("Unexpected indicator or observation year")
        value = row["value"]
        if isinstance(value, (int, float)) and math.isfinite(value) and value > 0:
            values[row["countryiso3code"]] = value
    if values.get("USA") != 100:
        raise ValueError("The price level index must use the United States as its base of 100")

    countries = json.loads((DATA / "sipri.json").read_text())["countries"]
    levels = {}
    for code in sorted(countries):
        value = values.get(WORLD_BANK_CODES.get(code, code))
        if value is not None:
            levels[code] = value
    if len(levels) < len(countries) * 0.8:
        raise ValueError("Unexpectedly low country coverage")
    payload = {
        "source": SOURCE, "indicator": INDICATOR, "year": int(YEAR),
        "lastUpdated": metadata["lastupdated"], "levels": levels,
    }
    (DATA / "ppp.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(f"World Bank GDP price levels matched {len(levels)} of {len(countries)} SIPRI countries")


if __name__ == "__main__":
    main()

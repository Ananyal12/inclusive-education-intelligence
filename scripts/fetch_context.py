"""Refresh World Bank country context. The app uses the checked-in snapshot offline."""
from pathlib import Path
import json
import urllib.request
import csv

ROOT = Path(__file__).resolve().parents[1]
COUNTRIES = {
    "COD": "Democratic Republic of the Congo", "CAF": "Central African Republic",
    "TCD": "Chad", "STP": "Sao Tome and Principe", "GMB": "The Gambia",
    "GHA": "Ghana", "GNB": "Guinea-Bissau", "SLE": "Sierra Leone", "TGO": "Togo",
}
INDICATORS = {"gdp_per_capita_usd": "NY.GDP.PCAP.CD",
              "education_spending_pct_gdp": "SE.XPD.TOTL.GD.ZS"}

def fetch():
    rows = []
    for field, code in INDICATORS.items():
        url = (f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}"
               f"/indicator/{code}?date=2017:2019&format=json&per_page=200")
        with urllib.request.urlopen(url, timeout=45) as response:
            payload = json.load(response)
        if len(payload) != 2 or int(payload[0]["pages"]) != 1:
            raise ValueError("Unexpected World Bank response")
        for item in payload[1]:
            iso = item["countryiso3code"]
            if iso in COUNTRIES:
                rows.append({"country": COUNTRIES[iso], "iso3": iso,
                             "year": item["date"], "indicator": field,
                             "value": item["value"]})
    if len(rows) != len(COUNTRIES) * 3 * len(INDICATORS):
        raise ValueError("Incomplete World Bank response; snapshot unchanged")
    path = ROOT / "data" / "world_bank_context.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["country", "iso3", "year", "indicator", "value"])
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["iso3"], r["year"], r["indicator"])))
    print(f"Saved {len(rows)} World Bank observations to {path}")

if __name__ == "__main__":
    fetch()

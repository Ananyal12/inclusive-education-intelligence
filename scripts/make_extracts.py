"""Rebuild CSV extracts transcribed from UNICEF's regional report.

Values are published percentages, not individual-level survey records.
See docs/data.md for table references and limitations.
"""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
countries = [
    "Democratic Republic of the Congo", "Central African Republic", "Chad",
    "Sao Tome and Principe", "The Gambia", "Ghana", "Guinea-Bissau",
    "Sierra Leone", "Togo",
]
years = ["2017-18", "2018-19", "2019", "2019", "2018", "2017-18", "2018-19", "2017", "2017"]

def write(name, fields, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)

# Figure 4.5 and Figure 4.7. Order within each pair is with, without.
primary = [(74,78),(71,74),(38,45),(84,89),(79,81),(80,82),(63,70),(82,82),(84,94)]
secondary = [(21,31),(10,14),(14,14),(37,60),(29,45),(36,44),(9,8),(32,40),(53,56)]
rows = []
for i, country in enumerate(countries):
    for level, pair in [("Primary", primary[i]), ("Lower secondary", secondary[i])]:
        for status, value in zip(["With difficulties", "Without difficulties"], pair):
            rows.append([country, years[i], level, status, value])
write("attendance.csv", ["country", "survey_year", "level", "status", "percent"], rows)

# Tables 2.1 and 2.3. Selected domains plus the any-difficulty measure.
young = {
    "Any difficulty":[7,15,10,5,5,11,5,7,8],
    "Learning":[3,7,4,2,2,4,0.2,3,2],
    "Communicating":[2,5,4,1,1,1,0.2,2,2],
    "Hearing":[1,1,1,0.2,0.2,0.1,0.1,0.1,0.3],
    "Seeing":[1,1,1,0.2,0.1,0.1,0.3,0.1,0.4],
}
older = {
    "Any difficulty":[20,31,29,20,10,21,16,23,21],
    "Learning":[1,4,1,3,2,5,0.3,2,2],
    "Communicating":[0.4,2,1,0.5,1,1,0.2,0.5,1],
    "Hearing":[0.2,1,0.3,1,0.07,0.3,0.1,0.2,0.5],
    "Seeing":[0.4,1,0.3,1,0.4,0.5,0.1,0.2,1],
}
rows = []
for age, domains in [("2-4", young), ("5-17", older)]:
    for domain, values in domains.items():
        for i, value in enumerate(values):
            rows.append([countries[i], years[i], age, domain, value])
write("functioning.csv", ["country", "survey_year", "age", "domain", "percent"], rows)

# Annex A.3. Ghana is omitted because its total conflicts with Table 2.3.
equity = {
    "Total":[20,31,29,20,10,None,16,23,21],
    "Boys":[20,32,29,21,12,None,16,24,21],
    "Girls":[19,31,29,20,8,None,16,23,21],
    "Urban":[18,29,29,19,10,None,16,22,22],
    "Rural":[21,33,29,24,10,None,16,24,21],
    "Poorest":[25,34,31,29,10,None,16,24,19],
    "Second":[21,32,30,21,10,None,13,24,21],
    "Middle":[17,32,27,20,11,None,19,25,23],
    "Fourth":[16,34,27,20,10,None,18,24,21],
    "Richest":[18,25,28,13,9,None,16,19,22],
}
rows = []
for group, values in equity.items():
    for i, value in enumerate(values):
        if value is not None:
            rows.append([countries[i], years[i], "5-17", group, value])
write("equity.csv", ["country", "survey_year", "age", "group_name", "percent"], rows)
print("Wrote published table extracts to", DATA)

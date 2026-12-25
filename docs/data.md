# Data dictionary and provenance

## Source

UNICEF, *In pursuit of education for all in West and Central Africa: A regional analysis of the education of children with disabilities*.

[Full report](https://www.unicef.org/wca/media/8151/file/In-pursuit-of-education-for-all-full-report-EN.pdf)

The included CSVs are manually transcribed extracts of published, rounded percentages from MICS round 6, not raw respondent records. The underlying surveys span 2017–2021 in the report; the nine included country survey years are recorded in each row using Annex A.1.

| File | Source | Grain |
| --- | --- | --- |
| attendance.csv | Figures 4.5 and 4.7 | Country, survey year, education level, difficulty status |
| functioning.csv | Tables 2.1 and 2.3, with the DRC 2–4 total from Annex A.2 | Country, survey year, age group, domain |
| equity.csv | Annex A.3 | Country, survey year, age group, subgroup |
| research_notes.json | UNICEF and CDC pages linked per note | One curated summary per entry |
| world_bank_context.csv | World Bank World Development Indicators API | Country, year, indicator |

World Bank indicators are GDP per capita in current US dollars (NY.GDP.PCAP.CD) and government expenditure on education as a percentage of GDP (SE.XPD.TOTL.GD.ZS). The refresh script is `scripts/fetch_context.py`. Missing values are retained. The dashboard joins the end year of each UNICEF survey.

The DRC 2–4 any-difficulty figure in Table 2.1 differs from Annex A.2. The extract uses the annex value, which agrees with Figure 2.2. Ghana's 5–17 any-difficulty total in Annex A.3 differs from Table 2.3. Ghana is excluded from the equity extract pending clarification. The functioning table uses Table 2.3 for Ghana.

## Definitions

- **Adjusted net attendance rate** measures attendance at the relevant education level for the official age group, including attendance at a higher level. Refer to the report for the precise indicator definition.
- **Gap in percentage points** is the rate without reported functional difficulties minus the rate with reported difficulties. A negative value indicates a higher rate for the latter group.
- **Functional difficulty** follows age-specific UNICEF/Washington Group caregiver questions and thresholds. It is not a clinical diagnosis.
- **Wealth quintile** is a relative household wealth grouping within a survey. It is not a comparable income amount across countries.
- **Percent** is stored on a 0–100 scale. Some domain categories overlap and must not be added.

## Limitations

These are historical estimates for nine countries, not global figures. The samples and education systems differ. The dashboard's country means are unweighted and are not population estimates. Published rates are rounded and no standard errors are included here, so gaps are descriptive. Consult the report's confidence intervals before making statistical claims.

The child functioning questions differ by age. The extracts cannot track individual development, identify Down syndrome or intellectual disability diagnoses, measure healthcare access or establish why attendance gaps exist. Attendance alone cannot establish classroom inclusion, learning support or quality. The report notes that MICS does not distinguish mainstream and specialized schools for this analysis. The research notes provide context and are not additional survey measurements.

## Rebuild

Run `python scripts/make_extracts.py` to regenerate the included CSVs from the transcribed values. This script does not download or recompute survey microdata. Verify any revised figures against the report before editing the script.

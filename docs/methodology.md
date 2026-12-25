# Analytical workflow

1. Transcribe published UNICEF tables and figures into reproducible CSV extracts.
2. Fetch World Bank indicators for each country and year from the public API.
3. Validate key uniqueness and percentage ranges. Preserve missing economic values.
4. Join attendance groups by country, survey year and education level.
5. Calculate the gap in percentage points and rank it within each level using SQL DENSE_RANK.
6. Join economic context using the survey end year. A survey spanning two years uses the second year.
7. Display descriptive comparisons and a Spearman rank correlation when at least five complete country observations are available.
8. Retrieve relevant source notes and calculated facts using a blend of lexical and latent-vector similarity.

## Interpretation

Ranks are calculated across all nine countries before dashboard filters. The gap is the rate without reported difficulties minus the rate with reported difficulties. Country averages are equally weighted. The rank correlation is exploratory and does not account for survey uncertainty or confounding.

## World Bank sources

- [GDP per capita, current US$](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD)
- [Government expenditure on education, total, % of GDP](https://data.worldbank.org/indicator/SE.XPD.TOTL.GD.ZS)
- [API documentation](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581)

The snapshot contains country-year observations for 2017–2019. Some education expenditure values are missing. The dashboard excludes these observations from that chart.

## Research retrieval

Each passage has a title, summary and source URL. TF-IDF represents words and phrases. Truncated SVD reduces those vectors into a local latent space. Search combines the two cosine similarities with weights of 0.8 and 0.2. A query must share a term with a passage to return it. The default answer quotes the highest-ranked summary. Optional generation receives the retrieved passages and is instructed to cite their numbers.

## Verification

The test suite covers data coverage, SQL gaps and ranks, context joins, retrieval and Streamlit behavior. It does not validate the optional external model or PostgreSQL service.

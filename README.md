# Inclusive Education Intelligence

A data analyst portfolio platform exploring school attendance gaps and functional difficulties across nine West and Central African countries.

## Features

- **Overview** compares attendance gaps, country ranks, medians and economic context.
- **Country explorer** shows education-level comparisons and selected functioning domains.
- **Equity & functioning** explores demographic and wealth breakdowns where available.
- **Research assistant** retrieves source-linked research passages and calculated country facts. Optional LLM generation uses the retrieved evidence.
- **Data & methods** exposes SQL, data quality, source tables and downloadable analysis.

## Architecture

```text
UNICEF published report extracts    World Bank API
               |                         |
               v                         v
         CSV snapshots <-------- refresh script
               |
        pandas validation
               |
      SQLite / PostgreSQL
               |
     SQL joins + window ranks
               |
      Streamlit + Plotly
               |
  Country facts + curated source notes
               |
    TF-IDF + latent-vector retrieval
               |
     Evidence answer / optional LLM
```

The default application runs offline after installation. The World Bank snapshot is refreshed manually. The research index uses TF-IDF and truncated singular value decomposition for local latent-vector retrieval. It searches curated summaries and calculated facts. It does not index entire reports.

## Run locally

Use Python 3.12 and open a terminal in this folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the URL printed in the terminal. Keep the terminal running. On macOS or Linux use `.venv/bin/python`.

## Reproduce the analysis

```powershell
python scripts/make_extracts.py
python scripts/fetch_context.py
python -m unittest discover -s tests -v
python scripts/export.py
```

The fetch script retrieves a fresh World Bank snapshot and requires internet access. World Bank values may be revised. The export script writes CSVs for Excel or Power BI. The GitHub Actions workflow runs the tests on pushes and pull requests.

## Deployment

### Streamlit Community Cloud

1. Upload the project files to a GitHub repository.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and create an app from that repository.
3. Select the branch and `app.py`, choose Python 3.12 and deploy.
4. Open the assigned URL and verify the overview and research tabs.

See the [official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy). A public deployment requires access to the hosting account and repository.

### Docker

```powershell
docker build -t inclusive-education .
docker run --rm -p 8501:8501 inclusive-education
```

### Optional PostgreSQL and LLM

Set `DATABASE_URL` to a dedicated PostgreSQL connection URL to use PostgreSQL. Existing versioned tables are reused. For a changed snapshot, use a fresh database or migrate the tables deliberately.

Set `OPENAI_API_KEY` in the environment to enable optional answer generation. `OPENAI_MODEL` can override the default model. Generation sends the question and retrieved notes to OpenAI and may incur charges. Local evidence retrieval needs no key.

## Power BI

Run `python scripts/export.py` and import the CSV files from `exports/` using **Get data > Text/CSV**. Use `attendance_gaps.csv` for country and level comparisons. A Power BI report file is not included.

## Data and limitations

See [provenance and definitions](docs/data.md) and [findings](docs/findings.md). UNICEF values are rounded published estimates, not respondent-level microdata. World Bank GDP per capita is in current US dollars and education spending is a percentage of GDP. The join uses the survey end year. Missing values remain missing.

The data cannot diagnose Down syndrome or intellectual disability, measure healthcare access or establish causes of attendance gaps. Country correlations use small samples and are exploratory. Research notes provide separate context on Down syndrome and support systems.

## Resume description

**Inclusive Education Intelligence | Python, SQL, Streamlit, Plotly, scikit-learn**

- Joined UNICEF attendance estimates with World Bank indicators across nine countries.
- Used SQL window functions to rank attendance gaps and built interactive country and equity views.
- Implemented source-linked hybrid retrieval and automated tests for calculations and app behavior.

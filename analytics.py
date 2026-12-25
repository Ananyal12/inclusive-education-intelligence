"""Small, reusable analytics functions for the dashboard."""
from pathlib import Path
import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

ROOT = Path(__file__).resolve().parent
TABLES = ("attendance", "functioning", "equity", "world_bank_context")

def load_data():
    frames = {name: pd.read_csv(ROOT / "data" / f"{name}.csv",
                               dtype={"survey_year": str}) for name in TABLES}
    keys = {
        "attendance": ["country", "survey_year", "level", "status"],
        "functioning": ["country", "survey_year", "age", "domain"],
        "equity": ["country", "survey_year", "age", "group_name"],
        "world_bank_context": ["country", "year", "indicator"],
    }
    for name, frame in frames.items():
        if frame.empty or (name != "world_bank_context" and frame.isna().any().any()):
            raise ValueError(f"{name}: empty data or missing values")
        if name != "world_bank_context" and not frame["percent"].between(0, 100).all():
            raise ValueError(f"{name}: percentage outside 0–100")
        if name == "world_bank_context" and (frame["value"].dropna() < 0).any():
            raise ValueError("world_bank_context: negative value")
        if frame.duplicated(keys[name]).any():
            raise ValueError(f"{name}: duplicate observations")
    return frames

def make_database(frames, url=None):
    """Use a temporary local SQLite database or an optional dedicated PostgreSQL DB."""
    url = url or os.environ.get("DATABASE_URL")
    if url:
        if url.startswith("postgres://"):
            url = "postgresql+psycopg://" + url[len("postgres://"):]
        elif url.startswith("postgresql://"):
            url = "postgresql+psycopg://" + url[len("postgresql://"):]
        engine = create_engine(url)
    else:
        engine = create_engine("sqlite://", poolclass=StaticPool,
                               connect_args={"check_same_thread": False})
    # Versioned names keep this demo separate from other tables.
    from sqlalchemy import inspect
    with engine.begin() as conn:
        for name, frame in frames.items():
            table = f"inclusion_v1_{name}"
            if not inspect(conn).has_table(table):
                frame.to_sql(table, conn, index=False, if_exists="fail")
    return engine

GAP_SQL = """
SELECT a.country, a.survey_year, a.level,
       a.percent AS with_difficulties,
       b.percent AS without_difficulties,
       b.percent - a.percent AS gap_pp
FROM inclusion_v1_attendance a
JOIN inclusion_v1_attendance b
  ON a.country = b.country AND a.survey_year = b.survey_year AND a.level = b.level
WHERE a.status = 'With difficulties' AND b.status = 'Without difficulties'
ORDER BY a.country, a.level
"""

def attendance_gaps(engine):
    with engine.connect() as conn:
        return pd.read_sql(text(GAP_SQL), conn)

RANK_SQL = """
WITH gaps AS (
  SELECT a.country, a.survey_year, a.level,
         a.percent AS with_difficulties, b.percent AS without_difficulties,
         b.percent - a.percent AS gap_pp
  FROM inclusion_v1_attendance a
  JOIN inclusion_v1_attendance b
    ON a.country = b.country AND a.survey_year = b.survey_year AND a.level = b.level
  WHERE a.status = 'With difficulties' AND b.status = 'Without difficulties'
), ranked AS (
  SELECT gaps.*,
         DENSE_RANK() OVER (PARTITION BY level ORDER BY gap_pp DESC) AS gap_rank,
         AVG(gap_pp) OVER (PARTITION BY level) AS level_mean_gap
  FROM gaps
), context AS (
  SELECT country, year,
         MAX(CASE WHEN indicator = 'gdp_per_capita_usd' THEN value END) AS gdp_per_capita_usd,
         MAX(CASE WHEN indicator = 'education_spending_pct_gdp' THEN value END) AS education_spending_pct_gdp
  FROM inclusion_v1_world_bank_context
  GROUP BY country, year
)
SELECT r.*, r.gap_pp - r.level_mean_gap AS gap_vs_mean,
       c.gdp_per_capita_usd, c.education_spending_pct_gdp
FROM ranked r
LEFT JOIN context c ON c.country = r.country
 AND c.year = CASE WHEN LENGTH(r.survey_year) > 4
     THEN CAST(SUBSTR(r.survey_year, 1, 4) AS INTEGER) + 1
     ELSE CAST(r.survey_year AS INTEGER) END
ORDER BY r.level, r.gap_rank, r.country
"""

def ranked_comparisons(engine):
    """Rank gaps within each education level and join end-year economic context."""
    with engine.connect() as conn:
        return pd.read_sql(text(RANK_SQL), conn)

def peer_summary(rows):
    """Descriptive, equally weighted country statistics for the current selection."""
    return {
        "mean": float(rows.gap_pp.mean()),
        "median": float(rows.gap_pp.median()),
        "range": float(rows.gap_pp.max() - rows.gap_pp.min()),
        "count": int(len(rows)),
    }

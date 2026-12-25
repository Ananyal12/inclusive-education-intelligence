"""Export dashboard tables and calculated gaps for Power BI or Excel."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analytics import load_data, make_database, attendance_gaps, ranked_comparisons

out = Path(__file__).resolve().parents[1] / "exports"
out.mkdir(exist_ok=True)
frames = load_data()
engine = make_database(frames, url="sqlite://")
for name, frame in frames.items():
    frame.to_csv(out / f"{name}.csv", index=False)
attendance_gaps(engine).to_csv(out / "attendance_gaps.csv", index=False)
ranked_comparisons(engine).to_csv(out / "country_comparisons.csv", index=False)
engine.dispose()
print("Exported CSV files to", out)

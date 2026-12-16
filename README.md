# ScoutIQ — AI-Powered Football Scouting & Analytics

An end-to-end Data Science & Machine Learning football scouting platform built progressively from raw FBref Top 5 European Leagues player data to an interactive Streamlit application.

## Project Goals
- **Player Profiling**: Break players down into per-90 attributes and positional percentile rankings.
- **Undervalued Player Discovery**: Surface players outperforming simple goal/assist rankings.
- **Player Similarity & Clustering**: Find statistically similar players and tactical profiles using ML.
- **Explainable Scouting**: Make recommendations transparent and highlight statistical limitations.

## Project Structure
- `data/raw/` — Original untouched datasets (ignored by Git)
- `data/processed/` — Cleaned, analysis-ready datasets
- `data/external/` — Supplementary datasets
- `notebooks/` — Jupyter notebooks for exploration and experiments
- `src/` — Reusable Python modules (`src/cleaning.py`)
- `tests/` — Automated unit tests (`pytest`)
- `sql/` — SQL queries and database scripts
- `app/` — Streamlit web application
- `reports/` — Data dictionary, charts, and analytical reports
- `models/` — Saved ML models and scalers

## Quick Start
```bash
git clone https://github.com/MaroCoding/ScoutIQ.git
cd ScoutIQ
pip install -r requirements.txt
```

### Run Unit Tests
```bash
pytest -v
```

### Run the Cleaning Pipeline Programmatically
```python
from src.cleaning import run_cleaning_pipeline

outfield_df, gk_df = run_cleaning_pipeline(
    raw_csv_path="data/raw/players_data-2024_2025.csv",
    output_dir="data/processed",
)
```

## Roadmap Progress
- [x] Phase 0 — Environment & Project Foundation
- [x] Phase 1 — Data Acquisition & Understanding
- [x] Phase 2 — Data Cleaning & Preprocessing (notebook + modular `src/cleaning.py` + tests)
- [ ] Phase 3 — Exploratory Data Analysis (EDA)
- [ ] Phase 4 — SQL & Database Management
- [ ] Phase 5 — Feature Engineering & Football Metrics
- [ ] Phase 6 — Machine Learning & Player Similarity
- [ ] Phase 7 — Scouting Intelligence & Undervalued Players
- [ ] Phase 8 — Streamlit Application
- [ ] Phase 9 — Explainability & Validation
- [ ] Phase 10 — Deployment & Portfolio Presentation

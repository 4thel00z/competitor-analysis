<div align="center">

# Competitor Analysis

**Scrape competitor websites. Extract features. Estimate costs.**

[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Turso](https://img.shields.io/badge/Turso-00C6AE?style=flat&logo=turso&logoColor=white)](https://turso.tech)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev)
[![Tailwind](https://img.shields.io/badge/Tailwind-06B6D4?style=flat&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)

[Features](#features) · [Quick Start](#quick-start) · [Dashboard](#dashboard) · [Schema](#schema)

<br>

<img src="screenshot.png" alt="Dashboard Screenshot" width="800">

</div>

---

## Features

| | |
|---|---|
| **Web Scraping** | Extract features from competitor product pages |
| **Cost Estimation** | Classify complexity with developer hour ranges |
| **Persistent Storage** | SQLite locally or Turso for cloud sync |
| **Interactive Dashboard** | Gumroad-styled UI for feature selection |
| **Export** | JSON and CSV export of selected features |

## Quick Start

```bash
# Initialize database
python scripts/init_db.py competitors.db

# Analyze competitor (via Claude Code)
# → "Analyze https://competitor.com/features"

# Launch dashboard
python scripts/generate_dashboard.py competitors.db --serve
```

## Dashboard

The dashboard provides an interactive UI to browse, filter, and select features.

```bash
python scripts/generate_dashboard.py competitors.db --serve --port 8080
```

**Features:**
- Filter by competitor, category, complexity
- Select features with running cost totals
- Export selection as JSON/CSV
- Gumroad-inspired design

## Schema

```sql
competitors     (id, name, url, description)
categories      (id, name, description)
features        (id, competitor_id, name, category_id, complexity,
                 estimated_hours_min, estimated_hours_max, source_url)
analysis_runs   (id, competitor_id, urls_analyzed, features_found)
```

| View | Description |
|------|-------------|
| `feature_summary` | Features joined with competitor/category |
| `competitor_cost_summary` | Aggregated hours per competitor |

## Complexity Levels

| Level | Hours | Indicators |
|-------|-------|------------|
| `simple` | 2-8h | CRUD, basic UI, toggles |
| `medium` | 8-24h | Integrations, dashboards |
| `complex` | 24-80h | AI, real-time, custom engines |

## Scripts

| Script | Usage |
|--------|-------|
| `init_db.py` | `python scripts/init_db.py <path.db> [--token TOKEN]` |
| `generate_dashboard.py` | `python scripts/generate_dashboard.py <path.db> [--serve] [--port PORT]` |

---

<div align="center">

**MIT License**

</div>

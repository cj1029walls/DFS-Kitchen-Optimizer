# 🍳 DFS Kitchen Optimizer

A professional-grade Streamlit web app for generating optimized DFS lineups using **pydfs-lineup-optimizer**.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

## Features

| Feature | Details |
|---|---|
| **File Upload** | CSV with player projections & ownership |
| **Sites** | DraftKings |
| **Sports** | MLB, NBA, NHL |
| **Lineup Count** | 1–200 lineups |
| **Max Overlap** | Control player re-use across lineups |
| **Salary Buffer** | Reduce effective cap for safety margin |
| **Team Stacking** | Min/max players from the same team |
| **Ownership Cap** | Per-player and total lineup ownership limits |
| **Export** | One-click CSV download for site upload |

## CSV Format

Your projections file must include these columns:

```
player,position,salary,proj_points,ownership,team
Shohei Ohtani,SP,9800,38.1,32.5,LAD
Aaron Judge,OF,6200,41.3,35.8,NYY
...
```

A `sample_projections.csv` is included for testing.

## Demo Mode

If `pydfs-lineup-optimizer` is not installed, the app runs in **Demo Mode** using a built-in greedy optimizer so you can preview all features immediately.

## Notes

- pydfs-lineup-optimizer requires Python 3.8+
- Some sport/site combinations may need the latest version of pydfs
- Ownership data improves lineup diversity significantly

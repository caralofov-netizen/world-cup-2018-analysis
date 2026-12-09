# ⚽ 2018 FIFA World Cup — Event Data Analysis

An interactive **command-line analytics tool** for the 2018 FIFA World Cup event data. Explore tournament-wide trends, dig into a single team's tactics, or break down any match with pass maps, shot maps and passing networks drawn on a real pitch with [`mplsoccer`](https://mplsoccer.readthedocs.io/).

> Full visual report: [`docs/DocScanner_Report.pdf`](docs/DocScanner_Report.pdf)

---

## ✨ Features

### 1 · General matches analysis
- **Goal distribution** in 15-minute intervals (incl. stoppage & extra time)
- **Stoppage-time activity** — events in first- and second-half added time
- **Cards time series** — when in a match cards are shown

### 2 · Team analysis
- **Tactical shift** — the team's average position per 15-minute window, plotted as a path on the pitch
- **Shot statistics** — pie chart of shot outcomes (goal, saved, blocked, off target, …)

### 3 · Specific match analysis
- **Top 10 passing pairs** (passer → receiver)
- **Pass map** with arrows for every completed pass
- **Pass height distribution** (ground / low / high)
- **Substitutions** — who came off, who came on, and when
- **Shot map** — goals vs. non-goals by location

The tool is fully menu-driven, validates every input, matches team names case-insensitively and parses event details safely (dicts or stringified dicts).

---

## 🖼️ Sample Outputs

<p align="center">
  <img src="docs/images/goals_by_interval.png" width="48%" alt="Goals by 15-minute interval">
  <img src="docs/images/shot_map_xg_iran_spain.png" width="40%" alt="Shot map with xG — Iran vs Spain">
</p>

<details>
<summary><b>More visuals</b></summary>

| | |
|---|---|
| ![Shot outcomes](docs/images/shot_outcomes_iran_spain.png) | ![Duels](docs/images/duel_comparison_iran_spain.png) |
| Shot outcomes — Iran vs Spain | Fouls, dribbles & turnovers — Iran vs Spain |
| ![Referees](docs/images/referee_stoppage_time.png) | ![Cards](docs/images/cards_time_series.png) |
| Stoppage time added per referee | Cards over the tournament |
| ![Passing](docs/images/passing_analysis.png) | ![Continents](docs/images/goals_by_continent.png) |
| Top passing pairs, pass map & pass height | Goals by continent and play pattern |
| ![Formations](docs/images/formation_changes_belgium.png) | ![Asian teams](docs/images/asian_teams_passing.png) |
| Belgium's in-match formation changes | Passing profile of the Asian teams |

</details>

---

## 🗂️ Project Structure

```
.
├── p5_4011244938.py            # CLI application
├── requirements.txt
└── docs/
    ├── DocScanner_Report.pdf   # Visual analysis report
    └── images/                 # Charts used in this README
```

---

## 📦 Data

The script expects two pickled pandas DataFrames in the working directory:

| File | Content |
|---|---|
| `2018_FIFA_WORLD_CUP_EVENTS.pkl` | One row per event: `team`, `event_name`, `event_time`, `event_details`, match id, … |
| `2018_FIFA_WORLD_CUP_MATCHES.pkl` | One row per match, with its match id |

Coordinates follow the **StatsBomb** pitch system (120 × 80). The data files are not included in this repository because of their size — place them next to the script before running.

---

## 🚀 Getting Started

```bash
git clone <this-repo-url>
cd <repo-folder>
pip install -r requirements.txt
python p5_4011244938.py
```

```
===================================
2018 FIFA World Cup Analysis CLI
===================================
1. General matches analysis
2. Team analysis
3. Specific match analysis
4. Exit
Choose an option (1-4):
```

---

## 🛠️ Tech Stack

Python · pandas · NumPy · Matplotlib · mplsoccer

---

## 🔭 Ideas for Extension

- Expected-goals (xG) shot maps for any match
- Export charts to files instead of only displaying them
- Player-level dashboards (heatmaps, progressive passes)
- A web UI (Streamlit) on top of the same functions

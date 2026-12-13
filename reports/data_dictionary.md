# ScoutIQ — Data Dictionary (Phase 1)

**Source:** FBref Top 5 European Leagues Player Stats (2024–2025 season) via Kaggle (`players_data-2024_2025.csv`)  
**Raw Dimensions:** 2,854 rows × 267 columns  
**Leagues Covered:** Premier League (`eng`), La Liga (`es`), Serie A (`it`), Bundesliga (`de`), Ligue 1 (`fr`)  
**Raw File Location:** `data/raw/players_data-2024_2025.csv` *(untouched source of truth, ignored by Git)*

---

## Core Scouting Columns

### 1. Player Identity & Playing Time
| Raw Column | Meaning | Notes |
|---|---|---|
| `Player` | Player full name | Mid-season transfers appear once per club |
| `Nation` | Nationality (e.g., `eng ENG`) | Can be cleaned to standard 3-letter code |
| `Pos` | Position(s) (e.g., `DF`, `MF,FW`) | Primary position listed first; 4 broad buckets (`GK`, `DF`, `MF`, `FW`) |
| `Squad` | Club name | |
| `Comp` | League / competition | Top 5 European leagues |
| `Age` | Player age | Useful for U23 / undervalued scouting |
| `Born` | Birth year | Used with `Player` + `Nation` to distinguish players with identical names |
| `MP` / `Starts` | Matches played / Matches started | |
| `Min` / `90s` | Total minutes played / 90-minute equivalents (`Min / 90`) | Filter by minimum minutes to prevent small-sample bias |

### 2. Attacking & Shooting
| Raw Column | Meaning |
|---|---|
| `Gls`, `Ast`, `G+A` | Goals, Assists, Goals + Assists |
| `G-PK`, `PK`, `PKatt` | Non-penalty goals, penalties scored/attempted |
| `xG`, `npxG` | Expected goals, Non-penalty expected goals |
| `Sh`, `SoT`, `SoT%` | Shots, Shots on target, Shots on target % |
| `npxG/Sh` | Average shot quality (non-penalty xG per shot) |
| `G-xG`, `np:G-xG` | Finishing over/under-performance vs expected goals |

### 3. Passing & Chance Creation
| Raw Column | Meaning |
|---|---|
| `Cmp`, `Att`, `Cmp%` | Passes completed, attempted, completion % |
| `TotDist`, `PrgDist` | Total passing distance, progressive passing distance |
| `xAG`, `xA` | Expected assisted goals, Expected assists |
| `KP` | Key passes (passes leading directly to a shot) |
| `1/3`, `PPA`, `CrsPA` | Passes into final third, passes into penalty area, crosses into penalty area |
| `PrgP` | Progressive passes |
| `SCA`, `SCA90`, `GCA`, `GCA90` | Shot-Creating Actions & Goal-Creating Actions (total and per 90) |

### 4. Progression & Possession
| Raw Column | Meaning |
|---|---|
| `Touches`, `Att 3rd_stats_possession`, `Att Pen` | Total touches, attacking-third touches, penalty-box touches |
| `Att_stats_possession`, `Succ`, `Succ%` | Take-ons (dribbles) attempted, succeeded, success % |
| `Carries`, `PrgC`, `CPA` | Ball carries, progressive carries, carries into penalty area |
| `PrgR` | Progressive passes received |
| `Mis`, `Dis` | Miscontrols and dispossessions |

### 5. Defense & Physical / Misc
| Raw Column | Meaning |
|---|---|
| `Tkl`, `TklW`, `Tkl%` | Tackles attempted, tackles won, dribblers tackled % |
| `Def 3rd`, `Mid 3rd`, `Att 3rd` | Tackles by pitch zone |
| `Int`, `Tkl+Int`, `Clr`, `Blocks_stats_defense` | Interceptions, tackles + interceptions, clearances, blocks |
| `Recov` | Loose ball recoveries |
| `Won`, `Lost_stats_misc`, `Won%` | Aerial duels won, lost, win % |
| `CrdY`, `CrdR`, `Fls`, `Fld` | Yellow/red cards, fouls committed, fouls drawn |

### 6. Goalkeeping (GK Only)
| Raw Column | Meaning |
|---|---|
| `GA`, `GA90` | Goals against (total and per 90) |
| `SoTA`, `Saves`, `Save%` | Shots on target against, saves, save % |
| `CS`, `CS%` | Clean sheets and clean sheet % |
| `PSxG`, `PSxG+/-` | Post-shot expected goals and shot-stopping value added |

---

## Phase 1 Data Quality Findings (Inputs for Phase 2 Cleaning)
1. **Mid-season transfer duplicates:** Players who played for two clubs in 2024–2025 have two rows. Must decide how to handle/aggregate them using `Player` + `Born` + `Nation`.
2. **Multi-position strings:** `Pos` contains ordered combinations (`MF,FW` vs `FW,MF`). Extract `primary_pos` and separate `GK` from outfield players.
3. **Small-sample bias:** Low-minute players distort per-90 rates; apply a minimum minutes filter for scouting comparisons and ML models.
4. **Merged `_stats_` columns:** Drop redundant identity copies (`Rk_stats_*`, `Nation_stats_*`, `Age_stats_*`, etc.), while keeping and cleanly renaming colliding stat columns (`Att` vs `Att_stats_possession`, `Blocks_stats_defense`, etc.).
5. **Expected missing values:** ~92–93% `NaN` in goalkeeper columns is structural (outfield players). Remaining percentage `NaN`s (`SoT%`, `G/Sh`, `Succ%`, `Tkl%`, `Won%`) come from `0` attempts (`0 / 0`).

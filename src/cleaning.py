"""Reusable data cleaning pipeline for ScoutIQ (FBref Top 5 European Leagues)."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

COLUMN_MAP: dict[str, str] = {
    # Identity & playing time
    "Player": "player_name",
    "Nation": "nation",
    "Pos": "position_raw",
    "Squad": "squad",
    "Comp": "league",
    "Age": "age",
    "Born": "birth_year",
    "MP": "matches_played",
    "Starts": "starts",
    "Min": "minutes",
    "90s": "nineties",
    # Attacking & shooting
    "Gls": "goals",
    "Ast": "assists",
    "G-PK": "non_penalty_goals",
    "PK": "penalties_scored",
    "PKatt": "penalties_att",
    "xG": "xg",
    "npxG": "npxg",
    "xAG": "xag",
    "Sh": "shots",
    "SoT": "shots_on_target",
    # Passing & chance creation
    "Cmp": "passes_cmp",
    "Att": "passes_att",
    "TotDist": "pass_total_dist",
    "PrgDist": "pass_prg_dist",
    "xA": "xa",
    "KP": "key_passes",
    "1/3": "passes_final_third",
    "PPA": "passes_into_box",
    "CrsPA": "crosses_into_box",
    "PrgP": "progressive_passes",
    "SCA": "sca",
    "GCA": "gca",
    # Possession & progression
    "Touches": "touches",
    "Att 3rd_stats_possession": "touches_att_3rd",
    "Att Pen": "touches_att_pen",
    "Att_stats_possession": "dribbles_att",
    "Succ": "dribbles_succ",
    "Carries": "carries",
    "PrgC": "progressive_carries",
    "CPA": "carries_into_box",
    "PrgR": "progressive_receptions",
    "Mis": "miscontrols",
    "Dis": "dispossessed",
    # Defense & physical / discipline
    "Tkl": "tackles",
    "TklW": "tackles_won",
    "Def 3rd": "tackles_def_3rd",
    "Mid 3rd": "tackles_mid_3rd",
    "Att 3rd": "tackles_att_3rd",
    "Blocks_stats_defense": "blocks",
    "Int": "interceptions",
    "Clr": "clearances",
    "Err": "errors_leading_to_shot",
    "Recov": "ball_recoveries",
    "Won": "aerials_won",
    "Lost_stats_misc": "aerials_lost",
    "CrdY": "yellow_cards",
    "CrdR": "red_cards",
    "Fls": "fouls_committed",
    "Fld": "fouls_drawn",
    # Goalkeeping
    "GA": "gk_goals_against",
    "SoTA": "gk_shots_on_target_against",
    "Saves": "gk_saves",
    "CS": "gk_clean_sheets",
    "PSxG": "gk_psxg",
    "PSxG+/-": "gk_psxg_plus_minus",
}


def select_and_rename_columns(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Select scouting columns present in COLUMN_MAP and rename to snake_case."""
    missing = [col for col in COLUMN_MAP if col not in raw_df.columns]
    if missing:
        raise ValueError(f"Missing required raw columns: {missing[:5]}")
    return raw_df[list(COLUMN_MAP.keys())].rename(columns=COLUMN_MAP).copy()


def clean_identity_fields(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize text columns, nation codes, league names, and primary/secondary positions."""
    cleaned = df.copy()
    text_cols = ["player_name", "nation", "position_raw", "squad", "league"]
    for col in text_cols:
        cleaned[col] = cleaned[col].astype("string").str.strip()

    cleaned["nation"] = cleaned["nation"].str.split().str[-1]
    cleaned["league"] = cleaned["league"].str.split(n=1).str[-1]

    pos_split = cleaned["position_raw"].str.split(",", expand=True)
    cleaned["primary_pos"] = pos_split[0]
    cleaned["secondary_pos"] = (
        pos_split[1].fillna("None") if pos_split.shape[1] > 1 else "None"
    )
    return cleaned


def aggregate_mid_season_transfers(df: pd.DataFrame) -> pd.DataFrame:
    """Combine mid-season transfer rows for the same player (name + birth_year + nation)."""
    df_sorted = df.sort_values("minutes", ascending=False)

    id_cols = ["player_name", "birth_year", "nation"]
    meta_agg = {
        "squad": lambda s: " / ".join(s.dropna().unique()),
        "league": "first",
        "age": "max",
        "position_raw": "first",
        "primary_pos": "first",
        "secondary_pos": "first",
    }

    stat_cols = [c for c in df.columns if c not in id_cols and c not in meta_agg]
    agg_rules = {**meta_agg, **{c: "sum" for c in stat_cols}}

    aggregated = (
        df_sorted.groupby(id_cols, dropna=False, as_index=False).agg(agg_rules)
    )
    aggregated["nineties"] = (aggregated["minutes"] / 90).round(2)
    return aggregated


def split_outfield_and_goalkeepers(
    df_clean: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split cleaned dataset into outfield players and goalkeepers with clean IDs and types."""
    gk_only_cols = [c for c in df_clean.columns if c.startswith("gk_")]

    outfield_df = (
        df_clean[df_clean["primary_pos"] != "GK"]
        .drop(columns=gk_only_cols)
        .reset_index(drop=True)
        .copy()
    )
    gk_df = (
        df_clean[df_clean["primary_pos"] == "GK"]
        .reset_index(drop=True)
        .copy()
    )

    outfield_df.insert(0, "player_id", range(1, len(outfield_df) + 1))
    gk_df.insert(0, "player_id", range(1, len(gk_df) + 1))

    for table in (outfield_df, gk_df):
        for int_col in ("age", "birth_year", "minutes"):
            table[int_col] = table[int_col].astype("Int64")

    return outfield_df, gk_df


def validate_cleaned_tables(
    df_clean: pd.DataFrame, outfield_df: pd.DataFrame, gk_df: pd.DataFrame
) -> None:
    """Run domain and integrity assertions on cleaned scouting tables."""
    if len(outfield_df) + len(gk_df) != len(df_clean):
        raise ValueError("Row count mismatch after outfield/goalkeeper split.")
    if not set(outfield_df["primary_pos"].unique()).issubset({"DF", "MF", "FW"}):
        raise ValueError("Unexpected position found in outfield table.")
    if len(gk_df) > 0 and set(gk_df["primary_pos"].unique()) != {"GK"}:
        raise ValueError("Unexpected position found in goalkeeper table.")
    if outfield_df.duplicated(subset=["player_name", "birth_year", "nation"]).any():
        raise ValueError("Duplicate outfield players remain.")
    if gk_df.duplicated(subset=["player_name", "birth_year", "nation"]).any():
        raise ValueError("Duplicate goalkeepers remain.")
    if (outfield_df["minutes"] <= 0).any():
        raise ValueError("Found outfield player with <= 0 minutes.")
    if (outfield_df["shots"] < outfield_df["shots_on_target"]).any():
        raise ValueError("Shots on target exceed total shots.")
    if (outfield_df["passes_att"] < outfield_df["passes_cmp"]).any():
        raise ValueError("Passes completed exceed passes attempted.")


def run_cleaning_pipeline(
    raw_csv_path: str | Path, output_dir: str | Path
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Execute full Phase 2 cleaning pipeline and write processed CSVs."""
    raw_df = pd.read_csv(raw_csv_path)
    selected = select_and_rename_columns(raw_df)
    normalized = clean_identity_fields(selected)
    aggregated = aggregate_mid_season_transfers(normalized)
    outfield_df, gk_df = split_outfield_and_goalkeepers(aggregated)
    validate_cleaned_tables(aggregated, outfield_df, gk_df)

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    outfield_df.to_csv(out_path / "outfield_clean.csv", index=False)
    gk_df.to_csv(out_path / "goalkeepers_clean.csv", index=False)
    return outfield_df, gk_df

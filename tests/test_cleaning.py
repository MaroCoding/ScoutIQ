"""Unit tests for ScoutIQ Phase 2 data cleaning pipeline."""

import pandas as pd
import pytest

from src.cleaning import (
    COLUMN_MAP,
    aggregate_mid_season_transfers,
    clean_identity_fields,
    select_and_rename_columns,
    split_outfield_and_goalkeepers,
    validate_cleaned_tables,
)


def _make_raw_row(**overrides) -> dict:
    row = {raw_col: 0 for raw_col in COLUMN_MAP}
    row.update(
        {
            "Player": "Max Aarons",
            "Nation": "eng ENG",
            "Pos": "DF,MF",
            "Squad": "Bournemouth",
            "Comp": "eng Premier League",
            "Age": 24,
            "Born": 2000,
            "MP": 3,
            "Starts": 1,
            "Min": 90,
            "90s": 1.0,
            "Sh": 2,
            "SoT": 1,
            "Att": 50,
            "Cmp": 40,
            "Tkl": 4,
        }
    )
    row.update(overrides)
    return row


def test_clean_identity_fields_parses_nation_league_and_positions():
    raw_df = pd.DataFrame([_make_raw_row(Nation="es ESP", Comp="es La Liga", Pos="MF,FW")])
    df = clean_identity_fields(select_and_rename_columns(raw_df))

    assert df.loc[0, "nation"] == "ESP"
    assert df.loc[0, "league"] == "La Liga"
    assert df.loc[0, "primary_pos"] == "MF"
    assert df.loc[0, "secondary_pos"] == "FW"


def test_aggregate_mid_season_transfers_combines_same_player_only():
    raw_df = pd.DataFrame(
        [
            _make_raw_row(Player="Max Aarons", Born=2000, Nation="eng ENG", Squad="Bournemouth", Comp="eng Premier League", Min=86, Tkl=2),
            _make_raw_row(Player="Max Aarons", Born=2000, Nation="eng ENG", Squad="Valencia", Comp="es La Liga", Min=120, Tkl=4),
            # Different player sharing a name (different birth year)
            _make_raw_row(Player="Rodri", Born=1996, Nation="es ESP", Squad="Man City", Comp="eng Premier League", Min=90, Tkl=3),
            _make_raw_row(Player="Rodri", Born=2000, Nation="es ESP", Squad="Betis", Comp="es La Liga", Min=180, Tkl=5),
        ]
    )
    df = clean_identity_fields(select_and_rename_columns(raw_df))
    agg = aggregate_mid_season_transfers(df)

    assert len(agg) == 3
    aarons = agg[agg["player_name"] == "Max Aarons"].iloc[0]
    assert aarons["minutes"] == 206
    assert aarons["tackles"] == 6
    assert aarons["league"] == "La Liga"  # Club with most minutes
    assert "Valencia" in aarons["squad"] and "Bournemouth" in aarons["squad"]
    assert aarons["nineties"] == round(206 / 90, 2)


def test_split_outfield_and_goalkeepers_and_validation():
    raw_df = pd.DataFrame(
        [
            _make_raw_row(Player="Outfield Player", Pos="FW", Min=180),
            _make_raw_row(Player="Keeper One", Pos="GK", Min=270, Saves=8, GA=2),
        ]
    )
    df = aggregate_mid_season_transfers(
        clean_identity_fields(select_and_rename_columns(raw_df))
    )
    outfield_df, gk_df = split_outfield_and_goalkeepers(df)

    validate_cleaned_tables(df, outfield_df, gk_df)
    assert len(outfield_df) == 1
    assert len(gk_df) == 1
    assert not any(c.startswith("gk_") for c in outfield_df.columns)
    assert "gk_saves" in gk_df.columns


def test_validate_catches_impossible_shot_stats():
    raw_df = pd.DataFrame([_make_raw_row(Sh=1, SoT=5)])
    df = aggregate_mid_season_transfers(
        clean_identity_fields(select_and_rename_columns(raw_df))
    )
    outfield_df, gk_df = split_outfield_and_goalkeepers(df)

    with pytest.raises(ValueError, match="Shots on target"):
        validate_cleaned_tables(df, outfield_df, gk_df)

import os

from python.player_loader import STAT_COLUMNS, load_players_from_csv


def master_path():
    project_root = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
    return os.path.join(project_root, "Files", "Master.csv")


def test_master_csv_loads_all_stats_and_positions():
    players = load_players_from_csv(master_path())

    # Master.csv has 441 rows; 27 have NA salary and are intentionally skipped.
    assert len(players) == 414

    assert set(player.position for player in players) == {
        "PG", "SG", "SF", "PF", "C"
    }

    assert all(
        list(player.stats.keys()) == STAT_COLUMNS
        for player in players
    )


def test_master_player_has_position_team_stats_and_overall():
    players = load_players_from_csv(master_path())
    player = players[0]

    assert player.position
    assert player.nba_team
    assert len(player.stats) == 25
    assert "PTS" in player.stats
    assert "FG%" in player.stats
    assert 0 <= player.overall <= 100

"""Master.csv -> Player object conversion.

This module is intentionally separate from Flask so the data model can be tested
without starting the web application.
"""

from statistics import mean

from python.readSheet import readSheet
from python.teams import Player


# Every basketball statistic in Master.csv, in display order.
STAT_COLUMNS = [
    "G", "GS", "MP",
    "FG", "FGA", "FG%",
    "3P", "3PA", "3P%",
    "2P", "2PA", "2P%",
    "eFG%",
    "FT", "FTA", "FT%",
    "ORB", "DRB", "TRB",
    "AST", "STL", "BLK",
    "TOV", "PF", "PTS",
]

PERCENTAGE_STATS = {"FG%", "3P%", "2P%", "eFG%", "FT%"}

# Position changes the importance of categories, not the raw data itself.
# Each position's weights add to 1.00.
POSITION_WEIGHTS = {
    "PG": {
        "availability": 0.05,
        "scoring": 0.20,
        "shooting": 0.16,
        "rebounding": 0.06,
        "playmaking": 0.29,
        "defense": 0.10,
        "ball_security": 0.11,
        "discipline": 0.03,
    },
    "SG": {
        "availability": 0.05,
        "scoring": 0.27,
        "shooting": 0.22,
        "rebounding": 0.07,
        "playmaking": 0.16,
        "defense": 0.11,
        "ball_security": 0.09,
        "discipline": 0.03,
    },
    "SF": {
        "availability": 0.05,
        "scoring": 0.23,
        "shooting": 0.18,
        "rebounding": 0.16,
        "playmaking": 0.13,
        "defense": 0.16,
        "ball_security": 0.06,
        "discipline": 0.03,
    },
    "PF": {
        "availability": 0.05,
        "scoring": 0.19,
        "shooting": 0.13,
        "rebounding": 0.27,
        "playmaking": 0.08,
        "defense": 0.21,
        "ball_security": 0.04,
        "discipline": 0.03,
    },
    "C": {
        "availability": 0.05,
        "scoring": 0.17,
        "shooting": 0.10,
        "rebounding": 0.31,
        "playmaking": 0.05,
        "defense": 0.25,
        "ball_security": 0.04,
        "discipline": 0.03,
    },
}

DEFAULT_POSITION_WEIGHTS = {
    "availability": 0.05,
    "scoring": 0.22,
    "shooting": 0.16,
    "rebounding": 0.16,
    "playmaking": 0.13,
    "defense": 0.16,
    "ball_security": 0.09,
    "discipline": 0.03,
}


def parse_stat(value, stat_name):
    """Convert one Master.csv statistic to int/float/None."""
    text = "" if value is None else str(value).strip()

    if text == "" or text.upper() == "NA":
        return None

    if stat_name in PERCENTAGE_STATS:
        return float(text)

    return int(float(text))


def _safe_value(value, default=0.0):
    if value is None:
        return float(default)
    return float(value)


def _average(values):
    usable = [float(value) for value in values if value is not None]
    return mean(usable) if usable else 0.0


def build_player_features(player):
    """Use all 25 raw stats to build comparable performance categories."""
    games = _safe_value(player.get_stat("G"), 0)

    def per_game(stat_name):
        if games <= 0:
            return 0.0
        return _safe_value(player.get_stat(stat_name), 0) / games

    starts_rate = (
        _safe_value(player.get_stat("GS"), 0) / games
        if games > 0
        else 0.0
    )

    # G, GS, MP
    availability = _average([
        games,
        starts_rate * 82.0,
        per_game("MP"),
    ])

    # FG, FGA, 3P, 3PA, 2P, 2PA, FT, FTA, PTS
    scoring = _average([
        per_game("FG"),
        per_game("FGA"),
        per_game("3P"),
        per_game("3PA"),
        per_game("2P"),
        per_game("2PA"),
        per_game("FT"),
        per_game("FTA"),
        per_game("PTS"),
    ])

    # FG%, 3P%, 2P%, eFG%, FT%
    shooting = _average([
        None if player.get_stat("FG%") is None else player.get_stat("FG%") * 100,
        None if player.get_stat("3P%") is None else player.get_stat("3P%") * 100,
        None if player.get_stat("2P%") is None else player.get_stat("2P%") * 100,
        None if player.get_stat("eFG%") is None else player.get_stat("eFG%") * 100,
        None if player.get_stat("FT%") is None else player.get_stat("FT%") * 100,
    ])

    # ORB, DRB, TRB
    rebounding = _average([
        per_game("ORB"),
        per_game("DRB"),
        per_game("TRB"),
    ])

    # AST
    playmaking = per_game("AST")

    # STL, BLK
    defense = _average([
        per_game("STL"),
        per_game("BLK"),
    ])

    # TOV, PF: lower is better, so negatives are normalized as higher=better.
    ball_security = -per_game("TOV")
    discipline = -per_game("PF")

    return {
        "availability": availability,
        "scoring": scoring,
        "shooting": shooting,
        "rebounding": rebounding,
        "playmaking": playmaking,
        "defense": defense,
        "ball_security": ball_security,
        "discipline": discipline,
    }


def calculate_player_overalls(loaded_players):
    """Calculate a position-aware composite rating for every player."""
    if not loaded_players:
        return

    feature_rows = {
        player.number: build_player_features(player)
        for player in loaded_players
    }

    categories = list(DEFAULT_POSITION_WEIGHTS.keys())
    category_bounds = {}

    for category in categories:
        values = [
            feature_rows[player.number][category]
            for player in loaded_players
        ]
        category_bounds[category] = (min(values), max(values))

    for player in loaded_players:
        normalized = {}

        for category in categories:
            value = feature_rows[player.number][category]
            low, high = category_bounds[category]

            if high == low:
                normalized[category] = 50.0
            else:
                normalized[category] = (
                    (value - low) / (high - low)
                ) * 100.0

        weights = POSITION_WEIGHTS.get(
            player.position,
            DEFAULT_POSITION_WEIGHTS,
        )

        player.category_scores = normalized
        player.overall = round(
            sum(
                normalized[category] * weights[category]
                for category in categories
            ),
            2,
        )


def load_players_from_csv(file_path):
    """Read Master.csv into Player objects using readSheet.getData()."""
    sheet = readSheet(file_path)
    rows = sheet.getData()

    if not rows:
        raise ValueError("The CSV does not contain any data")

    headers = [header.strip() for header in rows[0]]

    required = {"ID", "Player", "Team", "Pos", "Salary"}
    required.update(STAT_COLUMNS)

    missing = required - set(headers)

    if missing:
        raise ValueError(
            "CSV is missing required columns: "
            + ", ".join(sorted(missing))
        )

    loaded_players = []

    for values in rows[1:]:
        if not values:
            continue

        row = dict(zip(headers, values))

        try:
            number = int(row["ID"])
            name = row["Player"].strip()
            nba_team = row["Team"].strip()
            position = row["Pos"].strip().upper()
            salary_text = row["Salary"].strip()

            # Salary is required for the budget system. Master.csv contains 27
            # rows with NA salary, so those rows are intentionally unavailable.
            if salary_text == "" or salary_text.upper() == "NA":
                continue

            price = float(salary_text) / 1_000_000

            stats = {
                stat_name: parse_stat(row.get(stat_name), stat_name)
                for stat_name in STAT_COLUMNS
            }

        except (ValueError, TypeError, KeyError) as error:
            raise ValueError(
                f"Invalid player data for ID {row.get('ID', '?')}"
            ) from error

        loaded_players.append(
            Player(
                name=name,
                number=number,
                price=price,
                nba_team=nba_team,
                position=position,
                stats=stats,
            )
        )

    if not loaded_players:
        raise ValueError("The CSV does not contain any usable players")

    calculate_player_overalls(loaded_players)
    return loaded_players
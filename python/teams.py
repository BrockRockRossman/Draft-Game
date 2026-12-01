BUDGET_CAP = 1000  # number: the most money a team can ever have


# class (blueprint) for one team. every Team(...) made from it is an object
class Team:
    def __init__(self, name, logo, budget,):
        self.name = name      # text
        self.logo = logo      # text
        self.budget = budget  # number
        self.roster = []      # list of Player objects this team has picked


class Player:
    """One player loaded from Master.csv.

    The CSV contains many statistics, so they are stored in a dictionary instead
    of creating 25 separate attributes. Position and original NBA team are kept
    as named attributes because they describe the player rather than a statistic.
    """

    def __init__(
        self,
        name,
        number,
        price,
        nba_team="",
        position="",
        stats=None,
    ):
        self.name = name
        self.number = number
        self.price = price

        # Information from Master.csv.
        self.nba_team = nba_team
        self.position = position
        self.stats = stats or {}

        # Draft Day team that selected this player. None means still available.
        self.team = None

        # Filled after all players are loaded and compared with the data set.
        self.overall = 0.0
        self.category_scores = {}

    def get_stat(self, stat_name, default=None):
        """Return one raw statistic from the stats dictionary."""
        return self.stats.get(stat_name, default)

    def per_game(self, stat_name):
        """Return a counting statistic per game.

        Percentage statistics should be read directly with get_stat().
        """
        games = self.get_stat("G", 0) or 0
        value = self.get_stat(stat_name, 0) or 0

        if games <= 0:
            return 0.0

        return float(value) / float(games)

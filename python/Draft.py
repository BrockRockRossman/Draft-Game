from python.teams import Team, Player, BUDGET_CAP



# class (blueprint) for the draft. Draft(...) makes one draft object that remembers everything
class Draft:


    def __init__(self, teams, players, rounds=10):
        check_ready(teams)  # need at least 3 teams
        self.teams = teams                           # LIST of Team objects
        self.available = players                     # LIST of Player objects nobody has picked yet
        self.turn_order = draft_order(teams, rounds)  # LIST of Team objects: whose turn each spot is
        self.picked_players = []   # LIST of Player objects, in the order they were picked
        self.pick_results = []  #for every completed turn instead of just draft players
        self.active = True
        self.results = None

        # finds the Team object whose turn it is
    def current_team(self):
        turns_done = len(self.pick_results)
        total_turns = len(self.turn_order)

        if turns_done >= total_turns:
            raise ValueError("The draft is over")

        return self.turn_order[turns_done]

    # picks a player by their number for the team whose turn it is
    def pick_player(self, number):
        #if the game ends, nobody can draft
        if not self.active:
            raise ValueError("The draft has ended")
        # look through the available list for the player with that number
        player = None
        for p in self.available:  # p = each Player object still available
            if p.number == number:
                player = p
                break

        if player is None:
            raise ValueError("That player is already picked or doesn't exist")

        team = self.current_team()  # Team object whose turn it is
        if player.price > team.budget:
            raise ValueError("Not enough budget")

        team.budget = team.budget - player.price
        team.roster.append(player)         # adds the player to the team's roster list
        player.team = team                 # the player remembers which team picked them
        self.available.remove(player)      # takes the player out of the available list
        self.picked_players.append(player)  # adds the player to the picked list (used for undo)
        # Marks this turn as completed
        self.pick_results.append(player)
        return player

    # undoes the last pick: player goes back and the team gets its money back
    def undo_pick(self):
        if not self.active:
            raise ValueError("The draft has ended")
        if not self.pick_results:
            raise ValueError("There's nothing to undo")

        result = self.pick_results.pop() # takes the last Player object off the picked list
        if result is None:
            return
        player = result
        team = player.team                  # the Team object that picked them

        team.budget = team.budget + player.price
        team.roster.remove(player)          # takes the player off the roster list
        player.team = None                  # the player isn't on a team anymore
        self.available.append(player)     # puts the player back in the available list

        # the picked list got smaller, so it goes back to that team's turn
        # Ends the current draft without deleting the results.
        if self.picked_players and self.picked_players[-1] is player:
            self.picked_players.pop()
        else:
            self.picked_players.remove(player)

        return player

        # moves to the next draft turn without selecting a player

    def next_pick(self):
        if not self.active:
            raise ValueError("The draft has ended")

        if len(self.pick_results) >= len(self.turn_order):
            raise ValueError("The draft is already complete")

        skipped_team = self.current_team()

        # None marks a completed turn with no drafted player.
        self.pick_results.append(None)

        return skipped_team


    # Calculates one player's overall score using Stat1-Stat4.
    def player_overall(self, player):
        return float(getattr(player, "overall", 0))

    # Calculates and ranks the final team results.
    def calculate_results(self):

        results = []
        for team in self.teams:

            player_results = []

            for player in team.roster:
                overall = self.player_overall(player)

                player_results.append({
                    "player": player,
                    "overall": overall
                })

            # Average score of all players on this team.
            if player_results:
                team_overall = sum(
                    item["overall"]
                    for item in player_results
                ) / len(player_results)

            else:
                team_overall = 0
            results.append({
                "team": team,
                "overall": team_overall,
                "budget": team.budget,
                "players": player_results
            })
        # Highest overall score wins.
        # If two teams have the same overall score,
        # remaining budget becomes the tie breaker.
        results.sort(
            key=lambda result: (
                result["overall"],
                result["budget"]
            ),
            reverse=True
        )
        # Give each team a rank.
        for index, result in enumerate(
                results,
                start=1
        ):
            result["rank"] = index
        return results

    def end_draft(self):
        self.active = False
        self.results = self.calculate_results()
        return self.results

    # one team sends money to another (giver and receiver are Team objects)
    def trade_money(self, giver, receiver, amount):
        if not self.active:
            raise ValueError("The draft has ended")
        if giver == receiver:
            raise ValueError("A team cannot trade with itself")
        if amount <= 0:
            raise ValueError("Amount must be above 0")
        if amount > giver.budget:
            raise ValueError("Not enough budget")
        new_budget = receiver.budget + amount  # NUMBER: what the receiver would have after
        if new_budget > BUDGET_CAP:
            raise ValueError("That would put the team over the cap")
        giver.budget = giver.budget - amount
        receiver.budget = receiver.budget + amount

        # trades a turn in the turn order, not a player
        # spot is a NUMBER for a place in the turn order (starts at 0), giver and receiver are Team objects

    def trade_pick(self, spot, giver, receiver):
        if not self.active:
            raise ValueError("The draft has ended")
        if giver == receiver:
            raise ValueError("A team cannot trade with itself")
        # Make sure the spot actually exists
        if spot < 0 or spot >= len(self.turn_order):
            raise ValueError("Invalid draft pick")

        turns_done = len(self.pick_results)  # NUMBER: how many drafted players tell us how many drafts turns happened (unless we use a next.pick method)
        # Picks before the current position already happened.
        if spot < turns_done:
            raise ValueError("That pick already happened")
        owner = self.turn_order[spot]  # Team object that owns that spot right now
        if owner != giver:
            raise ValueError("That team doesn't own that pick")
        self.turn_order[spot] = receiver  # puts the receiver in that spot

    # two teams swap picks, so both keep the same number of picks
    def swap_picks(self, my_spot, their_spot):
        if my_spot < len(self.pick_results) or their_spot < len(self.pick_results):
            raise ValueError("That pick already happened")

        me = self.turn_order[my_spot]
        them = self.turn_order[their_spot]

        self.turn_order[my_spot] = them
        self.turn_order[their_spot] = me

# adds a team to the teams list if it follows the rules
# teams is a list of Team objects, made outside this file with teams = [] (see test_draft.py)
def add_team(teams, name, logo, budget):
    if len(teams) >= 5:
        raise ValueError("You can't have more than 5 teams")
    for team in teams:  # team = each Team object already in the list
        if team.name.lower() == name.lower():
            raise ValueError("That team name is already used")
    if budget <= 0:
        raise ValueError("Budget must be above 0")
    if budget > BUDGET_CAP:
        raise ValueError("Budget can't be more than the cap")
    new_team = Team(name, logo, budget)  # makes a new Team object
    teams.append(new_team)               # adds it to the end of the teams list
    return new_team


# checks there are enough teams to start (app.py calls this when "Start draft" is clicked)
def check_ready(teams):
    if len(teams) < 3:
        raise ValueError("You need at least 3 teams to start")

# makes the snake order: a list of Team objects, one for every turn
# like [Bears, Lions, Packers, Packers, Lions, Bears, Bears, ...]
def draft_order(teams, rounds=10):
    forward = teams                   # list: [Bears, Lions, Packers]
    backward = list(reversed(teams))  # list: [Packers, Lions, Bears]

    turn_order = []  # list, starts empty and gets one round added each loop
    for r in range(rounds):  # r is the round number: 0, 1, 2 ... 9
        if r % 2 == 0:
            turn_order = turn_order + forward    # even rounds (0, 2, 4...)
        else:
            turn_order = turn_order + backward   # odd rounds (1, 3, 5...)
    return turn_order


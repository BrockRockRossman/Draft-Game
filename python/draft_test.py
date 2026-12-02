import pytest

from python.Draft import Draft, add_team, draft_order
from python.teams import BUDGET_CAP, Player


def make_draft():
    teams = []
    add_team(teams, "Bears", "bears.png", 100)
    add_team(teams, "Lions", "lions.png", 100)
    add_team(teams, "Packers", "packers.png", 100)

    players = [
        Player("Player One", 15, 40, position="PG", stats={"G": 82}),
        Player("Player Two", 17, 35, position="SG", stats={"G": 82}),
        Player("Player Three", 9, 30, position="C", stats={"G": 82}),
    ]

    return Draft(teams, players, rounds=2)


def test_snake_order():
    teams = []
    add_team(teams, "Bears", "x", 100)
    add_team(teams, "Lions", "x", 100)
    add_team(teams, "Packers", "x", 100)

    names = [team.name for team in draft_order(teams, 2)]

    assert names == [
        "Bears", "Lions", "Packers",
        "Packers", "Lions", "Bears",
    ]


def test_budget_cap_on_new_team():
    teams = []
    add_team(teams, "Bears", "x", BUDGET_CAP)

    with pytest.raises(ValueError):
        add_team(teams, "Lions", "x", BUDGET_CAP + 1)


def test_pick_player():
    draft = make_draft()
    bears = draft.teams[0]

    assert draft.pick_player(15).name == "Player One"
    assert bears.budget == 60
    assert draft.current_team().name == "Lions"

    with pytest.raises(ValueError):
        draft.pick_player(15)


def test_next_pick_advances_without_drafting_player():
    draft = make_draft()

    skipped = draft.next_pick()

    assert skipped.name == "Bears"
    assert draft.pick_results == [None]
    assert draft.picked_players == []
    assert draft.current_team().name == "Lions"


def test_undo_player_pick():
    draft = make_draft()
    bears = draft.teams[0]

    draft.pick_player(15)
    draft.undo_pick()

    assert bears.budget == 100
    assert bears.roster == []
    assert draft.current_team().name == "Bears"


def test_undo_skipped_turn():
    draft = make_draft()

    draft.next_pick()
    draft.undo_pick()

    assert draft.pick_results == []
    assert draft.current_team().name == "Bears"


def test_trade_money():
    draft = make_draft()
    bears, lions, packers = draft.teams

    draft.trade_money(bears, lions, 30)

    assert bears.budget == 70
    assert lions.budget == 130

    lions.budget = BUDGET_CAP - 10

    with pytest.raises(ValueError):
        draft.trade_money(packers, lions, 20)


def test_trade_pick_after_skip_uses_completed_turns():
    draft = make_draft()
    bears, lions, packers = draft.teams

    # Skip Bears' first turn, so pick #1 has already happened.
    draft.next_pick()

    with pytest.raises(ValueError):
        draft.trade_pick(0, bears, lions)

    # Lions still owns pick #2 and can trade that future pick.
    draft.trade_pick(1, lions, packers)
    assert draft.current_team().name == "Packers"
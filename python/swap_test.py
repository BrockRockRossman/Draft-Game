import pytest
from python.teams import Player
from python.Draft import Draft, add_team

def make_draft():
    teams = []
    add_team(teams, "Bears", "bears.png", 100)
    add_team(teams, "Lions", "lions.png", 100)
    add_team(teams, "Packers", "packers.png", 100)
    players = [Player(f"Player {i}", i, 1) for i in range(30)]
    return Draft(teams, players)

def test_swap_picks():
    draft = make_draft()
    lions = draft.teams[1]
    packers = draft.teams[2]
    draft.swap_picks(13, 2)
    assert draft.turn_order[2] == lions
    assert draft.turn_order[13] == packers

def test_swap_keeps_picks_even():
    draft = make_draft()
    draft.swap_picks(13, 2)
    for team in draft.teams:
        assert draft.turn_order.count(team) == 10

def test_cant_swap_finished_pick():
    draft = make_draft()
    draft.next_pick()
    with pytest.raises(ValueError):
        draft.swap_picks(13, 0)

def test_rest_of_order_unchanged():
    draft = make_draft()
    before = list(draft.turn_order)
    draft.swap_picks(13, 2)
    for spot in range(len(before)):
        if spot not in (2, 13):
            assert draft.turn_order[spot] == before[spot]

def test_draft_follows_new_order():
    draft = make_draft()
    lions = draft.teams[1]
    draft.swap_picks(13, 2)
    draft.next_pick()
    draft.next_pick()
    assert draft.current_team() == lions
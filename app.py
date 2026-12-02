# Header: This is the code for the flask for the webapplication. This integrates the functionality of our code with the
# html code

import os
from flask import Flask, jsonify, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename
from uuid import uuid4
from python.Draft import Draft, add_team, check_ready, draft_order
from python.player_loader import load_players_from_csv, STAT_COLUMNS


# Variable and class setup
app = Flask(__name__)

# Setup Variables
teams = []                    # Team objects created on createTeams.html
players = []                  # Player objects loaded from the uploaded CSV
mainDraft = None              # Draft object after the game is started
uploaded_filename = None      # Name shown on the welcome page after upload
ROUNDS = 10                   # The project uses a 10-round draft
ALLOWED_EXTENSIONS = {"csv"}  # Only CSV uploads are accepted
# Image formats allowed for team logos.
ALLOWED_LOGO_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp"
}

# Folder where uploaded team logos are saved.
LOGO_UPLOAD_FOLDER = os.path.join(
    app.root_path,
    "static",
    "teamLogos"
)

# Create the folder automatically if it does not exist.
os.makedirs(
    LOGO_UPLOAD_FOLDER,
    exist_ok=True
)
#file cvs readers method
def find_team(team_name):
    """
    Finds and returns a Team object
    using its name.
    """
    for team in teams:

        if team.name == team_name:
            return team
    raise ValueError(
        "Team could not be found"
    )

def allowed_file(filename):
    """Return True only when the uploaded file has an allowed extension"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
def allowed_logo_file(filename):
    """
    Return True if the uploaded team logo
    uses an allowed image extension.
    """

    return (
        "." in filename
        and
        filename.rsplit(".", 1)[1].lower()
        in ALLOWED_LOGO_EXTENSIONS
    )
#Build the rows/cells that draftBoard.html displays
def board_rows():
    # With no teams, nothing to display.
    if not teams:
        return []

    # Before the draft starts, show the planned snake order.
    if mainDraft is None:
        turn_order = draft_order(teams, ROUNDS)
        results = []
        active_index = None

    # Once the draft starts, uses the real draft order.
    else:
        turn_order = mainDraft.turn_order
        results = mainDraft.pick_results

        # The next index after the completed picks is the active square

        # Do not show an active cell after End Draft.
        if mainDraft.active and len(results) < len(turn_order):
            active_index = len(results)
        else:
            active_index = None

    rows = []

    rounds_to_show = (
        len(turn_order) // len(teams)
        if teams
        else 0
    )

    # Create one board row for each draft round.
    for round_index in range(rounds_to_show):

        cells = []

        # Each team gets one turn/cell in each round.
        for turn_index in range(len(teams)):

            # Convert round + turn into the overall draft-pick index.
            overall_index = round_index * len(teams) + turn_index

            # The team for this cell comes from the Python snake turn order.
            team = turn_order[overall_index]

            # A cell has no player until that overall pick has happened.
            player = None
            skipped = False

            if overall_index < len(results):
                result = results[overall_index]
                if result is None:
                    skipped = True
                else:
                    player = result

            cells.append({
                "team": team,
                "player": player,
                "skipped": skipped,
                "overall_index": overall_index,
                "active": overall_index == active_index,
            })

        rows.append({
            "round_number": round_index + 1,
            "cells": cells,
        })

    return rows

def get_draft_state():
    """Return the state shared by dashboard, Draft Board and live JSON."""
    if mainDraft is None:
        return {
            "current_team": None,
            "current_pick": 1,
            "round_number": 1,
            "picks_done": 0,
            "total_picks": len(teams) * ROUNDS,
            "draft_complete": False,
            "draft_active": False,
        }

    turns_done = len(mainDraft.pick_results)
    total_picks = len(mainDraft.turn_order)

    all_turns_done = turns_done >= total_picks
    draft_complete = all_turns_done or not mainDraft.active

    if draft_complete:
        current_team = None
        current_pick = min(turns_done + 1, total_picks) if total_picks else 0

        if teams:
            round_number = min(
                (turns_done // len(teams)) + 1,
                ROUNDS,
            )
        else:
            round_number = 1
    else:
        current_team = mainDraft.current_team()
        current_pick = turns_done + 1
        round_number = (turns_done // len(teams)) + 1

    return {
        "current_team": current_team,
        "current_pick": current_pick,
        "round_number": round_number,
        "picks_done": turns_done,
        "total_picks": total_picks,
        "draft_complete": draft_complete,
        "draft_active": mainDraft.active,
    }


# WELCOME / SETUP

#Display the welcome/setup page.
@app.route("/")
def welcome():
    return render_template(
        "welcome.html",
        upload_success=request.args.get("upload_success") == "1",
        upload_error=request.args.get("upload_error"),
        uploaded_filename=uploaded_filename,
    )

#Receive the CSV submitted by the form on welcome.html.
@app.route("/upload-file", methods=["POST"])
def upload_file():

    global players, uploaded_filename

    uploaded_file = request.files.get(
        "player_data"
    )

    if (
        uploaded_file is None
        or uploaded_file.filename == ""
    ):
        return redirect(
            url_for(
                "welcome",
                upload_error=
                "Please choose a CSV file first."
            )
        )

    if not allowed_file(
        uploaded_file.filename
    ):
        return redirect(
            url_for(
                "welcome",
                upload_error=
                "Only .csv files are accepted."
            )
        )

    filename = secure_filename(
        uploaded_file.filename
    )

    files_folder = os.path.join(
        app.root_path,
        "Files"
    )

    os.makedirs(
        files_folder,
        exist_ok=True
    )

    file_path = os.path.join(
        files_folder,
        filename
    )

    # Save uploaded CSV
    uploaded_file.save(
        file_path
    )

    try:

        # This now eventually calls:
        # readSheet.getData()
        players = load_players_from_csv(
            file_path
        )

    except (ValueError, TypeError) as error:

        return redirect(
            url_for(
                "welcome",
                upload_error=str(error)
            )
        )

    uploaded_filename = filename

    return redirect(
        url_for(
            "welcome",
            upload_success="1"
        )
    )

#Display the page where the admin creates 3-5 teams.
@app.route("/create-teams")
def create_teams_page():
    return render_template(
        "createTeams.html",
        teams=teams,
        error=request.args.get("error"),
        uploaded_filename=uploaded_filename,
    )

#Receive one team from the Create Teams form and add it with add_team().
@app.route("/add-team", methods=["POST"])
def create_team():

    name = request.form.get(
        "team_name",
        ""
    ).strip()

    budget_text = request.form.get(
        "budget",
        ""
    ).strip()

    # Get the uploaded logo from the form.
    logo_file = request.files.get(
        "team_logo"
    )

    try:

        if not name:
            raise ValueError(
                "Team name is required"
            )

        budget = float(
            budget_text
        )

        # Default is no logo.
        logo = ""


        # If the user selected a logo...
        if (
            logo_file
            and
            logo_file.filename
        ):

            if not allowed_logo_file(
                logo_file.filename
            ):
                raise ValueError(
                    "Logo must be PNG, JPG, JPEG, or WEBP"
                )


            # Clean the original filename.
            original_name = secure_filename(
                logo_file.filename
            )


            # Create a unique filename so two teams
            # cannot accidentally overwrite each
            # other's logo.
            unique_name = (
                f"{uuid4().hex}_"
                f"{original_name}"
            )


            # Full computer path used to save the file.
            save_path = os.path.join(
                LOGO_UPLOAD_FOLDER,
                unique_name
            )


            logo_file.save(
                save_path
            )


            # This is the path Flask/Jinja will use.
            logo = (
                f"teamLogos/"
                f"{unique_name}"
            )


        # Create the team normally.
        add_team(
            teams,
            name,
            logo,
            budget
        )


    except (
        ValueError,
        TypeError
    ) as error:

        return redirect(
            url_for(
                "create_teams_page",
                error=str(error)
            )
        )


    return redirect(
        url_for(
            "create_teams_page"
        )
    )

#Validate setup and create the single Draft object used by the game.
@app.route("/start-draft", methods=["POST"])
def start_draft():
    global mainDraft

    try:
        # Reuse the team's Python validation: at least 3 teams are required.
        check_ready(teams)

        # The game cannot start without player data from the CSV upload.
        if not players:
            raise ValueError("Upload a valid player CSV before starting the draft")

        mainDraft = Draft(teams, list(players), ROUNDS)

    except ValueError as error:
        return redirect(url_for("create_teams_page", error=str(error)))

    return redirect(
        url_for(
            "dashboard",
            reset_timer=1
        )
    )


# MAIN APPLICATION PAGES

#Render the main dashboard using the current Python draft state.
@app.route("/dashboard")
def dashboard():

    # get_draft_state() centralizes values shared by dashboard and draft board.
    state = get_draft_state()

    available_players = (
        mainDraft.available
        if mainDraft is not None
        else players
    )

    return render_template(
        "mainScreen.html",
        teams=teams,
        players=available_players,
        stat_columns=STAT_COLUMNS,
        current_team=state["current_team"],
        current_pick=state["current_pick"],
        round_number=state["round_number"],
        picks_done=state["picks_done"],
        total_picks=state["total_picks"],
        draft_complete=state["draft_complete"],
        draft_active=state["draft_active"],
        draft_started=mainDraft is not None,
        revealed=request.args.get("revealed"),
        error=request.args.get("error"),
    )


#Display each team's current budget and drafted roster.
@app.route("/teams")
def teams_page():
    return render_template("teams.html", teams=teams)

#Display only players that are still available to draft.
@app.route("/players")
def players_page():
    available = mainDraft.available if mainDraft is not None else players
    return render_template("availablePlayers.html", players=available,stat_columns=STAT_COLUMNS)

#Render the visual draft board from the same draft state as dashboard.
@app.route("/draft-board")
def draft_board():

    state = get_draft_state()

    return render_template(
        "draftBoard.html",
        teams=teams,
        board_rows=board_rows(),
        current_team=state["current_team"],
        current_pick=state["current_pick"],
        round_number=state["round_number"],
        picks_done=state["picks_done"],
        total_picks=state["total_picks"],
        draft_complete=state["draft_complete"],
        draft_active=state["draft_active"],
        rounds=ROUNDS,
    )
@app.route("/trades")
def trades_page():
    if mainDraft is None:
        return redirect(url_for("dashboard"))

    if not mainDraft.active:
        return redirect(url_for("results_page"))

    turns_done = len(mainDraft.pick_results)
    future_picks = []

    for spot in range(turns_done, len(mainDraft.turn_order)):
        future_picks.append({
            "number": spot + 1,
            "team": mainDraft.turn_order[spot],
        })

    return render_template(
        "trades.html",
        teams=teams,
        future_picks=future_picks,
        error=request.args.get("error"),
        success=request.args.get("success"),
    )


@app.route("/results")
def results_page():
    if mainDraft is None:
        return redirect(url_for("welcome"))

    if mainDraft.active:
        return redirect(
            url_for(
                "dashboard",
                error="Results are available after the draft ends.",
            )
        )

    return render_template(
        "results.html",
        results=mainDraft.results,
        stat_columns=STAT_COLUMNS,
    )

# DRAFT ACTIONS

@app.route("/draft", methods=["POST"])
def draft_pick():
#Draft the player ID submitted from the dashboard form
# Do not allow a player pick until start_draft() created the Draft object.
    if mainDraft is None:
        return redirect(url_for("dashboard"))

    player_num = request.form.get(
        "player_num",
        ""
    ).strip()

    try:
        player = mainDraft.pick_player(
            int(player_num)
        )

    except (ValueError, TypeError) as error:
        return redirect(
            url_for(
                "dashboard",
                error=str(error)
            )
        )
#Reset_timer=1 is read by static/script.js. It tells JavaScript that a
#successful pick happened and the next team should reset the timer
    return redirect(
        url_for(
            "dashboard",
            revealed=player.name,
            reset_timer=1
        )
    )

@app.route("/next-pick", methods=["POST"])
def next_pick():
    if mainDraft is None:
        return redirect(url_for("dashboard"))

    try:
        mainDraft.next_pick()

    except ValueError as error:
        return redirect(url_for("dashboard", error=str(error)))

    return redirect(url_for("dashboard", reset_timer=1))

#Undo the most recent successful player pick.
@app.route("/undo", methods=["POST"])
def undo():
    if mainDraft is not None:
        try:
            # Draft.undo_pick() restores the player's team budget, roster,
            # availability, and team assignment in one Python method.
            mainDraft.undo_pick()

        except ValueError as error:
            return redirect(url_for("dashboard", error=str(error)))

    return redirect(url_for("dashboard", reset_timer=1))

@app.route("/end-draft", methods=["POST"])
def end_draft():

    if mainDraft is None:
        return redirect(
            url_for("dashboard")
        )
    # Calls the Python method in Draft.py.
    mainDraft.end_draft()

    # Go to final rankings.
    return redirect(
        url_for(
            "results_page",
            clear_timer=1
        )
    )
@app.route("/new-game",  methods=["POST"])
def new_game():
    global mainDraft
    global uploaded_filename
    # Clear previous game's data.
    teams.clear()
    players.clear()
    mainDraft = None
    uploaded_filename = None
    return redirect(
        url_for(
            "welcome",
            clear_timer=1
        )
    )

@app.route("/trade-money", methods=["POST"])
def trade_money():
    if mainDraft is None:
        return redirect(url_for("dashboard"))

    try:
        giver = find_team(request.form.get("giver"))
        receiver = find_team(request.form.get("receiver"))
        amount = float(request.form.get("amount"))

        mainDraft.trade_money(giver, receiver, amount)

    except (ValueError, TypeError) as error:
        return redirect(url_for("trades_page", error=str(error)))

    return redirect(
        url_for("trades_page", success="Budget trade completed.")
    )


@app.route("/trade-pick", methods=["POST"])
def trade_pick():
    if mainDraft is None:
        return redirect(url_for("dashboard"))

    try:
        giver = find_team(request.form.get("giver"))
        receiver = find_team(request.form.get("receiver"))
        pick_number = int(request.form.get("pick_number"))

        # Human pick #1 corresponds to Python list index 0.
        spot = pick_number - 1
        mainDraft.trade_pick(spot, giver, receiver)

    except (ValueError, TypeError) as error:
        return redirect(url_for("trades_page", error=str(error)))

    return redirect(
        url_for("trades_page", success="Draft pick traded successfully.")
    )

@app.route("/draft-state")
def draft_state_api():
    state = get_draft_state()
    cells = []

    for row in board_rows():
        for cell in row["cells"]:
            cells.append({
                "index": cell["overall_index"],
                "team": cell["team"].name,
                "budget": cell["team"].budget,
                "player": (
                    cell["player"].name
                    if cell["player"]
                    else None
                ),
                "skipped": cell["skipped"],
                "active": cell["active"],
            })

    return jsonify({
        "current_team": (
            state["current_team"].name
            if state["current_team"]
            else None
        ),
        "current_pick": state["current_pick"],
        "round_number": state["round_number"],
        "picks_done": state["picks_done"],
        "total_picks": state["total_picks"],
        "draft_complete": state["draft_complete"],
        "draft_active": state["draft_active"],
        "available_count": (
            len(mainDraft.available)
            if mainDraft is not None
            else len(players)
        ),
        "current_budget": (
            state["current_team"].budget
            if state["current_team"] is not None
            else None
        ),
        "cells": cells,
    })

if __name__ == "__main__":
    app.run(debug=True)

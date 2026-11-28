// ======================================================
// DRAFT DAY - SHARED JAVASCRIPT
//
// Used by:
// - welcome.html
// - mainScreen.html
// - draftBoard.html
//
// Main responsibilities:
// 1. Show selected CSV filename
// 2. Control shared draft timer
// 3. Update dashboard live
// 4. Update Draft Board live
// ======================================================



// ======================================================
// TIMER SETTINGS
// ======================================================

// Each team gets 90 seconds.
const TIMER_LENGTH = 90;


// Dashboard timer:
// <div id="timer">
const dashboardTimer =
    document.getElementById("timer");


// Draft Board timer:
// <div id="draftBoardTimer">
const boardTimer =
    document.getElementById("draftBoardTimer");

//Clear timer when Draft ends
const pageParams =
    new URLSearchParams(
        window.location.search
    );

if (
    pageParams.get("clear_timer") === "1"
) {

    localStorage.removeItem(
        "draftTimerRemaining"
    );

    localStorage.removeItem(
        "draftTimerRunning"
    );

    localStorage.removeItem(
        "draftTimerEnd"
    );

    // Remove clear_timer from the URL so refreshing
    // the Results page does not repeat the action.
    pageParams.delete(
        "clear_timer"
    );


    const cleanUrl =
        window.location.pathname
        +
        (
            pageParams.toString()
                ? "?" + pageParams.toString()
                : ""
        );


    window.history.replaceState(
        {},
        "",
        cleanUrl
    );
}

// Dashboard timer buttons
const pauseButton =
    document.getElementById("pauseButton");

const resetButton =
    document.getElementById("resetButton");



// ======================================================
// TIMER INITIALIZATION
//
// localStorage allows the timer to continue when moving
// between mainScreen.html and draftBoard.html.
// ======================================================

const hasDraftTimer =
    dashboardTimer || boardTimer;


if (
    hasDraftTimer &&
    localStorage.getItem(
        "draftTimerRemaining"
    ) === null
) {

    localStorage.setItem(
        "draftTimerRemaining",
        TIMER_LENGTH
    );

    localStorage.setItem(
        "draftTimerRunning",
        "true"
    );

    localStorage.setItem(
        "draftTimerEnd",
        Date.now() +
        TIMER_LENGTH * 1000
    );
}



// ======================================================
// GET REMAINING TIMER VALUE
// ======================================================

function getRemainingTime() {

    const running =
        localStorage.getItem(
            "draftTimerRunning"
        ) === "true";


    // If paused, use the stored remaining time.
    if (!running) {

        return Number(
            localStorage.getItem(
                "draftTimerRemaining"
            ) || TIMER_LENGTH
        );
    }


    // If running, calculate how many seconds remain
    // from the stored ending time.
    const endTime =
        Number(
            localStorage.getItem(
                "draftTimerEnd"
            )
        );


    const remaining =
        Math.ceil(
            (
                endTime -
                Date.now()
            ) / 1000
        );


    return Math.max(
        0,
        remaining
    );
}



// ======================================================
// DISPLAY TIMER
//
// Updates whichever timer exists on the current page.
// ======================================================

function displayTimer() {

    const remaining =
        getRemainingTime();


    const minutes =
        Math.floor(
            remaining / 60
        );


    const seconds =
        remaining % 60;


    const formattedTime =
        String(minutes).padStart(
            2,
            "0"
        )
        +
        ":"
        +
        String(seconds).padStart(
            2,
            "0"
        );


    // Dashboard timer
    if (dashboardTimer) {

        dashboardTimer.textContent =
            formattedTime;
    }


    // Draft Board timer
    if (boardTimer) {

        boardTimer.textContent =
            formattedTime;
    }


    // Remember current remaining time.
    localStorage.setItem(
        "draftTimerRemaining",
        remaining
    );


    // Stop timer when it reaches zero.
    if (remaining <= 0) {

        localStorage.setItem(
            "draftTimerRunning",
            "false"
        );

        updatePauseButton();
    }
}



// ======================================================
// UPDATE PAUSE BUTTON
// ======================================================

function updatePauseButton() {

    // Draft Board does not have a Pause button,
    // so do nothing if the element does not exist.
    if (!pauseButton) {
        return;
    }


    const running =
        localStorage.getItem(
            "draftTimerRunning"
        ) === "true";


    pauseButton.textContent =
        running
            ? "Pause Timer"
            : "Resume Timer";
}



// ======================================================
// RESET TIMER
//
// Called:
// - manually by Reset Timer button
// - when a new draft begins
// - after a successful player pick
// ======================================================

function resetTimer() {

    localStorage.setItem(
        "draftTimerRemaining",
        TIMER_LENGTH
    );


    localStorage.setItem(
        "draftTimerRunning",
        "true"
    );


    localStorage.setItem(
        "draftTimerEnd",
        Date.now() +
        TIMER_LENGTH * 1000
    );


    displayTimer();

    updatePauseButton();
}



// ======================================================
// PAUSE / RESUME TIMER
// ======================================================

function toggleTimer() {

    const running =
        localStorage.getItem(
            "draftTimerRunning"
        ) === "true";


    // --------------------------------------------------
    // PAUSE
    // --------------------------------------------------

    if (running) {

        const remaining =
            getRemainingTime();


        localStorage.setItem(
            "draftTimerRemaining",
            remaining
        );


        localStorage.setItem(
            "draftTimerRunning",
            "false"
        );
    }


    // --------------------------------------------------
    // RESUME
    // --------------------------------------------------

    else {

        let remaining =
            Number(
                localStorage.getItem(
                    "draftTimerRemaining"
                )
            );


        // If the timer already reached zero,
        // restarting gives the team 90 seconds.
        if (remaining <= 0) {

            remaining =
                TIMER_LENGTH;
        }


        localStorage.setItem(
            "draftTimerRunning",
            "true"
        );


        localStorage.setItem(
            "draftTimerEnd",
            Date.now() +
            remaining * 1000
        );
    }


    displayTimer();

    updatePauseButton();
}



// ======================================================
// TIMER BUTTON CONNECTIONS
// ======================================================

// Dashboard Pause / Resume button
if (pauseButton) {

    pauseButton.addEventListener(
        "click",
        toggleTimer
    );
}


// Dashboard Reset button
if (resetButton) {

    resetButton.addEventListener(
        "click",
        resetTimer
    );
}



// ======================================================
// RESET TIMER FROM FLASK
//
// app.py redirects with:
//
// ?reset_timer=1
//
// This happens when:
// 1. A completely new draft starts
// 2. A player is successfully drafted
//
// This fixes the problem where the new game was using
// the timer left over from the previous game.
// ======================================================

const urlParams =
    new URLSearchParams(
        window.location.search
    );


if (
    urlParams.get(
        "reset_timer"
    ) === "1"
) {

    resetTimer();


    // Remove reset_timer from URL afterward.
    //
    // Otherwise refreshing the page would keep
    // resetting the timer back to 01:30.
    urlParams.delete(
        "reset_timer"
    );


    const cleanUrl =
        window.location.pathname
        +
        (
            urlParams.toString()
                ? "?" +
                  urlParams.toString()
                : ""
        );


    window.history.replaceState(
        {},
        "",
        cleanUrl
    );
}



// ======================================================
// START TIMER DISPLAY
// ======================================================

displayTimer();

updatePauseButton();


// Refresh the visible timer frequently.
setInterval(
    displayTimer,
    250
);



// ======================================================
// TIMER SYNC BETWEEN TABS
//
// Example:
//
// Dashboard open in one tab
// Draft Board open in another tab
//
// A timer change in one tab updates the other.
// ======================================================

window.addEventListener(
    "storage",
    () => {

        displayTimer();

        updatePauseButton();
    }
);



// ======================================================
// WELCOME PAGE - CSV FILE NAME
//
// HTML connections:
//
// <input id="player_data">
//
// <span id="fileLabel">
//
// This does NOT read the CSV.
// It only displays the chosen filename.
//
// Flask and readSheet.py handle the actual CSV data.
// ======================================================

const fileInput =
    document.getElementById(
        "player_data"
    );


const fileLabel =
    document.getElementById(
        "fileLabel"
    );


if (
    fileInput &&
    fileLabel
) {

    fileInput.addEventListener(
        "change",
        () => {

            fileLabel.textContent =
                fileInput.files.length
                    ? fileInput.files[0].name
                    : "CHOOSE CSV";
        }
    );
}



// ======================================================
// DRAFT PROGRESS BAR
//
// HTML:
// <div id="progressBar">
//
// Flask initially supplies:
// data-picks-done
// data-total-picks
// ======================================================

const progressBar =
    document.getElementById(
        "progressBar"
    );


function updateProgressBar(
    picksDone,
    totalPicks
) {

    if (!progressBar) {
        return;
    }


    let percentage = 0;


    if (totalPicks > 0) {

        percentage =
            (
                picksDone /
                totalPicks
            ) * 100;
    }


    progressBar.style.width =
        percentage + "%";
}


// Initial progress bar value
if (progressBar) {

    const picksDone =
        Number(
            progressBar.dataset.picksDone
            || 0
        );


    const totalPicks =
        Number(
            progressBar.dataset.totalPicks
            || 0
        );


    updateProgressBar(
        picksDone,
        totalPicks
    );
}



// ======================================================
// LIVE DRAFT STATE
//
// Both mainScreen.html and draftBoard.html have:
//
// data-draft-state-url="{{ url_for('draft_state_api') }}"
//
// JavaScript calls Flask /draft-state every second.
//
// Flask returns JSON containing:
// - current team
// - current pick
// - round
// - picks completed
// - Draft Board cells
// ======================================================

const draftStateUrl =
    document.body.dataset.draftStateUrl;



// ======================================================
// UPDATE DASHBOARD
// ======================================================

function updateDashboard(state) {

    // Current Team
    const currentTeam =
        document.getElementById(
            "currentTeam"
        );


    if (currentTeam) {

        currentTeam.textContent =
            state.current_team
            || "—";
    }



    // Current Pick
    const currentPick =
        document.getElementById(
            "currentPick"
        );


    if (currentPick) {

        currentPick.textContent =
            "#"
            +
            state.current_pick;
    }



    // Current Round
    const roundNumber =
        document.getElementById(
            "roundNumber"
        );


    if (roundNumber) {

        roundNumber.textContent =
            state.round_number;
    }



    // Draft progress text
    const progressText =
        document.getElementById(
            "progressText"
        );


    if (progressText) {

        progressText.textContent =
            state.picks_done
            +
            " / "
            +
            state.total_picks
            +
            " Picks";
    }



    // Draft progress bar
    updateProgressBar(
        state.picks_done,
        state.total_picks
    );
}



// ======================================================
// UPDATE DRAFT BOARD
// ======================================================

function updateDraftBoard(state) {

    const draftBoard =
        document.querySelector(
            ".snake-draft-board"
        );


    // If this page does not contain a Draft Board,
    // there is nothing to update.
    if (!draftBoard) {
        return;
    }


    // --------------------------------------------------
    // UPDATE EACH PICK CELL
    // --------------------------------------------------

    state.cells.forEach(
        cell => {

            const element =
                document.querySelector(
                    `[data-pick-index="${cell.index}"]`
                );


            if (!element) {
                return;
            }


            // Remove previous active styling.
            element.classList.remove(
                "active-pick-cell"
            );


            // Add active styling to the current pick.
            if (cell.active) {

                element.classList.add(
                    "active-pick-cell"
                );
            }


            // ------------------------------------------
            // UPDATE TEAM NAME
            // ------------------------------------------

            const teamName =
                element.querySelector(
                    ".pick-team-name"
                );


            if (teamName) {

                teamName.textContent =
                    cell.team;
            }


            // ------------------------------------------
            // UPDATE PICK STATUS
            // ------------------------------------------

            const status =
                element.querySelector(
                    ".pick-status"
                );


            if (!status) {
                return;
            }


            // Player already drafted at this position
            if (cell.player) {

                status.innerHTML =
                    `
                    <div class="pick-player-name">
                        ${cell.player}
                    </div>
                    `;
            }


            // Current team
            else if (cell.active) {

                status.innerHTML =
                    `
                    <div class="on-clock-label">
                        ON THE CLOCK
                    </div>
                    `;
            }


            // Future pick
            else {

                status.innerHTML =
                    `
                    <div class="pick-pending">
                        —
                    </div>
                    `;
            }
        }
    );



    // --------------------------------------------------
    // UPDATE BOARD "ON THE CLOCK" MESSAGE
    // --------------------------------------------------

    const boardCurrentTeam =
        document.getElementById(
            "boardCurrentTeam"
        );


    if (boardCurrentTeam) {

        if (state.draft_complete) {

            boardCurrentTeam.textContent =
                "Draft complete";
        }

        else {

            boardCurrentTeam.textContent =
                state.current_team
                +
                " is on the clock";
        }
    }
}



// ======================================================
// GET LIVE STATE FROM FLASK
// ======================================================

async function updateDraftState() {

    // Pages such as welcome.html do not have
    // data-draft-state-url, so do nothing there.
    if (!draftStateUrl) {
        return;
    }


    try {

        const response =
            await fetch(
                draftStateUrl,
                {
                    cache: "no-store"
                }
            );


        if (!response.ok) {

            throw new Error(
                "Could not load draft state"
            );
        }


        const state =
            await response.json();


        // Update dashboard if dashboard elements exist.
        updateDashboard(
            state
        );


        // Update Draft Board if board elements exist.
        updateDraftBoard(
            state
        );

    }

    catch (error) {

        console.error(
            "Draft state update failed:",
            error
        );
    }
}



// ======================================================
// START LIVE SYNCHRONIZATION
// ======================================================

// Update immediately when page opens.
updateDraftState();


// Ask Flask for the current draft state every second.
setInterval(
    updateDraftState,
    1000
);
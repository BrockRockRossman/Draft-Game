// ======================================================
// DRAFT DAY - SHARED JAVASCRIPT
// ======================================================

const TIMER_LENGTH = 90;

const dashboardTimer = document.getElementById("timer");
const boardTimer = document.getElementById("draftBoardTimer");
const pauseButton = document.getElementById("pauseButton");
const resetButton = document.getElementById("resetButton");

const pageParams = new URLSearchParams(window.location.search);
const draftIsActive = document.body.dataset.draftActive === "true";
const hasActiveDraftTimer = Boolean((dashboardTimer || boardTimer) && draftIsActive);


// ======================================================
// CLEAR TIMER WHEN DRAFT ENDS / NEW GAME STARTS
// ======================================================

if (pageParams.get("clear_timer") === "1") {
    localStorage.removeItem("draftTimerRemaining");
    localStorage.removeItem("draftTimerRunning");
    localStorage.removeItem("draftTimerEnd");

    pageParams.delete("clear_timer");

    const cleanUrl =
        window.location.pathname +
        (pageParams.toString() ? "?" + pageParams.toString() : "");

    window.history.replaceState({}, "", cleanUrl);
}


// ======================================================
// TIMER
// ======================================================

if (
    hasActiveDraftTimer &&
    localStorage.getItem("draftTimerRemaining") === null
) {
    localStorage.setItem("draftTimerRemaining", TIMER_LENGTH);
    localStorage.setItem("draftTimerRunning", "true");
    localStorage.setItem(
        "draftTimerEnd",
        Date.now() + TIMER_LENGTH * 1000
    );
}

function getRemainingTime() {
    const running =
        localStorage.getItem("draftTimerRunning") === "true";

    if (!running) {
        return Number(
            localStorage.getItem("draftTimerRemaining") || TIMER_LENGTH
        );
    }

    const endTime = Number(
        localStorage.getItem("draftTimerEnd")
    );

    if (!endTime) {
        return TIMER_LENGTH;
    }

    const remaining = Math.ceil(
        (endTime - Date.now()) / 1000
    );

    return Math.max(0, remaining);
}

function displayTimer() {
    if (!hasActiveDraftTimer) {
        return;
    }

    const remaining = getRemainingTime();
    const minutes = Math.floor(remaining / 60);
    const seconds = remaining % 60;

    const formattedTime =
        String(minutes).padStart(2, "0") +
        ":" +
        String(seconds).padStart(2, "0");

    if (dashboardTimer) {
        dashboardTimer.textContent = formattedTime;
    }

    if (boardTimer) {
        boardTimer.textContent = formattedTime;
    }

    localStorage.setItem(
        "draftTimerRemaining",
        remaining
    );

    if (remaining <= 0) {
        localStorage.setItem("draftTimerRunning", "false");
        updatePauseButton();
    }
}

function updatePauseButton() {
    if (!pauseButton) {
        return;
    }

    const running =
        localStorage.getItem("draftTimerRunning") === "true";

    pauseButton.textContent = running
        ? "Pause Timer"
        : "Resume Timer";
}

function resetTimer() {
    if (!hasActiveDraftTimer) {
        return;
    }

    localStorage.setItem("draftTimerRemaining", TIMER_LENGTH);
    localStorage.setItem("draftTimerRunning", "true");
    localStorage.setItem(
        "draftTimerEnd",
        Date.now() + TIMER_LENGTH * 1000
    );

    displayTimer();
    updatePauseButton();
}

function toggleTimer() {
    if (!hasActiveDraftTimer) {
        return;
    }

    const running =
        localStorage.getItem("draftTimerRunning") === "true";

    if (running) {
        localStorage.setItem(
            "draftTimerRemaining",
            getRemainingTime()
        );
        localStorage.setItem("draftTimerRunning", "false");
    } else {
        let remaining = Number(
            localStorage.getItem("draftTimerRemaining")
        );

        if (!remaining || remaining <= 0) {
            remaining = TIMER_LENGTH;
        }

        localStorage.setItem("draftTimerRunning", "true");
        localStorage.setItem(
            "draftTimerEnd",
            Date.now() + remaining * 1000
        );
    }

    displayTimer();
    updatePauseButton();
}

if (pauseButton) {
    pauseButton.addEventListener("click", toggleTimer);
}

if (resetButton) {
    resetButton.addEventListener("click", resetTimer);
}

// Flask adds ?reset_timer=1 after a new draft, successful player pick,
// Next Pick, or Undo Last Turn.
if (
    hasActiveDraftTimer &&
    pageParams.get("reset_timer") === "1"
) {
    resetTimer();
    pageParams.delete("reset_timer");

    const cleanUrl =
        window.location.pathname +
        (pageParams.toString() ? "?" + pageParams.toString() : "");

    window.history.replaceState({}, "", cleanUrl);
}

if (hasActiveDraftTimer) {
    displayTimer();
    updatePauseButton();
    setInterval(displayTimer, 250);

    window.addEventListener("storage", () => {
        displayTimer();
        updatePauseButton();
    });
}


// ======================================================
// WELCOME PAGE - DISPLAY SELECTED CSV FILENAME
// ======================================================

const fileInput = document.getElementById("player_data");
const fileLabel = document.getElementById("fileLabel");

if (fileInput && fileLabel) {
    fileInput.addEventListener("change", () => {
        fileLabel.textContent = fileInput.files.length
            ? fileInput.files[0].name
            : "CHOOSE CSV";
    });
}


// ======================================================
// DRAFT PROGRESS
// ======================================================

const progressBar = document.getElementById("progressBar");

function updateProgressBar(picksDone, totalPicks) {
    if (!progressBar) {
        return;
    }

    const percentage = totalPicks > 0
        ? (picksDone / totalPicks) * 100
        : 0;

    progressBar.style.width = percentage + "%";
}

if (progressBar) {
    updateProgressBar(
        Number(progressBar.dataset.picksDone || 0),
        Number(progressBar.dataset.totalPicks || 0)
    );
}


// ======================================================
// LIVE DRAFT STATE FROM FLASK
// ======================================================

const draftStateUrl = document.body.dataset.draftStateUrl;

function updateDashboard(state) {
    const currentTeam = document.getElementById("currentTeam");
    const currentPick = document.getElementById("currentPick");
    const roundNumber = document.getElementById("roundNumber");
    const progressText = document.getElementById("progressText");
    const availableCount = document.getElementById("availableCount");
    const currentBudget = document.getElementById("currentBudget");
    const pickTeam = document.getElementById("pickTeam");
    const pickInfo = document.getElementById("pickInfo");

    if (currentTeam) {
        currentTeam.textContent = state.current_team || "—";
    }

    if (currentPick) {
        currentPick.textContent = state.current_pick
            ? "#" + state.current_pick
            : "—";
    }

    if (roundNumber) {
        roundNumber.textContent = state.round_number;
    }

    if (progressText) {
        progressText.textContent =
            state.picks_done + " / " + state.total_picks + " Turns";
    }

    if (availableCount) {
        availableCount.textContent = state.available_count;
    }

    if (currentBudget) {
        currentBudget.textContent = state.current_budget === null
            ? "—"
            : "$" + Number(state.current_budget).toFixed(2);
    }

    if (pickTeam) {
        pickTeam.textContent = state.current_team || "—";
    }

    if (pickInfo) {
        pickInfo.textContent = state.draft_complete
            ? "Draft complete"
            : "Round " + state.round_number + " • Pick #" + state.current_pick;
    }

    updateProgressBar(
        state.picks_done,
        state.total_picks
    );
}

function updateDraftBoard(state) {
    const draftBoard = document.querySelector(".snake-draft-board");

    if (!draftBoard) {
        return;
    }

    state.cells.forEach(cell => {
        const element = document.querySelector(
            `[data-pick-index="${cell.index}"]`
        );

        if (!element) {
            return;
        }

        element.classList.toggle(
            "active-pick-cell",
            Boolean(cell.active)
        );

        const teamName = element.querySelector(".pick-team-name");
        const status = element.querySelector(".pick-status");
        const teamBudget = element.querySelector(".pick-team-budget");

        if (teamName) {
            teamName.textContent = cell.team;
        }
        if (teamBudget) {
            teamBudget.textContent = "$" + Number(cell.budget).toFixed(2);
        }

        if (!status) {
            return;
        }

        if (cell.player) {
            status.innerHTML =
                `<div class="pick-player-name">${cell.player}</div>`;
        } else if (cell.skipped) {
            status.innerHTML =
                `<div class="pick-skipped">SKIPPED</div>`;
        } else if (cell.active) {
            status.innerHTML =
                `<div class="on-clock-label">ON THE CLOCK</div>`;
        } else {
            status.innerHTML =
                `<div class="pick-pending">—</div>`;
        }
    });

    const boardCurrentTeam = document.getElementById("boardCurrentTeam");

    if (boardCurrentTeam) {
        if (state.draft_complete) {
            boardCurrentTeam.textContent = "Draft complete";
        } else if (state.current_team) {
            boardCurrentTeam.textContent =
                state.current_team + " is on the clock";
        } else {
            boardCurrentTeam.textContent = "No active draft";
        }
    }
}

async function updateDraftState() {
    if (!draftStateUrl) {
        return;
    }

    try {
        const response = await fetch(
            draftStateUrl,
            {cache: "no-store"}
        );

        if (!response.ok) {
            throw new Error("Could not load draft state");
        }

        const state = await response.json();
        updateDashboard(state);
        updateDraftBoard(state);
    } catch (error) {
        console.error("Draft state update failed:", error);
    }
}

if (draftStateUrl) {
    updateDraftState();
    setInterval(updateDraftState, 1000);
}

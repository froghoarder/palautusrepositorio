const modeNames = {
  players: "Kasvotusten",
  computer: "Tietokonetta vastaan",
  "smart-computer": "Muistavaa tekoälyä vastaan",
};

const moveNames = {
  k: "Kivi",
  p: "Paperi",
  s: "Sakset",
};

const moveEmojis = {
  k: "✊",
  p: "✋",
  s: "✌️",
};

const setupPanel = document.querySelector("#setup-panel");
const gamePanel = document.querySelector("#game-panel");
const startButton = document.querySelector("#start-button");
const setupMessage = document.querySelector("#setup-message");
const gameTitle = document.querySelector("#game-title");
const firstPlayerLabel = document.querySelector("#first-player-label");
const secondPlayerLabel = document.querySelector("#second-player-label");
const firstScore = document.querySelector("#first-score");
const secondScore = document.querySelector("#second-score");
const drawScore = document.querySelector("#draw-score");
const turnPrompt = document.querySelector("#turn-prompt");
const roundResult = document.querySelector("#round-result");
const roundCount = document.querySelector("#round-count");
const lastRound = document.querySelector("#last-round");
const battleStage = document.querySelector("#battle-stage");
const battleFirstName = document.querySelector("#battle-first-name");
const battleSecondName = document.querySelector("#battle-second-name");
const battleFirstEmoji = document.querySelector("#battle-first-emoji");
const battleSecondEmoji = document.querySelector("#battle-second-emoji");
const battleFirstChoice = document.querySelector("#battle-first-choice");
const battleSecondChoice = document.querySelector("#battle-second-choice");
const moveGrid = document.querySelector(".move-grid");
const passDevicePanel = document.querySelector("#pass-device-panel");
const modeButtons = [...document.querySelectorAll(".mode-card")];
const moveButtons = [...document.querySelectorAll(".move-button")];

let selectedMode = null;
let gameId = null;
let pendingFirstMove = null;
let roundsPlayed = 0;

modeButtons.forEach((button) => {
  button.addEventListener("click", () => {
    selectedMode = button.dataset.mode;
    setupMessage.hidden = true;
    modeButtons.forEach((candidate) => {
      candidate.setAttribute("aria-pressed", String(candidate === button));
    });
    startButton.disabled = false;
  });
});

startButton.addEventListener("click", startGame);
document.querySelector("#change-mode-button").addEventListener("click", returnToSetup);
document.querySelector("#player-two-ready-button").addEventListener("click", () => {
  passDevicePanel.hidden = true;
  moveGrid.hidden = false;
  turnPrompt.textContent = "Pelaaja 2, valitse siirtosi";
  moveButtons[0].focus();
});

moveButtons.forEach((button) => {
  button.addEventListener("click", () => playMove(button.dataset.move));
});

async function request(path, method = "GET", data = undefined) {
  let response;
  try {
    response = await fetch(path, {
      method,
      headers: data === undefined ? {} : { "Content-Type": "application/json" },
      body: data === undefined ? undefined : JSON.stringify(data),
    });
  } catch {
    throw new Error("Palvelimeen ei saada yhteyttä. Tarkista, että peli on käynnissä.");
  }

  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.error || "Pyyntö epäonnistui.");
  }
  return result;
}

async function startGame() {
  startButton.disabled = true;
  setupMessage.hidden = true;
  try {
    const game = await request("/api/games", "POST", { mode: selectedMode });
    gameId = game.id;
    pendingFirstMove = null;
    roundsPlayed = 0;
    battleStage.hidden = true;
    battleStage.classList.remove("is-revealing");
    moveGrid.hidden = false;
    passDevicePanel.hidden = true;
    gameTitle.textContent = modeNames[selectedMode];
    firstPlayerLabel.textContent = selectedMode === "players" ? "Pelaaja 1" : "Sinä";
    secondPlayerLabel.textContent = selectedMode === "players" ? "Pelaaja 2" : "Tietokone";
    renderScore(game.score);
    roundCount.textContent = "0 kierrosta";
    lastRound.textContent = "Peli alkaa, kun valitset siirron.";
    roundResult.textContent = "Valitse siirto aloittaaksesi.";
    turnPrompt.textContent = selectedMode === "players"
      ? "Pelaaja 1, valitse siirtosi"
      : "Valitse siirtosi";
    setupPanel.hidden = true;
    gamePanel.hidden = false;
  } catch (error) {
    startButton.disabled = false;
    setupMessage.textContent = error.message;
    setupMessage.hidden = false;
  }
}

async function playMove(move) {
  if (!gameId) return;

  if (selectedMode === "players") {
    if (pendingFirstMove === null) {
      pendingFirstMove = move;
      moveGrid.hidden = true;
      passDevicePanel.hidden = false;
      turnPrompt.textContent = "Pelaaja 1:n valinta on lukittu.";
      roundResult.textContent = "Siirto paljastetaan vasta, kun molemmat ovat valinneet.";
      document.querySelector("#player-two-ready-button").focus();
      return;
    }

    const firstMove = pendingFirstMove;
    const submitted = await submitRound(firstMove, move);
    if (submitted) {
      pendingFirstMove = null;
      turnPrompt.textContent = "Pelaaja 1, valitse siirtosi";
    }
    return;
  }

  await submitRound(move);
}

async function submitRound(move, opponentMove = undefined) {
  setMoveButtonsDisabled(true);
  turnPrompt.textContent = "Lasketaan kierrosta…";
  let gameOver = false;

  const payload = { move };
  if (opponentMove !== undefined) payload.opponent_move = opponentMove;

  try {
    const result = await request(`/api/games/${gameId}/rounds`, "POST", payload);
    showBattle(move, result.opponent_move);
    await delay(1250);

    roundsPlayed += 1;
    renderScore(result.score);
    roundCount.textContent = `${roundsPlayed} ${roundsPlayed === 1 ? "kierros" : "kierrosta"}`;

    const firstName = selectedMode === "players" ? "Pelaaja 1" : "Sinä";
    const secondName = selectedMode === "players" ? "Pelaaja 2" : "Tietokone";
    const outcomeText = {
      draw: "Tasapeli.",
      first: selectedMode === "players"
        ? `${firstName} voitti kierroksen.`
        : "Sinä voitit kierroksen.",
      second: `${secondName} voitti kierroksen.`,
    }[result.outcome];

    roundResult.textContent = outcomeText;
    lastRound.textContent = `${firstName}: ${moveNames[move]} · ${secondName}: ${moveNames[result.opponent_move]}`;
    if (result.game_over) {
      gameOver = true;
      const winnerName = result.winner === "first" ? firstName : secondName;
      roundResult.textContent = `Peli päättyi. ${winnerName} voitti pelin!`;
      turnPrompt.textContent = "Peli on päättynyt";
      setMoveButtonsDisabled(true);
    } else if (selectedMode !== "players") {
      turnPrompt.textContent = "Valitse seuraava siirtosi";
    }
    return true;
  } catch (error) {
    roundResult.textContent = error.message;
    turnPrompt.textContent = selectedMode === "players" && pendingFirstMove !== null
      ? "Pelaaja 2, valitse siirtosi uudelleen"
      : "Yritä siirtoa uudelleen";
    return false;
  } finally {
    if (!gameOver) setMoveButtonsDisabled(false);
  }
}

function renderScore(score) {
  firstScore.textContent = score.ekan_pisteet;
  secondScore.textContent = score.tokan_pisteet;
  drawScore.textContent = score.tasapelit;
}

function showBattle(firstMove, secondMove) {
  const firstName = selectedMode === "players" ? "Pelaaja 1" : "Sinä";
  const secondName = selectedMode === "players" ? "Pelaaja 2" : "Tietokone";

  battleFirstName.textContent = firstName;
  battleSecondName.textContent = secondName;
  battleFirstEmoji.textContent = moveEmojis[firstMove];
  battleSecondEmoji.textContent = moveEmojis[secondMove];
  battleFirstChoice.textContent = moveNames[firstMove];
  battleSecondChoice.textContent = moveNames[secondMove];
  battleStage.hidden = false;
  battleStage.classList.remove("is-revealing");
  requestAnimationFrame(() => battleStage.classList.add("is-revealing"));
}

function delay(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}

function setMoveButtonsDisabled(disabled) {
  moveButtons.forEach((button) => {
    button.disabled = disabled;
  });
}

async function returnToSetup() {
  const oldGameId = gameId;
  gameId = null;
  pendingFirstMove = null;
  gamePanel.hidden = true;
  setupPanel.hidden = false;
  battleStage.hidden = true;
  moveGrid.hidden = false;
  passDevicePanel.hidden = true;
  setupMessage.hidden = true;
  if (oldGameId) {
    try {
      await request(`/api/games/${oldGameId}`, "DELETE");
    } catch (error) {
      setupMessage.textContent = error.message;
      setupMessage.hidden = false;
    }
  }
}

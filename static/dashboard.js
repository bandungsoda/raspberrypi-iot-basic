// Keeps the dashboard up to date and sends LED commands.

const POLL_DELAY_MS = 1000;
const REQUEST_TIMEOUT_MS = 2000;
const STALE_AFTER_MS = 10000;
const STALE_CHECK_MS = 500;

const waitingMessage = document.getElementById("waiting-message");
const readings = document.getElementById("readings");
const temperature = document.getElementById("temperature");
const humidity = document.getElementById("humidity");
const staleMessage = document.getElementById("stale-message");
const connectionMessage = document.getElementById("connection-message");
const commandError = document.getElementById("command-error");
const ledStatus = document.getElementById("led-status");

// When the shown reading was taken, by this device's clock (null if none).
// Date.now() keeps counting while a phone sleeps.
let readingTakenAt = null;

// Used to ignore LED states that a command may have made out of date
let commandsSent = 0;
let commandsPending = 0;

// Fetch JSON. Throws on a network error, a timeout or an error status.
async function requestJson(url, options) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

function showReading(reading) {
  waitingMessage.hidden = reading !== null;
  readings.hidden = reading === null;

  if (reading === null) {
    readingTakenAt = null;
  } else {
    temperature.textContent = reading.temperature_c.toFixed(1);
    humidity.textContent = reading.humidity.toFixed(1);
    readingTakenAt = Date.now() - reading.age_seconds * 1000;
  }

  showStale();
}

function showStale() {
  const stale =
    readingTakenAt !== null && Date.now() - readingTakenAt > STALE_AFTER_MS;
  readings.classList.toggle("stale", stale);
  staleMessage.hidden = !stale;
}

function showLed(state) {
  const text = state === "on" ? "ON" : "OFF";
  // Screen readers announce this element, so only change it when needed
  if (ledStatus.textContent !== text) {
    ledStatus.textContent = text;
  }
  ledStatus.classList.toggle("on", state === "on");
}

async function poll() {
  const sentBefore = commandsSent;
  const idleBefore = commandsPending === 0;

  try {
    const status = await requestJson("/api/status", { cache: "no-store" });
    connectionMessage.hidden = true;
    showReading(status.reading);
    // A request that overlapped a command may hold the old LED state.
    // The next one will have the current state.
    if (idleBefore && commandsSent === sentBefore) {
      showLed(status.led);
    }
  } catch {
    connectionMessage.hidden = false;
  }

  setTimeout(poll, POLL_DELAY_MS);
}

async function sendCommand(state) {
  commandsSent += 1;
  commandsPending += 1;
  const commandNumber = commandsSent;
  commandError.hidden = true;

  try {
    const result = await requestJson("/api/led", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ state }),
    });
    // Only the newest command may update the status
    if (commandNumber === commandsSent) {
      showLed(result.led);
    }
  } catch {
    commandError.textContent = `Could not turn the LED ${state}. Try again.`;
    commandError.hidden = false;
  } finally {
    commandsPending -= 1;
  }
}

for (const button of document.querySelectorAll("button[data-state]")) {
  button.addEventListener("click", () => sendCommand(button.dataset.state));
}

setInterval(showStale, STALE_CHECK_MS);
poll();

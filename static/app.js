/**
 * MatchMind 2026 — Frontend Application Logic
 * AI-powered World Cup Fan Intelligence Hub
 */

const API_BASE = "http://localhost:5000/api";

// ── State ──────────────────────────────────────────────────────────────────
let teamsData = [];
let isLoading = false;

// ── Init ──────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initNav();
  initChat();
  initPredict();
  checkStatus();
  loadGroups();
  loadTeams();
});

// ── Navigation ────────────────────────────────────────────────────────────
function initNav() {
  const navBtns = document.querySelectorAll(".nav-btn");
  const panels = document.querySelectorAll(".tab-panel");

  navBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const tab = btn.dataset.tab;

      navBtns.forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");

      panels.forEach((p) => p.classList.remove("active"));
      const target = document.getElementById(`panel-${tab}`);
      if (target) target.classList.add("active");
    });
  });
}

// ── Status Check ─────────────────────────────────────────────────────────
async function checkStatus() {
  const indicator = document.getElementById("status-indicator");
  const dot = indicator.querySelector(".status-dot");
  const text = indicator.querySelector(".status-text");

  try {
    const res = await fetch(`${API_BASE}/status`);
    const data = await res.json();

    if (data.ibm_granite_configured) {
      indicator.className = "status-indicator connected";
      text.textContent = "IBM Granite Live";
    } else {
      indicator.className = "status-indicator demo";
      text.textContent = "Demo Mode";
    }
  } catch {
    indicator.className = "status-indicator error";
    text.textContent = "Offline";
  }
}

// ── Chat ──────────────────────────────────────────────────────────────────
function initChat() {
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("chat-send-btn");
  const quickBtns = document.querySelectorAll(".quick-q");

  sendBtn.addEventListener("click", sendChatMessage);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendChatMessage();
    }
  });

  quickBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.dataset.q;
      input.value = q;
      sendChatMessage();
      // Switch to chat tab if needed
      document.getElementById("nav-chat").click();
    });
  });
}

async function sendChatMessage() {
  if (isLoading) return;
  const input = document.getElementById("chat-input");
  const message = input.value.trim();
  if (!message) return;

  input.value = "";
  appendMessage("user", message, "👤");
  const typingId = showTyping();
  isLoading = true;

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json();

    removeTyping(typingId);
    if (data.error) {
      appendMessage("assistant", `⚠️ ${data.error}`, "⚽", false, true);
    } else {
      appendMessage("assistant", data.response, "⚽", data.is_demo);
    }
  } catch (err) {
    removeTyping(typingId);
    appendMessage(
      "assistant",
      "⚠️ Unable to reach the server. Make sure the Flask app is running on port 5000.",
      "⚽",
      false,
      true
    );
  } finally {
    isLoading = false;
  }
}

function appendMessage(role, text, avatar, isDemo = false, isError = false) {
  const container = document.getElementById("chat-messages");
  const div = document.createElement("div");
  div.className = `chat-message ${role}`;

  // Format text: convert newlines to paragraphs, bold **text**
  const formatted = text
    .split(/\n\n+/)
    .filter((p) => p.trim())
    .map((p) => `<p>${formatInline(p.trim())}</p>`)
    .join("");

  div.innerHTML = `
    <div class="msg-avatar" aria-hidden="true">${avatar}</div>
    <div class="msg-bubble ${isError ? "error-msg" : ""}">
      ${formatted || `<p>${formatInline(text)}</p>`}
      ${isDemo && role === "assistant" ? `<div class="demo-notice">⚠️ Demo mode — add IBM watsonx.ai credentials for real Granite AI responses</div>` : ""}
    </div>
  `;

  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
}

function formatInline(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>");
}

function showTyping() {
  const container = document.getElementById("chat-messages");
  const id = `typing-${Date.now()}`;
  const div = document.createElement("div");
  div.className = "chat-message assistant typing-indicator";
  div.id = id;
  div.innerHTML = `
    <div class="msg-avatar" aria-hidden="true">⚽</div>
    <div class="msg-bubble">
      <div class="typing-dots" aria-label="AI is thinking">
        <span></span><span></span><span></span>
      </div>
    </div>
  `;
  container.appendChild(div);
  container.scrollTop = container.scrollHeight;
  return id;
}

function removeTyping(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

// ── Predict ────────────────────────────────────────────────────────────────
function initPredict() {
  const predictBtn = document.getElementById("predict-btn");
  predictBtn.addEventListener("click", generatePrediction);

  document.getElementById("team-a-select").addEventListener("change", (e) => {
    updateTeamCard("team-a-card", e.target.value);
  });
  document.getElementById("team-b-select").addEventListener("change", (e) => {
    updateTeamCard("team-b-card", e.target.value);
  });
}

async function loadTeams() {
  try {
    const res = await fetch(`${API_BASE}/teams`);
    const data = await res.json();
    teamsData = data.teams;
    populateTeamSelects(teamsData);
  } catch {
    console.warn("Could not load teams from API");
  }
}

function populateTeamSelects(teams) {
  const selects = ["team-a-select", "team-b-select"];
  selects.forEach((id) => {
    const select = document.getElementById(id);
    // Group by confederation
    const confGroups = {};
    teams.forEach((t) => {
      if (!confGroups[t.confederation]) confGroups[t.confederation] = [];
      confGroups[t.confederation].push(t);
    });

    const confOrder = ["UEFA", "CONMEBOL", "CONCACAF", "CAF", "AFC", "OFC"];
    confOrder.forEach((conf) => {
      if (!confGroups[conf]) return;
      const optgroup = document.createElement("optgroup");
      optgroup.label = conf;
      confGroups[conf].forEach((t) => {
        const opt = document.createElement("option");
        opt.value = t.name;
        opt.textContent = `${t.flag} ${t.name} (FIFA #${t.fifa_rank})`;
        optgroup.appendChild(opt);
      });
      select.appendChild(optgroup);
    });
  });
}

function updateTeamCard(cardId, teamName) {
  const card = document.getElementById(cardId);
  if (!teamName) {
    card.innerHTML = "";
    return;
  }
  const team = teamsData.find((t) => t.name === teamName);
  if (!team) return;

  const formHtml = team.recent_form
    .map((r) => `<div class="form-dot ${r}" title="${r === "W" ? "Win" : r === "D" ? "Draw" : "Loss"}">${r}</div>`)
    .join("");

  card.innerHTML = `
    <div class="mini-team-card">
      <div class="mini-team-flag">${team.flag}</div>
      <div class="mini-team-info">
        <div class="mini-team-name">${team.name}</div>
        <div class="mini-team-rank">Group ${team.group} · FIFA #${team.fifa_rank} · ${team.confederation}</div>
        <div class="mini-team-form">${formHtml}</div>
      </div>
    </div>
  `;
}

async function generatePrediction() {
  const teamA = document.getElementById("team-a-select").value;
  const teamB = document.getElementById("team-b-select").value;
  const resultEl = document.getElementById("prediction-result");

  if (!teamA || !teamB) {
    resultEl.style.display = "block";
    resultEl.innerHTML = `<div class="error-msg">⚠️ Please select both teams to generate a prediction.</div>`;
    return;
  }
  if (teamA === teamB) {
    resultEl.style.display = "block";
    resultEl.innerHTML = `<div class="error-msg">⚠️ Please select two different teams.</div>`;
    return;
  }

  resultEl.style.display = "block";
  resultEl.innerHTML = `
    <div class="predict-loading">
      <div class="spinner"></div>
      <div class="predict-loading-title">IBM Granite is analyzing the matchup…</div>
      <div class="predict-loading-sub">Evaluating form, tactics, key players, and group context</div>
    </div>
  `;
  resultEl.scrollIntoView({ behavior: "smooth", block: "start" });

  try {
    const res = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ team_a: teamA, team_b: teamB }),
    });
    const data = await res.json();

    if (data.error) {
      resultEl.innerHTML = `<div class="error-msg">⚠️ ${data.error}</div>`;
      return;
    }

    renderPrediction(data.prediction, data.fixture, data.is_demo);
  } catch (err) {
    resultEl.innerHTML = `<div class="error-msg">⚠️ Unable to reach the server. Make sure the Flask app is running on port 5000.</div>`;
  }
}

function renderPrediction(pred, fixture, isDemo) {
  const resultEl = document.getElementById("prediction-result");
  const prob = pred.prediction?.probability || { home_win: 40, draw: 25, away_win: 35 };
  const confidence = pred.prediction?.confidence || "Medium";

  const fixtureHtml = fixture
    ? `<div style="margin-top:10px; font-size:12px; color:var(--text-muted);">
        📅 Actual fixture: ${fixture.home} vs ${fixture.away} · ${fixture.date} · ${fixture.venue}
       </div>`
    : "";

  const demoBanner = isDemo
    ? `<div style="padding:12px 24px; background:rgba(245,166,35,0.1); border-bottom:1px solid var(--border); font-size:12px; color:var(--accent-gold); text-align:center;">
        ⚠️ Demo Mode — Add IBM watsonx.ai credentials for real Granite-powered AI predictions
       </div>`
    : "";

  const keyFactorsHtml = (pred.key_factors || [])
    .map((f) => `<li>${formatInline(f)}</li>`)
    .join("");

  resultEl.innerHTML = `
    <div class="prediction-card">
      ${demoBanner}
      <div class="pred-header">
        <div class="pred-match-title">${pred.match || ""}</div>
        <div class="pred-headline">${formatInline(pred.headline || "AI Analysis")}</div>
        ${fixtureHtml}
      </div>

      <div class="pred-body">
        <!-- Prediction Block -->
        <div class="pred-block">
          <div class="pred-block-label">🔮 AI Prediction</div>
          <div class="pred-winner">${pred.prediction?.winner || "TBD"}</div>
          <div class="pred-scoreline">Likely score: ${pred.prediction?.likely_scoreline || "N/A"}</div>
          <span class="pred-confidence ${confidence}">${confidence} Confidence</span>
        </div>

        <!-- Probability Block -->
        <div class="pred-block">
          <div class="pred-block-label">📊 Win Probabilities</div>
          <div class="prob-bars">
            <div class="prob-bar-home" style="width:${prob.home_win}%"></div>
            <div class="prob-bar-draw" style="width:${prob.draw}%"></div>
            <div class="prob-bar-away" style="width:${prob.away_win}%"></div>
          </div>
          <div class="prob-labels">
            <span>🏠 ${prob.home_win}%</span>
            <span>🤝 ${prob.draw}%</span>
            <span>✈️ ${prob.away_win}%</span>
          </div>
        </div>

        <!-- Key Factors -->
        <div class="pred-block">
          <div class="pred-block-label">🗝 Key Factors</div>
          <ul class="factors-list">${keyFactorsHtml}</ul>
        </div>

        <!-- Player to Watch -->
        <div class="pred-block">
          <div class="pred-block-label">⭐ Player to Watch</div>
          <div class="ptw-player">${pred.player_to_watch?.player || "—"}</div>
          <div class="ptw-team">${pred.player_to_watch?.team || ""}</div>
          <div class="ptw-reason">${formatInline(pred.player_to_watch?.reason || "")}</div>
        </div>

        <!-- Tactical Preview (full width) -->
        <div class="pred-block" style="grid-column: 1 / -1;">
          <div class="pred-block-label">🎯 Tactical Preview</div>
          <div class="pred-text">${formatInline(pred.tactical_preview || "")}</div>
        </div>

        <!-- X Factor (full width) -->
        ${pred.x_factor ? `
        <div class="pred-block" style="grid-column: 1 / -1;">
          <div class="x-factor-badge">⚡ X Factor</div>
          <div class="pred-text">${formatInline(pred.x_factor)}</div>
        </div>` : ""}
      </div>

      <!-- Verdict -->
      ${pred.verdict ? `
      <div class="pred-verdict">
        <div class="pred-verdict-card">
          <div class="pred-block-label" style="margin-bottom:10px;">🏆 Final Verdict</div>
          <div class="pred-text">${formatInline(pred.verdict)}</div>
        </div>
      </div>` : ""}
    </div>
  `;
}

// ── Groups ─────────────────────────────────────────────────────────────────
async function loadGroups() {
  const grid = document.getElementById("groups-grid");

  try {
    const res = await fetch(`${API_BASE}/groups`);
    const data = await res.json();
    renderGroups(data.groups);
  } catch {
    grid.innerHTML = `<div class="error-msg" style="grid-column:1/-1">⚠️ Could not load groups. Make sure the Flask server is running.</div>`;
  }
}

function renderGroups(groups) {
  const grid = document.getElementById("groups-grid");
  grid.innerHTML = "";

  groups.forEach((group) => {
    const card = document.createElement("div");
    card.className = "group-card";
    card.setAttribute("aria-label", `Group ${group.id}`);

    const teamsHtml = (group.team_details || [])
      .map(
        (t) => `
          <div class="group-team-row" 
               onclick="showTeamPrediction('${t.name}')"
               role="button" 
               tabindex="0"
               aria-label="${t.name}, FIFA rank ${t.fifa_rank}"
               onkeydown="if(event.key==='Enter') showTeamPrediction('${t.name}')">
            <span class="group-team-flag">${t.flag}</span>
            <span class="group-team-name">${t.name}</span>
            <span class="group-team-rank">#${t.fifa_rank}</span>
          </div>
        `
      )
      .join("");

    card.innerHTML = `
      <div class="group-card-header">
        <div class="group-letter">${group.id}</div>
        <div class="group-host">${group.host_city || ""}</div>
      </div>
      <div class="group-teams">${teamsHtml}</div>
      <div class="group-summary">${group.summary || ""}</div>
    `;

    grid.appendChild(card);
  });
}

// Clicking a team in Groups navigates to Predict and selects that team
function showTeamPrediction(teamName) {
  document.getElementById("nav-predict").click();
  const selectA = document.getElementById("team-a-select");
  selectA.value = teamName;
  updateTeamCard("team-a-card", teamName);
  document.getElementById("team-a-select").scrollIntoView({ behavior: "smooth" });
}

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from quiz_data import SUBJECTS, grade_quiz, load_history

app = FastAPI(title="QuizLoop")


class SubmitPayload(BaseModel):
    subject_key: str
    answers: list[str]


@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>QuizLoop — Grade 9 CBE</title>
  <style>
    :root {
      --bg-deep: #070b14;
      --bg-card: rgba(15, 23, 42, 0.82);
      --border: rgba(148, 163, 184, 0.18);
      --text: #f1f5f9;
      --muted: #94a3b8;
      --aurora-teal: #2dd4bf;
      --aurora-violet: #a855f7;
      --aurora-blue: #38bdf8;
      --ok: #34d399;
      --bad: #fb7185;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      color: var(--text);
      background:
        radial-gradient(ellipse 80% 50% at 15% 0%, rgba(45, 212, 191, 0.20), transparent 60%),
        radial-gradient(ellipse 70% 55% at 85% 10%, rgba(168, 85, 247, 0.22), transparent 60%),
        radial-gradient(ellipse 65% 45% at 50% 100%, rgba(56, 189, 248, 0.14), transparent 65%),
        var(--bg-deep);
      padding: 2rem 1rem 4rem;
    }

    .wrap {
      max-width: 780px;
      margin: 0 auto;
    }

    .hero {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-end;
      gap: 1rem;
      margin-bottom: 1.5rem;
    }

    .badge {
      display: inline-block;
      font-size: 0.75rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--aurora-teal);
      background: rgba(45, 212, 191, 0.12);
      border: 1px solid rgba(45, 212, 191, 0.3);
      padding: 0.25rem 0.65rem;
      border-radius: 999px;
      margin-bottom: 0.5rem;
    }

    h1 {
      margin: 0;
      font-size: clamp(1.9rem, 4vw, 2.6rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      background: linear-gradient(90deg, #e2e8f0, var(--aurora-teal), var(--aurora-violet));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .subtitle {
      margin: 0.35rem 0 0;
      color: var(--muted);
      font-size: 0.95rem;
    }

    .toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      align-items: center;
      justify-content: space-between;
      background: var(--bg-card);
      backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1rem 1.2rem;
      margin-bottom: 1.25rem;
    }

    .field-group {
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      flex: 1 1 260px;
    }

    label {
      font-size: 0.8rem;
      color: var(--muted);
      font-weight: 600;
    }

    select, input[type="text"] {
      width: 100%;
      padding: 0.72rem 0.9rem;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: rgba(2, 6, 23, 0.75);
      color: var(--text);
      font-size: 0.96rem;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    select:focus, input[type="text"]:focus {
      border-color: var(--aurora-teal);
      box-shadow: 0 0 0 3px rgba(45, 212, 191, 0.18);
    }

    .meta-pill {
      font-size: 0.85rem;
      color: var(--aurora-blue);
      background: rgba(56, 189, 248, 0.1);
      border: 1px solid rgba(56, 189, 248, 0.25);
      padding: 0.45rem 0.8rem;
      border-radius: 999px;
      white-space: nowrap;
    }

    .card {
      background: var(--bg-card);
      backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 1.15rem 1.25rem;
      margin-bottom: 0.95rem;
    }

    .q-head {
      display: flex;
      justify-content: space-between;
      gap: 0.75rem;
      margin-bottom: 0.65rem;
      font-weight: 600;
      line-height: 1.45;
    }

    .q-num {
      color: var(--aurora-teal);
      font-variant-numeric: tabular-nums;
      flex-shrink: 0;
    }

    .submit-row {
      display: flex;
      gap: 0.75rem;
      margin-top: 1.1rem;
    }

    button.primary {
      flex: 1;
      padding: 0.85rem 1.25rem;
      border: 0;
      border-radius: 12px;
      font-size: 1rem;
      font-weight: 700;
      color: #041016;
      background: linear-gradient(135deg, var(--aurora-teal), var(--aurora-blue));
      cursor: pointer;
      transition: transform 0.12s ease, filter 0.15s ease;
    }

    button.primary:hover {
      filter: brightness(1.08);
      transform: translateY(-1px);
    }

    .summary-banner {
      margin-top: 1.5rem;
      padding: 1.25rem 1.4rem;
      border-radius: 16px;
      border: 1px solid rgba(45, 212, 191, 0.35);
      background: linear-gradient(135deg, rgba(45, 212, 191, 0.14), rgba(168, 85, 247, 0.14));
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.75rem;
    }

    .score-big {
      font-size: 1.65rem;
      font-weight: 800;
    }

    .result-item {
      border-left: 4px solid var(--ok);
      padding-left: 0.85rem;
      margin-top: 0.65rem;
      font-size: 0.92rem;
    }

    .result-item.wrong {
      border-left-color: var(--bad);
    }

    .tag-ok { color: var(--ok); font-weight: 700; }
    .tag-bad { color: var(--bad); font-weight: 700; }

    h2 {
      margin: 2.2rem 0 0.85rem;
      font-size: 1.15rem;
      letter-spacing: -0.01em;
    }

    .history-list {
      list-style: none;
      padding: 0;
      margin: 0;
      display: grid;
      gap: 0.55rem;
    }

    .history-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 0.8rem 1rem;
      font-size: 0.92rem;
    }

    .history-sub {
      color: var(--muted);
      font-size: 0.82rem;
    }

    .score-pill {
      font-weight: 700;
      color: var(--aurora-teal);
      white-space: nowrap;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <div>
        <div class="badge">Kenya CBE • Grade 9</div>
        <h1>QuizLoop</h1>
        <p class="subtitle">Interactive revision across all 9 Junior School learning areas.</p>
      </div>
    </div>

    <div class="toolbar">
      <div class="field-group">
        <label for="subject">Choose Subject</label>
        <select id="subject" onchange="loadQuiz()"></select>
      </div>
      <div class="meta-pill" id="progressPill">0 / 0 answered</div>
    </div>

    <form id="quizForm" onsubmit="submitQuiz(event)"></form>
    <div id="output"></div>

    <h2>Recent Scores</h2>
    <ul class="history-list" id="history"></ul>
  </div>

  <script>
    let currentQuestions = [];

    function updateProgress() {
      const inputs = [...document.querySelectorAll('input[name="ans"]')];
      const filled = inputs.filter(el => el.value.trim().length > 0).length;
      document.getElementById('progressPill').textContent = `${filled} / ${inputs.length} answered`;
    }

    async function init() {
      const res = await fetch('/api/subjects');
      const subjects = await res.json();
      const sel = document.getElementById('subject');
      sel.innerHTML = Object.entries(subjects)
        .map(([k, v]) => `<option value="${k}">${v.name} (${v.count})</option>`)
        .join('');
      await loadQuiz();
      await loadHistory();
    }

    async function loadQuiz() {
      const key = document.getElementById('subject').value;
      const res = await fetch(`/api/quiz/${key}`);
      const data = await res.json();
      currentQuestions = data.questions;

      const form = document.getElementById('quizForm');
      form.innerHTML = currentQuestions.map((q, i) => `
        <div class="card">
          <div class="q-head">
            <span><span class="q-num">Q${i + 1}.</span> ${q.q}</span>
          </div>
          <input type="text" name="ans" placeholder="Type your answer..." required autocomplete="off" oninput="updateProgress()" />
        </div>
      `).join('') + `
        <div class="submit-row">
          <button class="primary" type="submit">Submit Quiz</button>
        </div>
      `;

      document.getElementById('output').innerHTML = '';
      updateProgress();
    }

    async function submitQuiz(e) {
      e.preventDefault();
      const key = document.getElementById('subject').value;
      const answers = [...document.querySelectorAll('input[name="ans"]')].map(el => el.value);

      const res = await fetch('/api/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject_key: key, answers })
      });
      const data = await res.json();

      const breakdown = (data.results || []).map((r, i) => `
        <div class="result-item ${r.correct ? '' : 'wrong'}">
          <div><strong>Q${i + 1}:</strong> ${r.q} — <span class="${r.correct ? 'tag-ok' : 'tag-bad'}">${r.correct ? 'Correct' : 'Check Answer'}</span></div>
          <div class="history-sub">Your answer: ${r.your_answer || '(blank)'}${r.correct ? '' : ` • Expected: ${r.expected}`}</div>
        </div>
      `).join('');

      document.getElementById('output').innerHTML = `
        <div class="summary-banner">
          <div>
            <div class="history-sub">${data.entry.subject}</div>
            <div class="score-big">${data.entry.score} / ${data.entry.total} (${data.entry.percentage}%)</div>
          </div>
          <div class="meta-pill">Saved to history</div>
        </div>
        <div class="card" style="margin-top: 0.75rem;">
          ${breakdown}
        </div>
      `;

      await loadHistory();
    }

    async function loadHistory() {
      const res = await fetch('/api/history');
      const rows = await res.json();
      const list = document.getElementById('history');

      if (!rows.length) {
        list.innerHTML = `<li class="history-item"><span class="history-sub">No attempts yet — submit a quiz above to record your first score.</span></li>`;
        return;
      }

      list.innerHTML = rows.slice(-10).reverse().map(r => `
        <li class="history-item">
          <div>
            <div><strong>${r.subject}</strong></div>
            <div class="history-sub">${r.date}</div>
          </div>
          <div class="score-pill">${r.score}/${r.total} (${r.percentage}%)</div>
        </li>
      `).join('');
    }

    init();
  </script>
</body>
</html>
"""


@app.get("/api/subjects")
def get_subjects():
    return {k: {"name": v["name"], "count": len(v["questions"])} for k, v in SUBJECTS.items()}


@app.get("/api/quiz/{subject_key}")
def get_quiz(subject_key: str):
    if subject_key not in SUBJECTS:
        raise HTTPException(status_code=404, detail="Subject not found")
    return {
        "name": SUBJECTS[subject_key]["name"],
        "questions": [{"q": item["q"]} for item in SUBJECTS[subject_key]["questions"]],
    }


@app.post("/api/submit")
def submit_quiz(payload: SubmitPayload):
    if payload.subject_key not in SUBJECTS:
        raise HTTPException(status_code=404, detail="Subject not found")
    return grade_quiz(payload.subject_key, payload.answers)


@app.get("/api/history")
def get_history():
    return load_history()
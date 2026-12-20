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
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>QuizLoop — Grade 9 CBE</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; }
    .card { border: 1px solid #ddd; border-radius: 10px; padding: 1rem; margin: 1rem 0; }
    button { padding: 0.6rem 1rem; border-radius: 8px; border: 0; background: #111; color: #fff; cursor: pointer; }
    input { width: 100%; padding: 0.5rem; margin-top: 0.4rem; box-sizing: border-box; }
  </style>
</head>
<body>
  <h1>QuizLoop</h1>
  <label>Subject:
    <select id="subject" onchange="loadQuiz()"></select>
  </label>
  <form id="quizForm" onsubmit="submitQuiz(event)"></form>
  <div id="output"></div>
  <h2>Recent Scores</h2>
  <ul id="history"></ul>

  <script>
    let currentQuestions = [];

    async function init() {
      const res = await fetch('/api/subjects');
      const subjects = await res.json();
      const sel = document.getElementById('subject');
      sel.innerHTML = Object.entries(subjects)
        .map(([k, v]) => `<option value="${k}">${v.name}</option>`).join('');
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
          <div><strong>Q${i + 1}:</strong> ${q.q}</div>
          <input name="ans" required autocomplete="off" />
        </div>
      `).join('') + '<button type="submit">Submit Quiz</button>';
      document.getElementById('output').innerHTML = '';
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
      document.getElementById('output').innerHTML = `
        <div class="card">
          <strong>Score: ${data.entry.score}/${data.entry.total} (${data.entry.percentage}%)</strong>
        </div>`;
      await loadHistory();
    }

    async function loadHistory() {
      const res = await fetch('/api/history');
      const rows = await res.json();
      document.getElementById('history').innerHTML = rows.slice(-10).reverse()
        .map(r => `<li>${r.date} — ${r.subject}: ${r.score}/${r.total} (${r.percentage}%)</li>`).join('');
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
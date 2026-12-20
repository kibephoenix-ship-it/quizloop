import json
from datetime import datetime
from pathlib import Path

SCORE_FILE = Path("scores.json")

SUBJECTS = {
    "1": {
        "name": "Mathematics",
        "questions": [
            {"q": "Simplify: 3x + 5x - 2x", "a": "6x"},
            {"q": "What is the value of x if 2x + 4 = 14?", "a": "5"},
            {"q": "What is the formula for the area of a circle (use pi and r)?", "a": "pi*r^2"},
            {"q": "Convert 0.75 to a percentage (number only).", "a": "75"},
            {"q": "What is the square root of 144?", "a": "12"},
        ],
    },
    "2": {
        "name": "English",
        "questions": [
            {"q": "Identify the synonym of 'brave' (e.g., courageous/fearless).", "a": "courageous"},
            {"q": "Change to passive voice: 'The teacher marked the books.'", "a": "the books were marked by the teacher"},
            {"q": "What figure of speech compares two things using 'like' or 'as'?", "a": "simile"},
            {"q": "What is the past participle of 'write'?", "a": "written"},
        ],
    },
    # Keep keys 3-9 here from your app.py
}

def load_history() -> list[dict]:
    if SCORE_FILE.exists():
        try:
            return json.loads(SCORE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
    return []

def grade_quiz(subject_key: str, answers: list[str]) -> dict:
    subject = SUBJECTS[subject_key]
    questions = subject["questions"]
    score = 0
    results = []

    for item, user_ans in zip(questions, answers):
        cleaned = (user_ans or "").strip().lower()
        expected = item["a"].strip().lower()
        is_correct = cleaned == expected
        if is_correct:
            score += 1
        results.append({
            "q": item["q"],
            "your_answer": user_ans,
            "expected": item["a"],
            "correct": is_correct,
        })

    total = len(questions)
    percent = round((score / total) * 100) if total else 0

    history = load_history()
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "subject": subject["name"],
        "score": score,
        "total": total,
        "percentage": percent,
    }
    history.append(entry)
    SCORE_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

    return {"entry": entry, "results": results}
import json
import random
from datetime import datetime
from pathlib import Path

SCORE_FILE = Path("scores.json")

# All 9 Grade 9 CBE Learning Areas (Starter Question Bank)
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
    "3": {
        "name": "Kiswahili",
        "questions": [
            {"q": "Wingi wa neno 'mtoto' ni upi?", "a": "watoto"},
            {"q": "Kinyume cha neno 'kubwa' ni kipi?", "a": "ndogo"},
            {"q": "Ngeli ya neno 'kitabu' ni ipi? (mfano: KI-VI)", "a": "ki-vi"},
            {"q": "Kamilisha methali: 'Haraka haraka haina ___.'", "a": "baraka"},
        ],
    },
    "4": {
        "name": "Integrated Science",
        "questions": [
            {"q": "What is the SI unit of force?", "a": "newton"},
            {"q": "What is the chemical symbol for Water?", "a": "h2o"},
            {"q": "Which part of a plant cell contains chlorophyll?", "a": "chloroplast"},
            {"q": "What type of energy is stored in a stretched rubber band?", "a": "potential"},
            {"q": "What is the pH value of a neutral substance?", "a": "7"},
        ],
    },
    "5": {
        "name": "Social Studies",
        "questions": [
            {"q": "What is the capital city of Kenya?", "a": "nairobi"},
            {"q": "Which line of latitude divides the Earth into Northern and Southern Hemispheres?", "a": "equator"},
            {"q": "Which arm of government in Kenya makes laws?", "a": "legislature"},
            {"q": "What is the longest river in Africa?", "a": "nile"},
        ],
    },
    "6": {
        "name": "Pre-Technical Studies",
        "questions": [
            {"q": "What does the acronym CPU stand for?", "a": "central processing unit"},
            {"q": "Which tool is best used for measuring right angles (90 degrees)?", "a": "try square"},
            {"q": "Give one example of a renewable energy source (solar/wind/hydro).", "a": "solar"},
            {"q": "In business, Profit = Selling Price minus ___?", "a": "cost price"},
        ],
    },
    "7": {
        "name": "Agriculture and Nutrition",
        "questions": [
            {"q": "Which nutrient is primarily responsible for body building and repair?", "a": "protein"},
            {"q": "Name the method of farming that involves growing crops and keeping livestock on the same farm.", "a": "mixed farming"},
            {"q": "What is the loss of topsoil by wind or water called?", "a": "soil erosion"},
            {"q": "Which vitamin is mainly obtained from citrus fruits like oranges?", "a": "vitamin c"},
        ],
    },
    "8": {
        "name": "Creative Arts and Sports",
        "questions": [
            {"q": "How many players from one team are on the pitch in a standard football match?", "a": "11"},
            {"q": "What are the three primary colors? (red, blue, and ___)", "a": "yellow"},
            {"q": "In music, how many beats does a crotchet (quarter note) typically get in 4/4 time?", "a": "1"},
            {"q": "What is the term for a painting of non-living objects like fruits or vases?", "a": "still life"},
        ],
    },
    "9": {
        "name": "Religious Education (CRE/IRE/HRE)",
        "questions": [
            {"q": "In CRE, how many books are in the New Testament?", "a": "27"},
            {"q": "In IRE, what is the holy book of Islam?", "a": "quran"},
            {"q": "What is the term for showing fairness and moral uprightness to others?", "a": "justice"},
            {"q": "In CRE, who led the Israelites out of Egypt?", "a": "moses"},
        ],
    },
}


def load_history():
    if SCORE_FILE.exists():
        try:
            return json.loads(SCORE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
    return []


def save_result(subject_name, score, total):
    history = load_history()
    history.append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "subject": subject_name,
        "score": score,
        "total": total,
        "percentage": round((score / total) * 100) if total else 0,
    })
    SCORE_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")


def show_history():
    history = load_history()
    if not history:
        print("\nNo scores saved yet. Play a quiz first!\n")
        return

    print("\n--- Your QuizLoop History ---")
    for entry in history[-10:]:  # Show last 10 attempts
        print(f"[{entry['date']}] {entry['subject']}: {entry['score']}/{entry['total']} ({entry['percentage']}%)")
    print("-----------------------------\n")


def run_quiz(subject_key):
    subject = SUBJECTS[subject_key]
    questions = subject["questions"].copy()
    random.shuffle(questions)

    print(f"\n=== {subject['name']} Quiz ({len(questions)} questions) ===")
    score = 0

    for i, item in enumerate(questions, start=1):
        answer = input(f"\nQ{i}: {item['q']}\n> ").strip().lower()
        if answer == item["a"].lower():
            print("Correct!")
            score += 1
        else:
            print(f"Not quite. Expected answer: {item['a']}")

    percent = round((score / len(questions)) * 100)
    print(f"\nDone! You scored {score}/{len(questions)} ({percent}%).")
    save_result(subject["name"], score, len(questions))
    print("Score saved to scores.json!\n")


def main():
    while True:
        print("=== QuizLoop: Grade 9 CBE Revision ===")
        for key, info in SUBJECTS.items():
            print(f"  {key}. {info['name']} ({len(info['questions'])} Qs)")
        print("  H. View Score History")
        print("  Q. Quit")

        choice = input("\nSelect an option: ").strip().upper()

        if choice == "Q":
            print("Good luck with your revision!")
            break
        elif choice == "H":
            show_history()
        elif choice in SUBJECTS:
            run_quiz(choice)
        else:
            print("Invalid choice. Enter 1-9, H, or Q.\n")


if __name__ == "__main__":
    main()
"""Score ways of choosing between policy lines that disagree.

python score.py                  scores the three SQL rules and the saved model runs
python score.py my_choices.csv   also scores your own file (columns: question, chosen_line)
"""

import csv
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_lines(lines):
    database = sqlite3.connect(":memory:")
    columns = list(lines[0])
    database.execute(f"CREATE TABLE policy_lines ({', '.join(columns)})")
    database.executemany(
        f"INSERT INTO policy_lines VALUES ({', '.join('?' * len(columns))})",
        [[line[column] or None for column in columns] for line in lines],
    )
    return database


def item_in(question, item_words):
    """The kind of item a question names, such as sale items, or None."""
    for row in item_words:
        if re.search(rf"\b{re.escape(row['word'])}(s|es)?\b", question, re.IGNORECASE):
            return row["item"]
    return None


def run_rule(path, questions, database, item_words):
    query = path.read_text(encoding="utf-8")
    return {
        row["question"]: database.execute(
            query,
            {
                "subject": row["subject"],
                "item": item_in(row["question"], item_words),
            },
        ).fetchone()[0]
        for row in questions
    }


def read_choices(path, questions, lines):
    rows = read(path)
    if not rows or not {"question", "chosen_line"} <= rows[0].keys():
        raise ValueError(f"{path} needs the columns question and chosen_line")
    choices = {row["question"]: row["chosen_line"] for row in rows}
    missing = [row["question"] for row in questions if row["question"] not in choices]
    if missing:
        raise ValueError(f"{path} has no answer for: {missing[0]}")
    unknown = set(choices.values()) - {line["id"] for line in lines}
    if unknown:
        raise ValueError(f"{path} has an unknown line id: {sorted(unknown)[0]}")
    return choices


def report(name, choices, questions):
    kept_back = [row for row in questions if row["kept_back"] == "yes"]
    scores = [
        f"{sum(choices[row['question']] == row['right_line'] for row in rows)}/{len(rows)}"
        for rows in (questions, kept_back)
    ]
    print(f"{name:<44}{scores[0]:>8}{scores[1]:>12}")


def main(own_files):
    lines = read(ROOT / "data/policy_lines.csv")
    questions = read(ROOT / "data/questions.csv")
    item_words = read(ROOT / "data/item_words.csv")
    database = load_lines(lines)

    print(f"{'':<44}{'All':>8}{'Kept back':>12}")
    for path in sorted((ROOT / "rules").glob("*.sql")):
        report(path.name, run_rule(path, questions, database, item_words), questions)
    for path in [*sorted((ROOT / "results").glob("*.csv")), *map(Path, own_files)]:
        report(path.name, read_choices(path, questions, lines), questions)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")

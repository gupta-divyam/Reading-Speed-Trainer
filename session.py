import random
import re


quizzes = [
    [
        ("Where did Mira start her library?", "A bus shelter", "A school", "An attic"),
        ("When was the box empty?", "By noon", "By sunset", "The next morning"),
        ("Why was the new shelf low?", "For children", "To fit the box", "For seating"),
    ],
    [
        ("When are seeds collected?", "Autumn", "Spring", "Winter"),
        ("Where do neighbors trade seeds?", "At school", "At the park", "At a farm"),
        ("How many gardens grew yellow beans?", "Six", "Four", "Ten"),
    ],
    [
        ("What color was the canoe?", "Red", "Green", "Yellow"),
        ("When did they set off?", "At dawn", "At noon", "At dusk"),
        ("What did Ben's niece do on the way home?", "Drew a picture", "Caught a fish", "Slept"),
    ],
]


def make_quiz(text):
    words = text.split()
    positions = {}
    for i, word in enumerate(words):
        match = re.search(r"\w.*\w", word)
        if not match:
            continue
        name = match.group().lower()
        if 3 <= len(name) <= 24 and name not in positions:
            positions[name] = i

    pool = sorted(positions)
    if len(pool) < 3:
        return []

    quiz = []
    for answer in random.sample(pool, 3):
        i = positions[answer]
        before = " ".join(words[max(0, i - 5):i])
        after = " ".join(words[i + 1:i + 6])
        if len(before) > 45:
            before = "…" + before[-45:]
        if len(after) > 45:
            after = after[:45] + "…"
        line = f"{before} ____ {after}".strip()
        others = pool.copy()
        others.remove(answer)
        a, b = random.sample(others, 2)
        question = "Which word is missing?\n" + line
        quiz.append((question, answer, a, b))
    return quiz


def calculate(count, seconds):
    if seconds <= 0:
        return 0
    return round(count * 60 / seconds)

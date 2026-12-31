# /// script
# dependencies = ["requests"]
# ///
import json
import math
import os
from pathlib import Path
import requests

HEADERS = {"Authorization": "Bearer " + os.environ["AI_KEY"]}


def embed(texts):
    """Turn each text into a list of numbers that stands for its meaning."""
    reply = requests.post(
        os.environ["AI_EMBED_URL"],
        headers=HEADERS,
        json={"model": os.environ["AI_EMBED_MODEL"], "input": texts},
        timeout=120,
    )
    reply.raise_for_status()
    return [item["embedding"] for item in reply.json()["data"]]


def closeness(a, b):
    """Higher means closer in meaning."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


# 0. Get ready: one part per CV. Done once, then saved.
cvs = Path("cvs.txt").read_text(encoding="utf-8").strip().split("\n---\n")
saved = Path("cvs_index.json")
if not saved.exists():
    saved.write_text(json.dumps(embed(cvs)))
numbers = json.loads(saved.read_text())

question = input("Your question: ")

# 1. Find: the 15 closest CVs
q = embed([question])[0]
ranked = sorted(zip(cvs, numbers), key=lambda pair: closeness(q, pair[1]), reverse=True)
found = [cv for cv, _ in ranked[:15]]
print("Found:", ", ".join(cv.split("\n")[0] for cv in found))

# 2. Add: put the CVs and the question together
message = "CVs:\n" + "\n\n".join(found) + "\n\nQuestion: " + question

# 3. Answer
reply = requests.post(
    os.environ["AI_URL"],
    headers=HEADERS,
    json={
        "model": os.environ["AI_MODEL"],
        "messages": [
            {"role": "system", "content": "Answer only from these CVs. Give the CV number for each fact. If the answer is not there, say so."},
            {"role": "user", "content": message},
        ],
    },
    timeout=60,
)
reply.raise_for_status()
print(reply.json()["choices"][0]["message"]["content"])

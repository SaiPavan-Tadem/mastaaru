# /// script
# dependencies = ["requests"]
# ///
import os
from pathlib import Path
import requests

cv = Path("cv.txt").read_text(encoding="utf-8")
question = input("Your question: ")

reply = requests.post(
    os.environ["AI_URL"],
    headers={"Authorization": "Bearer " + os.environ["AI_KEY"]},
    json={
        "model": os.environ["AI_MODEL"],
        "messages": [
            {"role": "system", "content": "Answer only from the CV. If the answer is not there, say: Not in the CV."},
            {"role": "user", "content": "CV:\n" + cv + "\n\nQuestion: " + question},
        ],
    },
    timeout=60,
)
reply.raise_for_status()
print(reply.json()["choices"][0]["message"]["content"])

# /// script
# dependencies = ["requests"]
# ///
import os
import requests

reply = requests.post(
    os.environ["AI_URL"],
    headers={"Authorization": "Bearer " + os.environ["AI_KEY"]},
    json={
        "model": os.environ["AI_MODEL"],
        "messages": [
            {"role": "system", "content": "You help a recruiter. Answer in one short sentence."},
            {"role": "user", "content": "What is a CV?"},
        ],
    },
    timeout=60,
)
reply.raise_for_status()
print(reply.json()["choices"][0]["message"]["content"])

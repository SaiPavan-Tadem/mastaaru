# /// script
# dependencies = ["requests"]
# ///
import json
import os
import requests

reply = requests.post(
    os.environ["AI_URL"],
    headers={"Authorization": "Bearer " + os.environ["AI_KEY"]},
    json={
        "model": os.environ["AI_MODEL"],
        "stream": True,
        "messages": [{"role": "user", "content": "In 80 words, how do I write a good CV?"}],
    },
    stream=True,
    timeout=60,
)
reply.raise_for_status()

for line in reply.iter_lines():
    text = line.decode("utf-8")
    if not text.startswith("data: ") or text == "data: [DONE]":
        continue
    choices = json.loads(text[6:]).get("choices")
    if choices:
        print(choices[0]["delta"].get("content") or "", end="", flush=True)
print()

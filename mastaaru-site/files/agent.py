# /// script
# dependencies = ["requests"]
# ///
import json
import os
import re
from pathlib import Path
import requests

cvs = Path("cvs.txt").read_text(encoding="utf-8").strip().split("\n---\n")


def count_cvs(word):
    """The tool: count the CVs that contain a whole word."""
    whole_word = r"\b" + re.escape(word) + r"\b"
    return sum(bool(re.search(whole_word, cv, re.IGNORECASE)) for cv in cvs)


tools = [{
    "type": "function",
    "function": {
        "name": "count_cvs",
        "description": "Count how many of the 100 CVs contain a word.",
        "parameters": {
            "type": "object",
            "properties": {"word": {"type": "string"}},
            "required": ["word"],
        },
    },
}]

messages = [{"role": "user", "content": input("Your question: ")}]

for step in range(5):  # never more than 5 steps
    reply = requests.post(
        os.environ["AI_URL"],
        headers={"Authorization": "Bearer " + os.environ["AI_KEY"]},
        json={"model": os.environ["AI_MODEL"], "messages": messages, "tools": tools},
        timeout=60,
    )
    reply.raise_for_status()
    answer = reply.json()["choices"][0]["message"]
    messages.append(answer)

    if not answer.get("tool_calls"):  # no tool needed: we are done
        print(answer["content"])
        break

    for call in answer["tool_calls"]:  # the model asks, our code runs it
        word = json.loads(call["function"]["arguments"])["word"]
        result = count_cvs(word)
        print(f"[tool] count_cvs({word}) = {result}")
        messages.append({"role": "tool", "tool_call_id": call["id"], "content": str(result)})
else:
    print("Stopped after 5 steps.")

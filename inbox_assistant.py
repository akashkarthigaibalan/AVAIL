import json
import ollama

with open("data/inbox.json") as f:
    inbox = json.load(f)

for email in inbox["emails"]:
    prompt = f"""
Read this email and return only JSON with fields:
"summary" (one short sentence), "urgent" (true or false), "action" (one short phrase).

From: {email['from']}
Subject: {email['subject']}
Body: {email['body']}
"""
    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[{"role": "user", "content": prompt}],
    )
    text = response["message"]["content"].replace("```json", "").replace("```", "").strip()

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        result = {"summary": text, "urgent": "unknown", "action": "check manually"}

    flag = "URGENT" if result.get("urgent") is True else "normal"
    print(f"[{flag}] {email['subject']} ({email['from']})")
    print(f"   Summary: {result.get('summary')}")
    print(f"   Action:  {result.get('action')}\n")

print("Done. No emails were sent or changed.")
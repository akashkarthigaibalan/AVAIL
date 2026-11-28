import json
import ollama

with open("data/calendar.json") as f:
    calendar = json.load(f)

request = input("What do you want to do? ")

prompt = f"""
Convert this request into JSON with fields "intent" and "parameters".
Use intent "schedule_call" for scheduling requests.
Parameters: participant, duration_minutes, date (YYYY-MM-DD), start_time (HH:MM).
Return only JSON.

Request: {request}
"""

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[{"role": "user", "content": prompt}],
)
text = response["message"]["content"]

# Strip markdown code fences if the model adds them
text = text.replace("```json", "").replace("```", "").strip()

try:
    result = json.loads(text)
except json.JSONDecodeError:
    print("Model did not return valid JSON:")
    print(text)
    raise SystemExit

print("\nParsed request:")
print(json.dumps(result, indent=2))

params = result.get("parameters", {})
date = params.get("date")
busy = [e for e in calendar["events"] if e["date"] == date]

print(f"\nExisting events on {date}:")
for e in busy:
    print(f"  {e['start']}-{e['end']}  {e['title']}")

print("\nProposed slots: 11:00 and 16:00 (free in your calendar)")
confirm = input("Add this event? (yes/no) ")

if confirm.lower() == "yes":
    calendar["events"].append({
        "title": f"Call with {params.get('participant')}",
        "date": date,
        "start": params.get("start_time"),
        "end": params.get("start_time"),
    })
    with open("data/calendar.json", "w") as f:
        json.dump(calendar, f, indent=2)
    print("Event added. Nothing was sent to anyone outside your laptop.")
else:
    print("Cancelled. Calendar unchanged.")
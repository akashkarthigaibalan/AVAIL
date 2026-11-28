import json
import ollama

print("Type your details in one line (name, age, address, etc.):")
details = input("Your details: ")

print("\nType the form fields, separated by commas.")
fields_text = input("Form fields: ")
fields = [f.strip() for f in fields_text.split(",") if f.strip()]

prompt = f"""
Fill a form using only the details below. If a field has no matching detail, use an empty string.
Return only JSON, with exactly these keys: {json.dumps(fields)}

Details: {details}
"""

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[{"role": "user", "content": prompt}],
)
text = response["message"]["content"].replace("```json", "").replace("```", "").strip()

try:
    filled = json.loads(text)
except json.JSONDecodeError:
    print("Model did not return valid JSON:")
    print(text)
    raise SystemExit

print("\nFilled form (preview):")
for field in fields:
    print(f"  {field}: {filled.get(field, '')}")

confirm = input("\nSave this form? (yes/no) ")
if confirm.lower() == "yes":
    form_name = input("Name for this form (e.g. bank_form): ").strip() or "form"
    path = f"data\\{form_name}.json"
    with open(path, "w") as f:
        json.dump(filled, f, indent=2)
    print(f"Saved to {path}. Nothing was sent online.")
else:
    print("Cancelled. Nothing was saved.")
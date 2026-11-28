import html as htmllib
import json
import re
import urllib.request

FORM_ID = re.compile(r"/forms/d/e/([A-Za-z0-9_-]+)")
LOAD = re.compile(r"FB_PUBLIC_LOAD_DATA_\s*=\s*(.*?);\s*</script>", re.S)
TITLE = re.compile(r'<meta property="og:title" content="([^"]*)"')


def read_form(link):
    m = FORM_ID.search(link)
    if not m:
        raise ValueError(f"This is not a Google Form link: {link}")
    fid = m.group(1)
    url = f"https://docs.google.com/forms/d/e/{fid}/viewform"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="ignore")

    found = LOAD.search(page)
    if not found:
        raise ValueError("Could not read this form. Check that it is public and accepting responses.")
    items = json.loads(found.group(1))[1][1] or []

    title_match = TITLE.search(page)
    title = htmllib.unescape(title_match.group(1)) if title_match else "Google Form"

    questions = []
    for item in items:
        if len(item) < 5 or not item[4] or len(item[4]) != 1:
            continue
        label = (item[1] or "").strip()
        entry = item[4][0]
        if not label or not entry or entry[0] is None:
            continue
        options = []
        if len(entry) > 1 and entry[1]:
            options = [o[0] for o in entry[1] if o and o[0]]
        questions.append({
            "entry": str(entry[0]),
            "label": label,
            "required": bool(entry[2]) if len(entry) > 2 else False,
            "options": options,
        })
    return {"form_id": fid, "title": title, "questions": questions}
import datetime
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

BASE = Path(__file__).resolve().parent
CREDS = BASE / "credentials.json"
TOKEN = BASE / "token.json"
SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def get_service():
    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN.write_text(creds.to_json())
    return build("calendar", "v3", credentials=creds)


def events_on(date_str):
    service = get_service()
    start = datetime.datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=IST)
    end = start + datetime.timedelta(days=1)
    res = service.events().list(
        calendarId="primary",
        timeMin=start.isoformat(),
        timeMax=end.isoformat(),
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    out = []
    for e in res.get("items", []):
        if "dateTime" in e["start"]:
            s = datetime.datetime.fromisoformat(e["start"]["dateTime"]).astimezone(IST)
            f = datetime.datetime.fromisoformat(e["end"]["dateTime"]).astimezone(IST)
            s_txt, f_txt = s.strftime("%H:%M"), f.strftime("%H:%M")
            if s.date() < start.date():
                s_txt = "00:00"
        else:
            s_txt, f_txt = "00:00", "24:00"
        out.append({"id": e["id"], "title": e.get("summary", "(no title)"),
                    "start": s_txt, "end": f_txt})
    return out


def add_event(title, date_str, start_hhmm, end_hhmm):
    service = get_service()
    body = {
        "summary": title,
        "start": {"dateTime": f"{date_str}T{start_hhmm}:00", "timeZone": "Asia/Kolkata"},
        "end": {"dateTime": f"{date_str}T{end_hhmm}:00", "timeZone": "Asia/Kolkata"},
    }
    return service.events().insert(calendarId="primary", body=body).execute()


def delete_event(event_id):
    get_service().events().delete(calendarId="primary", eventId=event_id).execute()
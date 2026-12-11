"""Public discovery shortlist: links only, never automatic verification."""
import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit

TRUSTED = {
    "European Youth Portal": ("youth.europa.eu", r"/solidarity/opportunity/\d+_en/?"),
    "SALTO Youth": ("www.salto-youth.net", r"/tools/european-training-calendar/training/[^/]+\.\d+/?"),
}
EXCLUDED = re.compile(r"\b(?:vacancy|job opening|staff only|organisations only|organizations only|online only|webinar)\b", re.I)


def shortlist(rows, approved, today=None, now=None):
    today = today or date.today()
    now = now or datetime.now(timezone.utc)
    known = {x["url"].rstrip("/") for x in approved}
    output = []
    for x in rows:
        try:
            title, url = x["title"], x["url"]
            host, path = TRUSTED[x["source"]]
            u = urlsplit(url)
            if u.scheme != "https" or u.netloc != host or not re.fullmatch(path, u.path) or u.query or u.fragment:
                continue
            if url.rstrip("/") in known or EXCLUDED.search(title):
                continue
            if x.get("detail_status") != "ok" or x.get("deadline_status") != "current_hint" or x.get("score", 0) < 60:
                continue
            deadline = date.fromisoformat(x["deadline_hint"])
            checked = datetime.fromisoformat(x["checked_at"])
            if deadline <= today or checked > now or now - checked > timedelta(days=2):
                continue
            if x.get("deadline_candidates") != [deadline.isoformat()]:
                continue
            if not {"students", "greece", "mobility"}.issubset(x.get("signals", [])):
                continue
            if not ({"theatre", "arts"} & set(x.get("signals", []))):
                continue
            if not x.get("eligibility_hint") or not x.get("funding_hint"):
                continue
            output.append({"title": title[:250], "url": url, "source": x["source"],
                           "deadline_hint": deadline.isoformat(), "checked_at": checked.isoformat(),
                           "category_hint": x.get("category_hint", "other"), "status": "automatic_unverified"})
            known.add(url.rstrip("/"))
        except (KeyError, TypeError, ValueError):
            continue
    return sorted(output, key=lambda x: x["deadline_hint"])[:30]

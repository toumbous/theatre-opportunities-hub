"""Public discovery shortlist: links only, never automatic verification."""
import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit

TRUSTED = {
    "European Youth Portal": ("youth.europa.eu", r"/solidarity/opportunity/\d+_en/?"),
    "On the Move": ("on-the-move.org", r"/news/[^/]+/?"),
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
            if x.get("detail_status") != "ok" or x.get("deadline_status") != "current_hint" or x.get("student_score", 0) < 65 or x.get("student_rule_version") != 2:
                continue
            deadline = date.fromisoformat(x["deadline_hint"])
            checked = datetime.fromisoformat(x["checked_at"])
            if deadline <= today or checked > now or now - checked > timedelta(days=2):
                continue
            if x.get("deadline_candidates") != [deadline.isoformat()]:
                continue
            if x.get("audience_hint") != "undergraduate" or not x.get("greece_hint") or not x.get("mobility_hint") or not x.get("funding_signal") or x.get("subject_score", 0) < 12:
                continue
            if not x.get("eligibility_hint") or not x.get("funding_hint"):
                continue
            output.append({"title": title[:250], "url": url, "source": x["source"],
                           "deadline_hint": deadline.isoformat(), "checked_at": checked.isoformat(),
                           "category_hint": x.get("category_hint", "other"), "audiences": ["undergraduate"], "student_score": x["student_score"], "status": "automatic_unverified"})
            known.add(url.rstrip("/"))
        except (KeyError, TypeError, ValueError):
            continue
    return sorted(output, key=lambda x: (-x["student_score"], x["deadline_hint"]))[:30]

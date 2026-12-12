"""Public discovery shortlist: links only, never automatic verification."""
import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit
from crosscheck import reconcile, title_key as normalized_title, SECONDARY, canonical

TRUSTED = {
    "Swipe Europe": ("swipeeurope.org", r"/call/[^/]+/?"),
    "Γραφείο Διασύνδεσης ΔΠΘ": ("euraxess.duth.gr", r"/portal/?"),
    "United Societies of Balkans": ("www.usbngo.gr", r"/youth-move/[^/]+/?"),
    "You in Europe": ("youineurope.gr", r"/[^/]+/?"),
    "U.Grow": ("u-grow.gr", r"/(?:el/)?[^/]+/?"),
    "Imagine Heritage": ("imagineheritage.com", r"/20\d{2}/\d{2}/\d{2}/[^/]+/?"),
    "CET Platform Hellas": ("cetplatformgr.com", r"/20\d{2}/\d{2}/\d{2}/[^/]+/?"),
    "CIVIS ΕΚΠΑ": ("www.interel.uoa.gr", r"/anakoinoseis_kai_ekdiloseis/proboli_anakoinosis/[^/]+/?"),
    "ForesTEEN": ("teentheatrenetwork.eu", r"/en/post/[^/]+/\d+/?"),
    "Eurodesk": ("programmes.eurodesk.eu", r"/(?:[a-z]{2}/)?programme/\d+(?:/[a-z]{2})?/?"),
    "CIVIS Agora": ("civis-agora.widening.eu", r"/offering/\d+/\d+/?"),
    "European Youth Portal": ("youth.europa.eu", r"/solidarity/opportunity/\d+(?:_en)?/?"),
    "Hellenic Youth Participation": ("hellenicyouthparticipation.com", r"/opportunity\.php"),
    "On the Move": ("on-the-move.org", r"/news/[^/]+/?"),
    "SALTO Youth": ("www.salto-youth.net", r"/tools/european-training-calendar/training/[^/]+\.\d+/?"),
}
EXCLUDED = re.compile(r"\b(?:vacancy|job opening|staff only|organisations only|organizations only|online only|webinar)\b", re.I)


def shortlist(rows, approved, today=None, now=None):
    today = today or date.today()
    now = now or datetime.now(timezone.utc)
    known = {x["url"].rstrip("/") for x in approved}
    output = []
    title_keys = {(normalized_title(x.get("title","")), x.get("deadline")) for x in approved}
    primary_public=set()
    for x in reconcile(rows,now):
        try:
            if x.get("closed_hint") or x.get("crosscheck_status")=="conflict": continue
            title, url = x["title"], x["url"]
            host, path = TRUSTED[x["source"]]
            u = urlsplit(url)
            if u.scheme != "https" or u.netloc != host or not re.fullmatch(path, u.path) or u.fragment or (not re.fullmatch(r"Opportunity_id=\d+", u.query) if x["source"] == "Hellenic Youth Participation" else (not re.fullmatch(r"q=node%2[Ff]\d+",u.query) if x["source"]=="Γραφείο Διασύνδεσης ΔΠΘ" else bool(u.query))):
                continue
            if url.rstrip("/") in known or EXCLUDED.search(title) or re.fullmatch(r"(?:Eurodesk|CIVIS Agora|European Youth Portal) opportunity [\d-]+",title):
                continue
            if x.get("detail_status") != "ok" or x.get("deadline_status") != "current_hint" or x.get("student_score", 0) < 55 or x.get("student_rule_version") != 3:
                continue
            deadline = date.fromisoformat(x["deadline_hint"])
            checked = datetime.fromisoformat(x["checked_at"])
            if deadline < today or checked > now or now - checked > timedelta(days=2):
                continue
            if x.get("deadline_candidates") != [deadline.isoformat()]:
                continue
            if x.get("audience_hint") != "undergraduate" or not x.get("greece_hint") or not x.get("mobility_hint") or x.get("blocked") or x.get("local_or_online"):
                continue
            if x["source"] in SECONDARY and any(canonical(link) in primary_public for link in x.get("original_links",[])): continue
            title_key = (normalized_title(title), deadline.isoformat())
            if title_key in title_keys:
                continue
            title_keys.add(title_key)
            output.append({"title": title[:250], "url": url, "source": x["source"],
                           "deadline_hint": deadline.isoformat(), "checked_at": checked.isoformat(),
                           "category_hint": x.get("category_hint", "other"), "topics": x.get("topics", ["mobility"]), "country_hint": x.get("country_hint"), "funding_signal": bool(x.get("funding_signal")), "audiences": ["undergraduate"], "student_score": x["student_score"], "status": "automatic_unverified", "carried_forward": bool(x.get("carried_forward")), "crosscheck_status": x.get("crosscheck_status", "not_linked"), "original_url": x.get("original_url")})
            known.add(url.rstrip("/"))
            if x["source"] not in SECONDARY: primary_public.add(canonical(url))
        except (KeyError, TypeError, ValueError):
            continue
    return sorted(output, key=lambda x: (-x["student_score"], x["deadline_hint"]))[:30]

"""Conservative, zero-cost extraction of review hints from public call text."""
import re
from datetime import date, datetime
from html import escape

MONTH = r"Ιανουαρίου|Ιανουάριος|Φεβρουαρίου|Φεβρουάριος|Μαρτίου|Μάρτιος|Απριλίου|Απρίλιος|Μαΐου|Μαίου|Μάιος|Ιουνίου|Ιούνιος|Ιουλίου|Ιούλιος|Αυγούστου|Αύγουστος|Σεπτεμβρίου|Σεπτέμβριος|Οκτωβρίου|Οκτώβριος|Νοεμβρίου|Νοέμβριος|Δεκεμβρίου|Δεκέμβριος|Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
DATE = re.compile(r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/.]\d{1,2}[/.]\d{4}|\d{1,2}(?:st|nd|rd|th)?\s+(?:" + MONTH + r")\.?\s*,?\s*\d{4}|(?:" + MONTH + r")\.?\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s*\d{4})\b", re.I)
DEADLINE = re.compile(r"\b(?:προθεσμία υποβολής(?: αιτήσεων)?|προθεσμία αιτήσεων|καταληκτική ημερομηνία(?: υποβολής αιτήσεων)?|προθεσμία συμμετοχής|υποβολή αιτήσεων (?:έως|μέχρι)|υποβάλλονται (?:έως|μέχρι)|registration deadline|applications (?:close|until)|αιτήσεις (?:έως|μέχρι)|δήλωση συμμετοχής (?:έως|μέχρι)|deadline for application|application(?:s)?\s+deadline|deadline(?:\s+for\s+(?:applications?|submission[s]?))?|apply\s+(?:by|before|until)|submit\s+by|closing\s+date)\b", re.I)
RULES = {
    "theatre": (30, r"\b(?:theat(?:re|er)|dramaturg\w*|playwright\w*|performing arts|performance art|scenograph\w*)\b"),
    "arts": (15, r"\b(?:artis\w*|cultur\w*|museum\w*|dance|film|heritage|digital humanities)\b"),
    "students": (20, r"\b(?:student\w*|undergraduate\w*|postgraduate\w*|young people|youth|emerging artists)\b"),
    "mobility": (10, r"\b(?:mobility|international|exchange|residency|volunteer\w*|summer school|workshop|festival)\b"),
    "funding": (10, r"\b(?:travel grant|travel costs|travel expenses|scholarship\w*|bursar\w*|stipend|funded|accommodation)\b"),
    "greece": (10, r"\b(?:Greece|Greek|EU member states|European Union)\b"),
}
CATEGORIES = [
    ("summer-school", r"\bsummer school\b"), ("volunteering", r"\bvolunteer\w*\b"),
    ("residency", r"\bresidenc\w*\b"), ("festival", r"\bfestival\b"),
    ("conference", r"\bconference\b"), ("exchange", r"\bexchange\b"), ("workshop", r"\bworkshop\b"),
]
FUNDING = re.compile(r"\b(?:fully funded|full funding|travel (?:costs|expenses|grant)|accommodation|stipend|scholarship|bursary|υποτροφία|υποτροφίες|επιχορήγηση|κάλυψη εξόδων|δωρεάν διαμονή|travel reimbursement|participation fee|registration fee|self-funded|no funding)\b", re.I)
ELIGIBILITY = re.compile(r"\b(?:eligible|eligibility|who can apply|open to|participants from|applicants must|participant profile|students|undergraduates|postgraduates|προπτυχιακοί|φοιτητές|φοιτήτριες|ηλικίες|ηλικία|δικαιούχοι|δικαίωμα συμμετοχής)\b", re.I)
LOCATION = re.compile(r"\b(?:activity location|host country|location|venue)\s*[:\s]\s*([^.!?;\n]{3,100})", re.I)


def parse_date(raw):
    # Greek month-first portal dates must not be interpreted as day-first numeric dates.
    raw = re.sub(r"^("+MONTH+r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?\s*,?\s*(\d{4})$",r"\2 \1 \3",raw.strip(),flags=re.I)
    raw = re.sub(r"(?<=\d)η\b", "", raw)
    for i, month in enumerate(("Ιανουαρίου","Φεβρουαρίου","Μαρτίου","Απριλίου","Μαΐου","Ιουνίου","Ιουλίου","Αυγούστου","Σεπτεμβρίου","Οκτωβρίου","Νοεμβρίου","Δεκεμβρίου"),1):
        raw = re.sub(month, str(i), raw, flags=re.I)
    for i, month in enumerate(("Ιανουάριος","Φεβρουάριος","Μάρτιος","Απρίλιος","Μάιος","Ιούνιος","Ιούλιος","Αύγουστος","Σεπτέμβριος","Οκτώβριος","Νοέμβριος","Δεκέμβριος"),1):
        raw = re.sub(month, str(i), raw, flags=re.I)
    raw = re.sub("Μαίου", "5", raw, flags=re.I)
    raw = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", raw, flags=re.I)
    raw = raw.replace(",", " ").replace(".", " ").strip()
    raw = re.sub(r"\s+", " ", raw)
    # Slash numeric dates follow European day/month/year convention.
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d %m %Y", "%d %B %Y", "%d %b %Y", "%B %d %Y", "%b %d %Y"):
        try:
            return datetime.strptime(raw.replace("Sept", "Sep"), fmt).date().isoformat()
        except ValueError:
            pass
    return None


def evidence(pattern, text, limit=2):
    out = []
    for m in pattern.finditer(text):
        snippet = " ".join(text[max(0, m.start()-25):m.end()+125].split())
        if snippet not in out:
            out.append(snippet)
        if len(out) >= limit:
            break
    return out


def analyze(title, text, today=None):
    today = today or date.today()
    text = text[:35000]
    combined = title + "\n" + text
    hits = [key for key, (_, pat) in RULES.items() if re.search(pat, combined, re.I)]
    score = sum(RULES[key][0] for key in hits)
    if re.search(r"\b(?:vacancy|job opening|job vacancy|tenure.track|full.time position)\b", title, re.I):
        score = max(0, score-40)
        hits.append("job_penalty")
    dates = set()
    for m in DEADLINE.finditer(text):
        window = text[m.end():m.end()+90]
        match = DATE.search(window)
        if match and match.start() < 45:
            value = parse_date(match.group())
            if value:
                dates.add(value)
    # Some Greek portals show weekday, month, day, year rather than day/month.
    for m in DEADLINE.finditer(text):
        win = text[m.end():m.end()+100]
        if re.match(r"\s*[:;]?\s*(?:Δευτέρα|Τρίτη|Τετάρτη|Πέμπτη|Παρασκευή|Σάββατο|Κυριακή),?\s*", win, re.I):
            match = DATE.search(win)
            if match and match.start()<45:
                value=parse_date(match.group())
                if value: dates.add(value)
    deadline = next(iter(dates)) if len(dates)==1 else None
    status = "unknown" if not dates else "ambiguous" if len(dates)>1 else "past" if deadline < today.isoformat() else "current_hint"
    if status == "current_hint":
        score += 5
    category = next((name for name, pat in CATEGORIES if re.search(pat, title, re.I)), "other")
    return {"score": min(score,100), "signals": hits, "category_hint": category,
            "deadline_hint": deadline, "deadline_status": status, "deadline_candidates": sorted(dates),
            "funding_hint": evidence(FUNDING,text), "eligibility_hint": evidence(ELIGIBILITY,text),
            "location_hint": evidence(LOCATION,text,1), "deadline_evidence": evidence(DEADLINE,text),
            "status": "pending_review"}


def review_html(rows, report):
    def e(v):
        return escape(str(v), quote=True)
    sections = []
    for item in rows:
        details = "".join("<p><b>"+e(k)+":</b> "+e(" | ".join(item.get(k,[])))+"</p>"
                          for k in ("deadline_evidence","funding_hint","eligibility_hint","location_hint") if item.get(k))
        sections.append('<article><h2><a href="'+e(item["url"])+'">'+e(item["title"])+'</a></h2><p>'
                        +e(item["source"])+" · Student score "+e(item.get("student_score","—"))+" · Audience "+e(item.get("audience_hint","unknown"))+" · Deadline "
                        +e(item.get("deadline_hint") or "unknown")+" · "+e(item.get("deadline_status","unknown"))
                        +" · "+e(item.get("detail_status","not_checked"))+"</p>"+details+"</article>")
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Opportunity review</title><style>body{font:16px/1.5 system-ui;max-width:950px;margin:2rem auto;padding:1rem;background:#f4f6fa}article{background:white;border:1px solid #ddd;padding:1rem;margin:1rem 0;border-radius:10px}h2{font-size:1.15rem}a{color:#245e91}</style><h1>Opportunity review</h1><p>Unverified hints only. Check original calls before approving.</p><p>'+e(report)+'</p>'+''.join(sections)+'</html>'

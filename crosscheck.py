"""Conservative source reconciliation. No search API, guessed URLs or access bypass."""
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin,urlsplit,urlunsplit
from bs4 import BeautifulSoup
from intelligence import analyze

SECONDARY={"Swipe Europe","Γραφείο Διασύνδεσης ΔΠΘ","On the Move","Eurodesk"}
# Explicitly supported public opportunity paths, never generic homepages or forms.
PRIMARY_PATHS={
    "youth.europa.eu":r"/solidarity/opportunity/\d+(?:_[a-z]{2})?/?",
    "u-grow.gr":r"/(?:el/)?(?:new-youth-exchange|sending-|new-volunteering)[^/]*/?",
    "youineurope.gr":r"/(?:new-volunteering|new-youth-exchange)[^/]+/?",
    "www.icye.dk":r"/en/\d{4}/esc-[^/]+/?",
    "www.usbngo.gr":r"/youth-move/[^/]+/?",
    "www.gibanica.info":r"/en/open-call-[^/]+/?",
    "www.salto-youth.net":r"/tools/european-training-calendar/training/[^/]+\.\d+/?",
}
CLOSED=re.compile(r"\b(?:closed for applications|applications (?:are |have )?closed|no longer accepting applications|deadline has passed|αιτήσεις έχουν κλείσει|έληξε η προθεσμία)\b",re.I)

def canonical(value):
    p=urlsplit(value)
    if p.scheme!="https" or not p.hostname or p.username or p.password or p.port not in (443,None):
        raise ValueError("Invalid public URL")
    path=p.path.rstrip("/")
    if p.hostname=="youth.europa.eu":
        path=re.sub(r"(?<=\d)_[a-z]{2}$","_en",path)
    return urlunsplit(("https",p.hostname,path,p.query,""))

def primary_url(value):
    try:
        p=urlsplit(value)
        if p.hostname not in PRIMARY_PATHS or p.query or not re.fullmatch(PRIMARY_PATHS[p.hostname],p.path):
            return None
        canonical(value)  # validate scheme, credentials and port
        return urlunsplit(("https",p.hostname,p.path,"",""))
    except (ValueError,TypeError):
        return None

def original_links(main,base):
    out=[]
    for a in main.select("a[href]"):
        target=primary_url(urljoin(base,a["href"]))
        if target and target not in out:
            out.append(target)
    return out[:3]

def checked_recent(row,now):
    try:
        dt=datetime.fromisoformat(row["checked_at"])
        return row.get("detail_status")=="ok" and timedelta(0)<=now-dt<=timedelta(days=2)
    except (KeyError,ValueError,TypeError):
        return False

def evaluate(row, observations):
    """Conflicts are held for review; a matching date does not verify personal eligibility."""
    good=[x for x in observations if x.get("status")=="read"]
    dates={d for x in good for d in x.get("dates",[])}
    deadline=row.get("deadline_hint")
    status="not_linked" if not observations else "unavailable"
    if good:
        if any(x.get("closed") for x in good) or any(d!=deadline for d in dates):
            status="conflict"
        elif deadline and dates=={deadline}:
            status="deadline_agrees"
        else:
            status="inconclusive"
    return {"crosscheck_status":status,"crosscheck_evidence":observations,
            "original_url":next((x["url"] for x in good if x.get("dates")==[deadline] and not x.get("closed")),None)}

def observe(url,session,allowed):
    result={"url":url,"status":"unavailable"}
    if not primary_url(url): return result
    try:
        if not allowed(url):
            result["reason"]="robots policy unavailable or denies access";return result
        r=session.get(url,timeout=12,allow_redirects=False,stream=True)
        try:
            if r.status_code!=200:
                result["reason"]="HTTP "+str(r.status_code);return result
            if "html" not in r.headers.get("Content-Type","").lower():
                result["reason"]="Non-HTML content";return result
            data=bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data)>2_000_000:
                    result["reason"]="Page too large";return result
        finally:
            r.close()
        soup=BeautifulSoup(bytes(data),"html.parser")
        if soup.title and "just a moment" in soup.title.get_text().lower():
            result["reason"]="Access challenge";return result
        main=soup.select_one("main,article,#content,[role=main],.entry-content") or soup.body
        if main is None:return result
        for tag in main.select("script,style,nav,footer,header,aside"):tag.decompose()
        text=main.get_text(" ",strip=True)
        if len(text)<100:return result
        extracted=analyze("",text)
        return {"url":url,"status":"read","dates":extracted["deadline_candidates"],"closed":bool(CLOSED.search(text)),
                "checked_at":datetime.now(timezone.utc).isoformat()}
    except Exception as exc:
        result["reason"]=str(exc)[:160];return result

def crosscheck_rows(rows, session, allowed, aliases=None, limit=12):
    aliases=aliases or {}
    cache={}
    for row in rows:
        if row.get("source") not in SECONDARY or row.get("detail_status")!="ok" or row.get("deadline_status")!="current_hint" or row.get("student_score",0)<55 or row.get("audience_hint")!="undergraduate":
            continue
        targets=[]
        for url in [*row.get("original_links",[]),*aliases.get(row["url"],[])]:
            if primary_url(url) and url not in targets:targets.append(url)
        row["original_links"]=targets[:3]
        observations=[]
        for url in targets[:3]:
            if url not in cache and len(cache)<limit:
                cache[url]=observe(url,session,allowed)
            if url in cache:observations.append(cache[url])
        row.update(evaluate(row,observations))
    return rows

def title_key(title):
    t=unicodedata.normalize("NFKD",title.casefold())
    t="".join(c for c in t if not unicodedata.combining(c))
    return " ".join(re.findall(r"\w+",t))

def reconcile(rows,now):
    """Compare explicit matching URLs across recent observations; no shared project-ID merging."""
    index={}
    for x in rows:
        if not checked_recent(x,now):continue
        try:index[canonical(x["url"])]=x
        except (ValueError,KeyError,TypeError):continue
    result=[]
    for row in rows:
        x=dict(row)
        if x.get("source") in SECONDARY:
            evidence=list(x.get("crosscheck_evidence",[]))
            for link in x.get("original_links",[]):
                try:other=index.get(canonical(link))
                except (ValueError,TypeError):continue
                if other and other.get("source") not in SECONDARY:
                    evidence.append({"url":other["url"],"status":"read","dates":other.get("deadline_candidates",[]),"closed":bool(other.get("closed_hint"))})
            if evidence:
                x.update(evaluate(x,evidence))
        result.append(x)
    # Primary sources win over exact same title/date; different roles stay distinct.
    return sorted(result,key=lambda r:(r.get("source") in SECONDARY, r.get("carried_forward",False),-r.get("student_score",0)))

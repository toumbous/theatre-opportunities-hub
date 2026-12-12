"""Collect candidates and build a public feed from human-approved records only."""
import argparse
import hashlib
import json
import re
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit, parse_qs, urlencode
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from intelligence import analyze, review_html
from resilience import merge_reviews
from crosscheck import original_links, crosscheck_rows, CLOSED
from publication import shortlist
from student import assess, assess_hyp, topics, assess_agora, assess_eurodesk, assess_greek_youth, assess_swipe, assess_duth

ROOT = Path(__file__).resolve().parent
UA = "UniversityMobilityHub/0.1"
TERMS = re.compile(r"theat(?:re|er)|perform|cultur|artis|heritage|museum|dance|film|student|youth|volunteer|summer school|digital humanities|festival|bursar", re.I)
CATEGORIES = {"workshop", "festival", "volunteering", "summer-school", "conference", "exchange", "residency", "other"}
FUNDING = {"full", "partial", "none", "unknown"}
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": UA})
ROBOTS_CACHE = {}


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def write(path, data):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean_url(value):
    p = urlsplit(value)
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        raise ValueError("Expected public HTTPS URL")
    # HYP opportunity IDs are part of the resource identity, not tracking.
    query = ""
    if p.hostname == "hellenicyouthparticipation.com" and p.path == "/opportunity.php":
        ids = parse_qs(p.query).get("Opportunity_id", [])
        if len(ids) != 1 or not re.fullmatch(r"\d+", ids[0]):
            raise ValueError("Invalid opportunity ID")
        query = "Opportunity_id=" + ids[0]
    if p.hostname == "euraxess.duth.gr" and p.path.rstrip("/") == "/portal":
        ids = parse_qs(p.query).get("q", [])
        if len(ids) != 1 or not re.fullmatch(r"node/\d+", ids[0]):
            raise ValueError("Not a DUTH article")
        query = urlencode({"q": ids[0]})
    if p.hostname == "www.minedu.gov.gr" and p.path == "/":
        args = parse_qs(p.query)
        article = args.get("id", [])
        if args.get("view") != ["article"] or len(article)!=1 or not re.fullmatch(r"\d+(?::[\w.-]+)?",article[0]):
            raise ValueError("Not a Ministry article")
        fields={"id":article[0],"view":"article"}
        if len(args.get("catid",[]))==1 and args["catid"][0].isdigit():
            fields["catid"]=args["catid"][0]
        query=urlencode(fields)
    host=p.netloc
    if host=="www.on-the-move.org": host="on-the-move.org"
    return urlunsplit((p.scheme, host, p.path, query, ""))


def identifier(url):
    return hashlib.sha256(clean_url(url).rstrip("/").encode()).hexdigest()[:16]


def allowed(url):
    p = urlsplit(url)
    robots = urlunsplit((p.scheme, p.netloc, "/robots.txt", "", ""))
    if robots not in ROBOTS_CACHE:
        r = SESSION.get(robots, timeout=15)
        if r.status_code == 404:
            ROBOTS_CACHE[robots] = True
        elif r.status_code != 200:
            ROBOTS_CACHE[robots] = False
        else:
            parser = RobotFileParser()
            parser.parse(r.text.splitlines())
            ROBOTS_CACHE[robots] = parser
    policy = ROBOTS_CACHE[robots]
    return policy if isinstance(policy, bool) else policy.can_fetch(UA, url)


def discover(source):
    url = source["url"]
    if not allowed(url):
        raise RuntimeError("robots.txt unavailable or disallows access")
    response = SESSION.get(url, timeout=25)
    if response.status_code in (500,502,503,504):
        time.sleep(3)
        response = SESSION.get(url, timeout=25)
    response.raise_for_status()
    if urlsplit(response.url).hostname.removeprefix("www.") != urlsplit(url).hostname.removeprefix("www."):
        raise RuntimeError("Unexpected redirect")
    soup = BeautifulSoup(response.content, "html.parser", from_encoding="utf-8")
    if "just a moment" in soup.title.get_text().lower() if soup.title else False:
        raise RuntimeError("Access challenge; not bypassing")
    selector = source.get("selector", "main a[href], article a[href], #content a[href], [role=main] a[href]")
    base_url = response.url
    def matching_links(markup, base):
        return any(re.search(source["path_pattern"], urlsplit(urljoin(base, a.get("href", ""))).path) for a in markup.select(selector))
    if source.get("browser") and not matching_links(soup, base_url):
        from browser_discovery import render
        try:
            markup, base_url = render(response.url, selector, allowed, UA)
        except Exception as exc:
            raise RuntimeError("Public browser render failed: " + str(exc)[:180]) from exc
        soup = BeautifulSoup(markup, "html.parser")
    found = {}
    anchors = list(soup.select(selector))
    if source.get("rss"):
        # Only feeds advertised by an accessible public HTML page, same origin and permitted by robots.
        from feeds import feed_links
        anchors.extend(feed_links(soup, base_url, SESSION, allowed))
    if source.get("direct_page"):
        heading = soup.find("h1") or soup.title
        if heading:
            link = clean_url(base_url)
            uid = identifier(link)
            found[uid] = {"id":uid,"title":heading.get_text(" ",strip=True)[:250],"url":link,"source":source["name"],"relevance_hint":True,"status":"pending_review","browser_detail":False,"greek_youth":False}
    for a in anchors:
        title = " ".join(a.stripped_strings) or a.get("aria-label", "") or a.get("title", "")
        if re.fullmatch(r"(?i)(details\s*(?:&\s*apply)?|learn more|περισσότερα|πληροφορίες\s*&\s*αίτηση)",title.strip()):
            continue
        try:
            link = clean_url(urljoin(base_url, a["href"]))
        except ValueError:
            continue
        p = urlsplit(link)
        if p.hostname.removeprefix("www.") != urlsplit(url).hostname.removeprefix("www."):
            continue
        if not re.search(source["path_pattern"], p.path) or p.path.rstrip("/") in source.get("exclude", []):
            continue
        if source.get("short_title") and title:
            title = re.split(r"\s+(?:Volunteering|Youth exchange|Training course)\s*[-–·]",title, maxsplit=1,flags=re.I)[0].strip() or title
        if not 12 <= len(title) <= 650:
            if source["name"] in ("European Youth Portal", "Eurodesk", "CIVIS Agora"):
                title = source["name"] + " opportunity " + "-".join(re.findall(r"\d+", p.path))
            else:
                continue
        if source.get("title_pattern") and not re.search(source["title_pattern"], title):
            continue
        key = identifier(link)
        if key in found and len(found[key]["title"]) >= len(title[:250]):
            continue
        found[key] = {"id": key, "title": title[:250], "url": link, "source": source["name"],
                      "relevance_hint": bool(TERMS.search(title)), "status": "pending_review", "browser_detail": bool(source.get("browser_detail")), "greek_youth": bool(source.get("greek_youth"))}
    if not found:
        raise RuntimeError("No matching links; sample paths: " + ", ".join(sorted({urlsplit(urljoin(base_url, a.get("href", ""))).path[:100] for a in soup.select("a[href]") if re.search(r"opportun|program|course|bip|share", a.get("href",""),re.I)})[:8]))
    values = list(found.values())
    if source.get("name") == "Hellenic Youth Participation":
        values.sort(key=lambda x: int(parse_qs(urlsplit(x["url"]).query)["Opportunity_id"][0]), reverse=True)
    return values[:60]



def enrich(item):
    try:
        if not allowed(item["url"]):
            raise RuntimeError("robots.txt disallows detail")
        response = SESSION.get(item["url"], timeout=12, allow_redirects=False)
        if response.status_code != 200:
            raise RuntimeError("Detail HTTP " + str(response.status_code))
        soup = BeautifulSoup(response.content, "html.parser", from_encoding="utf-8")
        if soup.title and "just a moment" in soup.title.get_text().lower():
            raise RuntimeError("Access challenge")
        main = soup.select_one("main, [role=main], article, #content")
        if item["source"] in ("Hellenic Youth Participation", "European Youth Portal", "CIVIS ΕΚΠΑ", "CIVIS Agora", "ForesTEEN", "Eurodesk", "Culture Moves Europe") and main is None:
            main = soup.body
        if main is None:
            main = soup.select_one(".entry-content, .post-content, .elementor-location-single")
        if item["source"] == "Hellenic Youth Participation":
            main = soup.body
        elif item["source"] == "SALTO Youth":
            main = soup.select_one("#maincontent, #main-content, #main, main, #content") or soup.body
        elif item["source"] == "Γραφείο Διασύνδεσης ΔΠΘ":
            main = soup.select_one("#content .node, .node") or main or soup.body
        elif item["source"] == "Swipe Europe":
            main = soup.select_one("main, article, [role=main]") or soup.body
        if item.get("browser_detail") and (main is None or not re.search(r"application deadline|deadline|eligibility|who can apply", main.get_text(" ", strip=True), re.I)):
            from browser_discovery import render
            markup, _ = render(item["url"], "main h1, main h2, article h1", allowed, UA)
            soup = BeautifulSoup(markup, "html.parser")
            main = soup.select_one("main, [role=main], article, #content") or soup.body
        if main is None:
            raise RuntimeError("Missing detail content")
        for node in main.select("script, style, nav, footer, header, aside"):
            node.decompose()
        item["original_links"] = original_links(main,item["url"])
        text = main.get_text(" ", strip=True)
        item["closed_hint"] = bool(CLOSED.search(text))
        if len(text) < 100:
            raise RuntimeError("Insufficient detail text")
        if item["source"] in ("European Youth Portal", "Eurodesk", "CIVIS Agora", "Swipe Europe"):
            heading = main.find("h1")
            if heading and heading.get_text(strip=True) and heading.get_text(strip=True).lower() not in ("opportunity detail page", "opportunity finder", "civis agora"):
                item["title"] = heading.get_text(" ", strip=True)[:250]
        if item.get("greek_youth"):
            heading = main.find("h1") or soup.find("h1")
            if heading and 12 <= len(heading.get_text(strip=True)) <= 250:
                item["title"] = heading.get_text(" ", strip=True)
        item.update(analyze(item["title"], text))
        if item["source"] == "Hellenic Youth Participation":
            heading = main.find("h1")
            if heading and heading.get_text(strip=True):
                item["title"] = heading.get_text(" ", strip=True)[:250]
            item.update(assess_hyp(item["title"], text))
        elif item["source"] == "European Youth Portal":
            from student import assess_esc
            item.update(assess_esc(item["title"], text))
        elif item["source"] == "CIVIS ΕΚΠΑ":
            from student import assess_civis
            item.update(assess_civis(item["title"], text))
        elif item["source"] == "CIVIS Agora":
            item.update(assess_agora(item["title"], text))
        elif item["source"] == "Eurodesk":
            item.update(assess_eurodesk(item["title"], text))
        elif item["source"] == "Swipe Europe":
            item.update(assess_swipe(item["title"], text))
        elif item["source"] == "Γραφείο Διασύνδεσης ΔΠΘ":
            item.update(assess_duth(item["title"], text))
        elif item.get("greek_youth"):
            item.update(assess_greek_youth(item["title"], text, item["source"]))
        else:
            item.update(assess(item["title"], text))
        item["detail_status"] = "ok"
        item["checked_at"] = datetime.now(timezone.utc).isoformat()
    except Exception as exc:
        # A single page/renderer failure must not discard all other sources.
        item["detail_status"] = "error"
        item["detail_error"] = str(exc)[:200]
    return item


def collect():
    sources = load("config/sources.json")
    known = {identifier(x["url"]) for x in load("data/approved.json")}
    found, report = {}, []
    for source in sources:
        try:
            rows, errors = [], []
            for url in dict.fromkeys([source["url"], source.get("extra_url", source["url"]), *source.get("extra_urls", [])]):
                try:
                    rows.extend(discover(dict(source, url=url)))
                except (requests.RequestException, RuntimeError, ValueError, ImportError) as exc:
                    errors.append(str(exc)[:180])
                time.sleep(1)
            rows = list({x["id"]:x for x in rows}.values())
            if not rows:
                raise RuntimeError("; ".join(errors) or "No matching links")
            report.append({"source": source["name"], "count": len(rows), "status": "ok"})
            for item in rows:
                if item["id"] not in known:
                    found[item["id"]] = item
        except (requests.RequestException, RuntimeError, ValueError, ImportError) as e:
            report.append({"source": source["name"], "status": "error", "reason": str(e)[:250]})
        time.sleep(2)
    # Prefer new calls over old announcements and organisation-only calls.
    def priority(item):
        title = item["title"]
        years = [int(y) for y in re.findall(r"\b20\d{2}\b", title)]
        old = bool(years and max(years) < date.today().year)
        organisation = bool(re.search(r"residency hosts|call for organisations|call for organizations|chapter proposals|job vacancy", title, re.I))
        student = bool(re.search(r"student|youth|young|teen|summer school|volunteer|exchange|criticism|φοιτητ|ανταλλαγ|εθελοντ|υποτροφ", title, re.I))
        if item["source"] == "Swipe Europe":
            return (old, organisation, not bool(re.search(r"theat|drama|dance|art\b|cultur|school|educat|children|festival|creative|storytell|museum|heritage",title,re.I)),not student,-max(years,default=date.today().year))
        if item["source"] == "Γραφείο Διασύνδεσης ΔΠΘ":
            return (old, organisation, not bool(re.search(r"ανταλλαγ|εθελοντ|volunteer|youth exchange",title,re.I)),not student,-max(years,default=date.today().year))
        if item["source"] == "Hellenic Youth Participation":
            return (False, False, False, False, -int(parse_qs(urlsplit(item["url"]).query)["Opportunity_id"][0]))
        return (old, organisation, not student, not item["relevance_hint"], -max(years, default=date.today().year))
    rows = sorted(found.values(), key=priority)
    # Bound network requests and prioritize likely relevant candidates across sources.
    selected = []
    for source in sources:
        pool = [x for x in rows if x["source"] == source["name"]]
        limit = source.get("detail_limit", 8)
        if limit <= 0:
            continue
        top = limit // 2
        selected.extend(pool[:top])
        tail = pool[top:]
        if tail:
            offset = (date.today().toordinal() * top) % len(tail)
            selected.extend((tail[offset:] + tail[:offset])[:limit-top])
    for item in selected:
        enrich(item)
        time.sleep(2)
    rows.sort(key=lambda x: (x.get("deadline_status") == "past",
                              x.get("detail_status") != "ok",
                              -x.get("student_score", 0), not x["relevance_hint"], x["title"].lower()))
    crosscheck_rows(rows, SESSION, allowed, load("config/crosscheck.json"))
    public = shortlist(rows, load("data/approved.json"))
    for entry in report:
        name = entry["source"]
        entry["detail_checked"] = sum(x["source"] == name for x in selected)
        entry["detail_ok"] = sum(x["source"] == name and x.get("detail_status") == "ok" for x in selected)
        entry["published"] = sum(x["source"] == name for x in public)
    report.append({"detail_checked": len(selected), "detail_ok": sum(x.get("detail_status") == "ok" for x in selected), "public_discovery_count": len(public)})
    write("review/candidates.json", rows)
    (ROOT / "review" / "index.html").write_text(review_html(rows, report), encoding="utf-8")
    write("review/report.json", report)
    print(json.dumps(report, ensure_ascii=False))
    if not any(r.get("status") == "ok" for r in report):
        raise SystemExit("All sources failed; see review/report.json")


def active(records, today=None):
    today = today or date.today()
    result, seen = [], set()
    required = ("title", "url", "source", "country", "category", "funding", "eligibility", "summary", "deadline", "verified_on")
    for item in records:
        if any(not isinstance(item.get(k), str) or not item[k].strip() for k in required):
            raise ValueError("Approved record missing required fields")
        if item["category"] not in CATEGORIES or item["funding"] not in FUNDING:
            raise ValueError("Invalid category or funding")
        deadline = date.fromisoformat(item["deadline"])
        verified = date.fromisoformat(item["verified_on"])
        if verified > today:
            raise ValueError("Verification date is in the future")
        uid = identifier(item["url"])
        if uid in seen:
            continue
        seen.add(uid)
        if deadline >= today:
            audiences = item.get("audiences", ["specialist"])
            if not isinstance(audiences, list) or not audiences or not set(audiences) <= {"undergraduate", "postgraduate", "researcher", "artist", "specialist"}:
                raise ValueError("Invalid audience")
            result.append({**{k: item[k] for k in required}, "id": uid, "audiences": audiences, "student_score": item.get("student_score", 0), "topics": item.get("topics", topics(item["title"]+" "+item["summary"]))})
    return sorted(result, key=lambda x: (-x["student_score"], x["deadline"]))


def embed_markup(html):
    """Derive CMS view from the same standalone frontend."""
    soup = BeautifulSoup(html, "html.parser")
    soup.body["class"] = [*soup.body.get("class", []), "hub-embed"]
    link = soup.footer.find("a") if soup.footer else None
    if link:
        following = link.find_next_sibling()
        link.decompose()
        if following and following.name == "br":
            following.decompose()
    for anchor in soup.select("a[href]"):
        anchor["target"] = "_blank"
        anchor["rel"] = "noopener noreferrer"
    return str(soup)


def build():
    import shutil
    dest = ROOT / "build"
    dest.mkdir(exist_ok=True)
    for name in ("index.html", "app.js", "style.css"):
        shutil.copyfile(ROOT / "site" / name, dest / name)
    (dest / "embed.html").write_text(
        embed_markup((ROOT / "site" / "index.html").read_text(encoding="utf-8")),
        encoding="utf-8",
    )
    approved = load("data/approved.json")
    review_file = ROOT / "review/candidates.json"
    candidates = load("review/candidates.json") if review_file.exists() else []
    candidates = merge_reviews(candidates, ROOT / "previous")
    write("build/discovery.json", {"schema_version": 1, "opportunities": shortlist(candidates, approved)})
    write("build/opportunities.json", {"schema_version": 1,
          "updated_at": datetime.now(timezone.utc).isoformat(),
          "opportunities": active(approved)})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["collect", "build"])
    args = p.parse_args()
    {"collect": collect, "build": build}[args.command]()

"""Discover public, advertised, same-origin RSS/Atom feeds without bypassing restrictions."""
from urllib.parse import urljoin,urlsplit
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET

def feed_links(soup, base, session, allowed):
    out=[]
    advertised=soup.select('link[rel="alternate"][type="application/rss+xml"],link[rel="alternate"][type="application/atom+xml"]')
    for link in advertised[:2]:
        try:
            url=urljoin(base,link.get("href",""))
            if urlsplit(url).scheme!="https" or urlsplit(url).hostname!=urlsplit(base).hostname or not allowed(url):
                continue
            response=session.get(url,timeout=12,allow_redirects=False)
            if response.status_code!=200 or len(response.content)>2_000_000: continue
            if b"<!DOCTYPE" in response.content.upper(): continue
            root=ET.fromstring(response.content)
            for entry in list(root.iter("item"))[:30]+list(root.iter("{http://www.w3.org/2005/Atom}entry"))[:30]:
                title=entry.find("title") if entry.tag=="item" else entry.find("{http://www.w3.org/2005/Atom}title")
                target=entry.find("link") if entry.tag=="item" else entry.find("{http://www.w3.org/2005/Atom}link")
                if title is None or target is None: continue
                dest=urljoin(url,target.get("href") or target.text or "")
                if urlsplit(dest).hostname!=urlsplit(base).hostname: continue
                a=BeautifulSoup("", "html.parser").new_tag("a",href=dest)
                a.string=title.text or ""
                out.append(a)
        except Exception:
            continue
    return out

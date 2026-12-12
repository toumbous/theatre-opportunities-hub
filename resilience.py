"""Retain recently checked rows if not replaced by a fresh definitive observation."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

def merge_reviews(current, previous, now=None):
    now=now or datetime.now(timezone.utc)
    result={x["url"].rstrip("/"):x for x in current if isinstance(x,dict) and isinstance(x.get("url"),str)}
    previous=Path(previous)
    for path in sorted(previous.glob("*/candidates.json")):
        try:
            rows=json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(rows,list): continue
        except (OSError,ValueError):
            continue
        for row in rows:
            try:
                key=row["url"].rstrip("/")
                if row.get("detail_status")!="ok" or row.get("deadline_status")!="current_hint": continue
                checked=datetime.fromisoformat(row["checked_at"])
                if checked>now or now-checked>timedelta(days=2): continue
                cur=result.get(key)
                if cur:
                    if cur.get("detail_status")=="ok":
                        if not cur.get("carried_forward"): continue
                        if datetime.fromisoformat(cur["checked_at"])>=checked: continue
                    if cur.get("detail_status")=="error" and any(v in cur.get("detail_error","") for v in ("HTTP 404","HTTP 410","robots.txt disallows","HTTP 403")):
                        continue
                result[key]=dict(row,carried_forward=True)
            except (TypeError,KeyError,ValueError,AttributeError):
                continue
    return list(result.values())

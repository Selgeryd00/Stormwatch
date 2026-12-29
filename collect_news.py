import json, re, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
now = datetime.now(timezone.utc)
items, errors = {}, []
p = Path("russia-news.json")
if p.exists():
    try:
        for x in json.loads(p.read_text())["items"]:
            items[x["url"]] = x
    except Exception:
        pass
for source, url in [("SVT Nyheter", "https://www.svt.se/nyheter/utrikes/rss.xml")]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"NOXEN StormWatch RSS reader"})
        with urllib.request.urlopen(req, timeout=30) as r:
            root = ET.fromstring(r.read())
        for item in root.findall(".//item"):
            title = item.findtext("title", "")
            link = item.findtext("link", "")
            desc = item.findtext("description", "")
            text = title + " " + desc
            ru = bool(re.search(r"ryss|putin|kreml|moskva", text, re.I))
            ua = bool(re.search(r"ukrain|zelenskyj|kyjiv|kiev", text, re.I))
            if not (ru or ua) or not link.startswith("https://www.svt.se/"):
                continue
            try:
                date = parsedate_to_datetime(item.findtext("pubDate", "")).astimezone(timezone.utc)
            except Exception:
                continue
            items[link] = dict(title=title, url=link, date=date.isoformat(), source=source, russia=ru, ukraine=ua)
    except Exception:
        errors.append(source + ": hämtning misslyckades.")
rows = [x for x in items.values() if datetime.fromisoformat(x["date"]) >= now-timedelta(days=7)]
rows.sort(key=lambda x:x["date"], reverse=True)
p.write_text(json.dumps(dict(updated=now.isoformat(), items=rows, errors=errors), ensure_ascii=False), encoding="utf-8")

import json
import os
import random
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL"]
FEEDS = {
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "Engadget": "https://www.engadget.com/rss.xml",
    "BBC": "https://feeds.bbci.co.uk/news/technology/rss.xml",
}
OPENERS = [
    "🔥 Hot in tech",
    "👀 Did you see this?",
    "⚡ Quick tech update",
    "📱 Fresh from the tech world",
    "🚀 New today",
    "💡 Worth knowing",
]
ATOM = "{http://www.w3.org/2005/Atom}"


def read_feed(source, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        root = ET.fromstring(res.read())
    items = []
    for item in root.iter("item"):  # RSS
        date = parsedate_to_datetime(item.findtext("pubDate"))
        items.append((date, item.findtext("title"), item.findtext("link"), source))
    for item in root.iter(ATOM + "entry"):  # Atom
        date = datetime.fromisoformat(
            item.findtext(ATOM + "published").replace("Z", "+00:00"))
        link = item.find(ATOM + "link").get("href")
        items.append((date, item.findtext(ATOM + "title"), link, source))
    return items


hours = 72 if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch" else 24
since = datetime.now(timezone.utc) - timedelta(hours=hours)
news = []
for source, url in FEEDS.items():
    try:
        news += [n for n in read_feed(source, url) if n[0] > since]
    except Exception as error:
        print("Could not read", source, error)

news.sort(reverse=True)
for date, title, link, source in news[:3]:
        text = f"{OPENERS.pop(random.randrange(len(OPENERS)))}\n\n{title.strip()}\n\nSource: {source}\n{link}"
    data = json.dumps({"chat_id": CHANNEL, "text": text}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)
    print("Posted", title)

if not news:
    print("No new items")

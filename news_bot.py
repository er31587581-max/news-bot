import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL"]
FEEDS = {
    "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "The Verge": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
}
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


since = datetime.now(timezone.utc) - timedelta(hours=24)
news = []
for source, url in FEEDS.items():
    try:
        news += [n for n in read_feed(source, url) if n[0] > since]
    except Exception as error:
        print("Could not read", source, error)

news.sort(reverse=True)
if news:
    text = "🤖 Today's AI news\n"
    for date, title, link, source in news[:3]:
        text += f"\n• {title.strip()} ({source})\n{link}\n"
    data = json.dumps({"chat_id": CHANNEL, "text": text}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=30)
    print("Posted")
else:
    print("No new items")

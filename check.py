import json, os, re, sys
from urllib.parse import urljoin
import requests

SITES = {
    "RNS الزقازيق": ("https://rnscinemas.com/ar/cinemas/al-masrya-plaza-agazig", r"/ar/movie/[\w-]+"),
    "VOX ألماظة": ("https://egy.voxcinemas.com/showtimes/city-centre-almaza", r"/movies/[\w-]+"),
}
TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


def send(text):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      data={"chat_id": CHAT_ID, "text": text}, timeout=30)
    if not r.ok:
        sys.exit(f"Telegram error: {r.status_code} {r.text}")


try:
    with open("seen.json", encoding="utf-8") as f:
        seen = json.load(f)
except FileNotFoundError:
    seen = {}

failed = False
for name, (url, pattern) in SITES.items():
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
        r.raise_for_status()
        links = {urljoin(url, m) for m in re.findall(r'href="(?:https?://[^/"]+)?(' + pattern + ")", r.text)}
        if not links:
            raise ValueError("no movies found")
    except Exception as e:
        print(f"{name}: {e}")
        failed = True
        continue

    old = set(seen.get(name, []))
    if name not in seen:
        send(f"✅ بدأت أراقب {name}، فيه {len(links)} فيلم دلوقتي.")
    else:
        for link in sorted(links - old):
            title = link.rsplit("/", 1)[-1].replace("-", " ")
            send(f"🎬 فيلم جديد في {name}: {title}\n{link}")
    seen[name] = sorted(old | links)

with open("seen.json", "w", encoding="utf-8") as f:
    json.dump(seen, f, ensure_ascii=False, indent=1)

if failed:
    sys.exit(1)

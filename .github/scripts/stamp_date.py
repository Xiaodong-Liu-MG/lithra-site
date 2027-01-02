"""Set the "Updated" date in index.html to the later of
(a) the last site commit not made by this workflow, and
(b) the publish date of the latest Lithra release.
Dates are shown in America/Chicago."""
import datetime as dt, json, os, re, subprocess, urllib.request
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Chicago")
MARK = "[date-stamp]"

def site_date():
    out = subprocess.run(
        ["git", "log", "-1", "--format=%cI", "--invert-grep", "--fixed-strings", f"--grep={MARK}",
         "--", ".", ":(exclude)README.md", ":(exclude).github"],
        capture_output=True, text=True, check=True).stdout.strip()
    return dt.datetime.fromisoformat(out) if out else None

def release_date():
    req = urllib.request.Request("https://api.github.com/repos/Xiaodong-Liu-MG/Lithra/releases/latest",
                                 headers={"Accept": "application/vnd.github+json"})
    tok = os.environ.get("LITHRA_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        return dt.datetime.fromisoformat(d["published_at"].replace("Z", "+00:00"))
    except Exception as e:
        print(f"release date unavailable: {e}")
        return None

dates = [d for d in (site_date(), release_date()) if d]
day = max(dates).astimezone(TZ).date()
en = f"Updated {day.month}/{day.day}/{day:%y}"
zh = f"更新于 {day:%Y-%m-%d}"
s = open("index.html", encoding="utf-8").read()
n = re.sub(r"Updated \d{1,2}/\d{1,2}/\d{2}", en, s)
n = re.sub(r"更新于 \d{4}-\d{2}-\d{2}", zh, n)
print(en, "|", zh)
if n != s:
    open("index.html", "w", encoding="utf-8").write(n)
    print("changed")

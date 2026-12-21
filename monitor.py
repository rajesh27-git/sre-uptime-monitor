"""Check URLs, keep history, and build a status page with SLO and error budget."""
import html, json, pathlib, time, urllib.request
from datetime import datetime, timezone

config = json.loads(pathlib.Path("targets.json").read_text())
history_file = pathlib.Path("history.json")
history = json.loads(history_file.read_text()) if history_file.exists() else {}
slo = config["slo_percent"]


def check(url):
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            ok = 200 <= r.status < 400
    except Exception:
        ok = False
    return ok, round((time.time() - start) * 1000)


now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
rows = ""
for t in config["targets"]:
    ok, ms = check(t["url"])
    runs = (history.get(t["name"], []) + [{"time": now, "ok": ok, "ms": ms}])[-1000:]
    history[t["name"]] = runs

    failed = sum(not x["ok"] for x in runs)
    availability = 100 * (len(runs) - failed) / len(runs)
    allowed = len(runs) * (100 - slo) / 100
    budget = 100 * (1 - failed / allowed) if allowed else (0 if failed else 100)

    rows += (f"<tr><td>{html.escape(t['name'])}</td><td>{'✅ UP' if ok else '❌ DOWN'}</td>"
             f"<td>{ms} ms</td><td>{availability:.2f}%</td><td>{budget:.0f}%</td></tr>")
    print(f"{t['name']}: {'UP' if ok else 'DOWN'} {ms}ms")

history_file.write_text(json.dumps(history))
pathlib.Path("site").mkdir(exist_ok=True)
pathlib.Path("site/index.html").write_text(f"""<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark"><title>SRE Status Page</title>
<style>body{{font-family:sans-serif;max-width:700px;margin:2rem auto;padding:0 1rem}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:.5rem;border-bottom:1px solid #8884;text-align:left}}</style>
<h1>Service Status</h1><p>SLO: {slo}% · Last check: {now}</p>
<div style="overflow-x:auto"><table><tr><th>Service</th><th>Status</th><th>Latency</th><th>Availability</th><th>Error budget left</th></tr>{rows}</table></div>
""", encoding="utf-8")

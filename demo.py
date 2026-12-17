import json
from link import pass_forecast, schedule
d = json.load(open("data/passes.json"))
fc = {p["id"]: pass_forecast(p, d["sats"][p["sat"]]) for p in d["passes"]}
for p in d["passes"]:
    f = fc[p["id"]]
    note = f"AT RISK ({f['outage_pct']}% of pass unusable), plan a backup" if f["at_risk"] else ""
    rain = max(p["rain_mm_h"])
    print(f"{p['id']} {p['sat']} @ {p['station']:12} t={p['start']:>2}-{p['end']:<2} max elev {max(p['elev']):>4}  rain {rain:>4} mm/h -> {f['gb']:>6} GB, worst headroom {f['min_headroom_db']} dB {note}")
picked, total = schedule(d["passes"], fc)
print(f"\nUse passes {picked} for {total} GB. Dropped: {[p['id'] for p in d['passes'] if p['id'] not in picked]}")

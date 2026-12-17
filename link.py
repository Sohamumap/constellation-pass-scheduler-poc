"""Forecast the downlink for each upcoming pass, then pick which passes to use.

For each pass we have the elevation profile (one point per 30 s) and a rain-rate forecast at the
ground station. Per time step:
- free-space loss from slant range (from elevation and orbit altitude);
- rain attenuation = specific attenuation k * R^alpha (Ka-band coefficients) times the slant path
  length below the rain height, a simplified form of the ITU-R P.618 approach;
- a small gas/cloud term that grows at low elevation;
- Es/N0 from the link budget, then the fastest MODCOD whose threshold plus margin it clears.
That gives the expected data volume of each pass. Passes that overlap at the same station, or the
same satellite at two stations, conflict; a weighted interval scheduler picks the set with the most
data. Passes whose forecast margin is thin are flagged so ops can plan a backup."""
import math

RE, H_RAIN = 6371.0, 4.0  # km
MODCODS = [("QPSK 1/2", 1.0, 1.0), ("QPSK 3/4", 4.0, 1.5), ("8PSK 2/3", 6.6, 2.0), ("16APSK 3/4", 10.2, 3.0), ("32APSK 4/5", 13.6, 4.0)]
K_KA, ALPHA_KA = 0.187, 1.021  # ~26 GHz, circular polarisation, approximate


def slant_range(elev_deg, alt_km):
    e = math.radians(elev_deg)
    return math.sqrt((RE + alt_km) ** 2 - (RE * math.cos(e)) ** 2) - RE * math.sin(e)


def rain_db(rate_mm_h, elev_deg):
    if rate_mm_h <= 0:
        return 0.0
    path = H_RAIN / math.sin(math.radians(max(elev_deg, 5)))
    reduction = 1 / (1 + path / 35 * math.exp(-0.015 * rate_mm_h))
    return K_KA * rate_mm_h ** ALPHA_KA * path * reduction


def esn0(elev_deg, rate_mm_h, sat, freq_ghz=26.0):
    d = slant_range(elev_deg, sat["alt_km"])
    fspl = 92.45 + 20 * math.log10(d) + 20 * math.log10(freq_ghz)
    gas = 0.4 / math.sin(math.radians(max(elev_deg, 5)))
    return sat["eirp_dbw"] + sat["gt_dbk"] + 228.6 - fspl - rain_db(rate_mm_h, elev_deg) - gas - 10 * math.log10(sat["symbol_rate"])


def pass_forecast(p, sat, margin_db=2.0, step_s=30):
    """Data volume with adaptive MODCOD, plus headroom: how far Es/N0 stays above the most robust
    MODCOD's threshold. Low headroom or steps with no usable MODCOD mean the pass is at risk."""
    bits, headroom, outage, steps = 0.0, [], 0, 0
    for elev, rain in zip(p["elev"], p["rain_mm_h"]):
        if elev < 10:
            continue
        steps += 1
        snr = esn0(elev, rain, sat)
        headroom.append(snr - MODCODS[0][1])
        usable = [m for m in MODCODS if snr >= m[1] + margin_db]
        if usable:
            bits += usable[-1][2] * sat["symbol_rate"] * step_s
        else:
            outage += 1
    worst = round(min(headroom), 1) if headroom else None
    return {"id": p["id"], "gb": round(bits / 8e9, 1), "min_headroom_db": worst,
            "outage_pct": round(100 * outage / steps) if steps else 100,
            "at_risk": worst is None or worst < margin_db + 2 or outage > 0}


def schedule(passes, forecasts):
    """Weighted interval scheduling over passes; two passes conflict if they share a station or a
    satellite and overlap in time."""
    order = sorted(passes, key=lambda p: p["end"])
    best = {}

    def conflicts(a, b):
        return (a["station"] == b["station"] or a["sat"] == b["sat"]) and a["start"] < b["end"] and b["start"] < a["end"]

    # exact search on the small conflict graph (fine for a day's passes at a few stations)
    chosen, value = [], 0.0
    def search(i, picked, val):
        nonlocal chosen, value
        if i == len(order):
            if val > value:
                chosen, value = list(picked), val
            return
        p = order[i]
        if all(not conflicts(p, q) for q in picked) and forecasts[p["id"]]["gb"] > 0:
            picked.append(p); search(i + 1, picked, val + forecasts[p["id"]]["gb"]); picked.pop()
        search(i + 1, picked, val)
    search(0, [], 0.0)
    return [p["id"] for p in chosen], round(value, 1)

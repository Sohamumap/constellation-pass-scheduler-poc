"""Mock day of passes: two satellites, two Ka-band ground stations, one of them under a rain cell."""
import json, math

def profile(max_elev, minutes):
    n = minutes * 2
    return [round(max_elev * math.sin(math.pi * (i + 0.5) / n), 1) for i in range(n)]

def rain(peak, n, start, width):
    return [peak if start <= i < start + width else 0.0 for i in range(n)]

passes = [
 {"id": "A1", "sat": "SAT-A", "station": "Svalbard", "start": 0, "end": 10, "elev": profile(78, 10), "rain_mm_h": rain(0, 20, 0, 0)},
 {"id": "B1", "sat": "SAT-B", "station": "Svalbard", "start": 6, "end": 15, "elev": profile(42, 9), "rain_mm_h": rain(0, 18, 0, 0)},
 {"id": "B2", "sat": "SAT-B", "station": "Punta Arenas", "start": 5, "end": 14, "elev": profile(65, 9), "rain_mm_h": rain(25, 18, 4, 10)},
 {"id": "A2", "sat": "SAT-A", "station": "Punta Arenas", "start": 30, "end": 39, "elev": profile(55, 9), "rain_mm_h": rain(3, 18, 0, 18)},
 {"id": "B3", "sat": "SAT-B", "station": "Svalbard", "start": 32, "end": 41, "elev": profile(70, 9), "rain_mm_h": rain(0, 18, 0, 0)}
]
sats = {"SAT-A": {"alt_km": 550, "eirp_dbw": 22, "gt_dbk": 28, "symbol_rate": 300e6},
        "SAT-B": {"alt_km": 600, "eirp_dbw": 22, "gt_dbk": 28, "symbol_rate": 300e6}}
json.dump({"passes": passes, "sats": sats}, open("data/passes.json", "w"))

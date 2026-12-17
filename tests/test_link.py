import json
from link import slant_range, rain_db, pass_forecast, schedule

D = json.load(open("data/passes.json"))
FC = {p["id"]: pass_forecast(p, D["sats"][p["sat"]]) for p in D["passes"]}

def test_slant_range_at_zenith_is_altitude():
    assert abs(slant_range(90, 550) - 550) < 1e-6 and slant_range(10, 550) > 1500

def test_rain_grows_with_rate_and_low_elevation():
    assert rain_db(0, 45) == 0
    assert rain_db(25, 20) > rain_db(25, 60) > rain_db(5, 60) > 0

def test_rain_cuts_data_and_flags_risk():
    assert FC["B2"]["at_risk"] and FC["B2"]["outage_pct"] > 0
    assert not FC["A1"]["at_risk"]

def test_schedule_respects_conflicts_and_maximises():
    picked, total = schedule(D["passes"], FC)
    assert "B1" not in picked  # overlaps A1 at Svalbard and B2 on the same satellite
    assert total == round(sum(FC[p]["gb"] for p in picked), 1)
    assert total > FC["A1"]["gb"] + FC["B1"]["gb"]

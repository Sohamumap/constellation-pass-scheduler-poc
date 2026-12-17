# Pass-by-pass downlink forecast and scheduler

**An independent proof of concept for Constellation Space, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Constellation Space. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Constellation Space makes software that forecasts satellite link conditions before each pass.

## The problem I think you face

At Ka-band, a rain cell over the ground station can take out most of a pass, and the decision that matters is made before the pass: which station gets which satellite, what MODCOD to plan for, and whether to book a backup. Picking passes by elevation alone, or treating every pass as if the sky were clear, wastes contact time and leaves data on board.

## What this proof of concept does

- Builds a link budget per 30-second step: slant range, free-space loss, rain attenuation from the forecast rain rate, and gas loss.
- Picks the fastest MODCOD that clears its threshold plus margin, and adds up the expected data per pass.
- Flags passes at risk when headroom is thin or part of the pass has no usable MODCOD.
- Chooses the set of non-conflicting passes (one station, one satellite at a time) with the most data.

## How it works

```mermaid
flowchart TD
    P[Upcoming passes: elevation profile per station] --> L[Per 30 s step: slant range + FSPL]
    W[Rain-rate forecast at station] --> R[Rain attenuation, k R^alpha x path below rain height]
    L --> S[Es/N0 from link budget]
    R --> S
    S --> M{Fastest MODCOD with margin?}
    M -->|yes| V[Add bits]
    M -->|none| O[Count outage]
    V --> F[Pass forecast: GB, headroom, outage %]
    O --> F
    F --> K{Headroom thin or outage?}
    K -->|yes| B[Flag: plan a backup]
    F --> SC[Pick non-conflicting passes with most data]
    SC --> PLAN[Contact plan]
```

## Architecture

```mermaid
flowchart LR
    TLE[(Orbits / TLEs)] --> PP[Pass predictor]
    WX[(Weather forecast)] --> LF[link.pass_forecast]
    PP --> LF
    LF --> SCH[link.schedule]
    SCH --> GS[Ground station booking]
    SCH --> OPS[Ops alerts for risky passes]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
A1 SAT-A @ Svalbard     t= 0-10 max elev 77.8  rain  0.0 mm/h ->   72.0 GB, worst headroom 8.1 dB 
B1 SAT-B @ Svalbard     t= 6-15 max elev 41.8  rain  0.0 mm/h ->   41.6 GB, worst headroom 4.5 dB 
B2 SAT-B @ Punta Arenas t= 5-14 max elev 64.8  rain   25 mm/h ->   14.6 GB, worst headroom -11.6 dB AT RISK (62% of pass unusable), plan a backup
A2 SAT-A @ Punta Arenas t=30-39 max elev 54.8  rain    3 mm/h ->   39.4 GB, worst headroom 0.1 dB AT RISK (12% of pass unusable), plan a backup
B3 SAT-B @ Svalbard     t=32-41 max elev 69.7  rain  0.0 mm/h ->   57.4 GB, worst headroom 7.4 dB 

Use passes ['A1', 'B2', 'A2', 'B3'] for 183.4 GB. Dropped: ['B1']
```

## What's in the repo

| File | What it does |
|---|---|
| `link.py` | Link budget with rain fade, MODCOD choice, pass forecast and scheduler |
| `data/make_passes.py` | A mock day: two satellites, two stations, one rain cell |
| `demo.py` | Forecasts each pass and picks the contact plan |
| `tests/` | Geometry, rain model, risk flags and scheduling |

## What I inferred, and the limits

I inferred this from Constellation Space's public description of forecasting link conditions before each pass. I don't know your band, hardware or models; the rain model is a simplified version of the ITU-R P.618 approach with approximate Ka-band coefficients, and every number here is mock.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)

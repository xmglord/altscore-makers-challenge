# AltScore Makers Challenge

My solutions to AltScore's Makers Challenge (September 2025): nine programming puzzles against a live API,
where a full score led to an interview with the CTO. I solved 8 of 9, enough to qualify for the interview;
hiring for the role closed before it took place. The challenge is no longer open.

Write-up with the approach to each problem and how I split the work with an AI coding agent:
[case study](https://github.com/xmglord/xmglord/blob/main/case_studies/altscore_makers_challenge.md).

## Layout

| Path | Challenge | What it does |
|---|---|---|
| `e1.py` | The silent probe | Retries a flaky sensor API until a valid reading, then computes and submits |
| `e2.py` | The Kepler-452b enigma | Walks every page of a sorted, paginated star list and aggregates without duplicates |
| `e3.py` | The lost Sith temple | Joins SWAPI with the challenge's encoded "oracle" into a per-planet index |
| `e4.py` | The forgotten elven forge | Login riddle solved from the raw server response |
| `e5.py` | The Valiant's last stand | Parses an encoded 8x8 radar across readings and fires once |
| `e6.py` | Infiltrating Prisma City | Bulk PokeAPI requests, averages per type |
| `e7/` | The drifting ship | Flask API built to the evaluator's contract, deployed on Render |
| `e8.py` | The magic door spell | Timed request sequence carrying a hidden key from door to door |
| `e9/` | Year 2315, corrupted data | Rebuilds two linear relations from corrupted notes and serves them as an API |

The `e*.json` files are the saved responses and results of each run.

## Running

The scripts call the challenge API, which needs a participant key: set `API_KEY` at the top of each
script. Since the challenge closed, the endpoints may no longer answer. `e7/` and `e9/` are standalone
Flask apps (`pip install -r requirements.txt && python3 app.py`) with a Render blueprint each.

Commit messages keep the challenge titles in Spanish, as the challenge published them.

# Soccer shot tracker

As a centre back, I wanted to track what happened before a shot. The training log records tackles, aerial duels, interceptions, passes and shots. Select an action, tap the pitch and compare daily results.

[**Try the training log**](https://dw733.github.io/applied-data-science-portfolio/soccer.html) · [Download HTML](https://github.com/dw733/soccer-shot-tracker/raw/refs/heads/main/web/training.html)

![Soccer shot tracker interactive preview](preview.png)

Add a nickname to leave the simulated example. The log stores personal entries in your browser, separate from the Python shot tracker’s CSV. Use a tap or the arrow keys to choose a spot. You can undo the latest entry and export a JSON file. Importing it on another device creates a separate player and keeps existing records. Practice suggestions use the lowest success rate with at least eight attempts. Different actions can have very different difficulty levels.

[Mobile view](mobile.png) · [Browser training log](web/training.html)

[![Project checks](https://github.com/dw733/soccer-shot-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/dw733/soccer-shot-tracker/actions/workflows/tests.yml)

## Shot-by-shot comparison

I played three seasons of varsity soccer. I wanted a tracker that could answer a practical question: when I repeat the same drill, how do distance, foot choice and the number of attempts change what I can conclude?

The tracker keeps session dates and drill labels. A phone-friendly pitch records the starting position, and the comparison view matches sessions by drill, foot and distance band. Counts and 95% Wilson intervals stay beside each percentage.

## Open the practice desk

With Python 3.12:

```bash
python server.py
```

Open http://127.0.0.1:8767. The desk itself uses the Python standard library.

The initial view contains two clearly labelled simulated sessions. Switch to **My records** before saving your own attempts. Personal records are saved locally in instance/shots.csv and excluded from Git. Demonstration attempts never enter that file.

1. Choose a session date, drill and foot.
2. Tap the starting position, or type a distance.
3. Record on target or off target.
4. Repeat the drill on another date and compare matched groups.
5. Export the records CSV.

A session is identified by its date and drill. For multiple distinct drills on one day, use distinct drill labels in a CSV or the API.

## Keep the command-line workflow

```bash
python -m pip install -r requirements.txt
python shots.py add data/my_shots.csv --distance 12 --foot weak --on-target 1
python shots.py chart data/my_shots.csv --session 2026-12-09
python -m unittest -v
```

The original four-column CSV format remains readable. New records add drill and optional pitch coordinates, and existing files migrate without losing their earlier rows. A chart without a session or drill filter explicitly pools them.

![First simulated session, with shot counts and uncertainty intervals](assets/example-chart.png)

## How I interpret it

A perfect 2/2 session has much more uncertainty than 20/20. The intervals describe sampling uncertainty in the recorded attempts, not a player's true ability. Matched groups reduce obvious differences in drill mix; they do not establish that practice caused an improvement.

The pitch is a simplified 68 × 52 metre half field. Distances use goal-centre geometry, not a calibrated camera. Browser records are local to the computer running the server; the app is a personal tool, not an authenticated team platform.

[Code walkthrough](docs/INTERVIEW_GUIDE.md).

[Verification record](docs/VERIFICATION.md)

Independent project. AI assistance used for development and documentation.

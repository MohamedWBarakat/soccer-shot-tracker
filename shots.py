"""Record training shots or chart the on-target rates from a CSV."""

import argparse
import csv
from dataclasses import dataclass, asdict
from collections import defaultdict
from datetime import date
from math import isfinite, sqrt, hypot
from pathlib import Path
import os
import tempfile

REQUIRED = ("session", "distance_m", "foot", "on_target")
FIELDS = REQUIRED + ("drill", "x_m", "y_m")
FEET = {"dominant": "Dominant foot", "weak": "Weak foot"}
DEMO_FILE = "example_shots.csv"

@dataclass(frozen=True)
class Shot:
    session: str
    distance_m: float
    foot: str
    on_target: int
    drill: str = "standard"
    x_m: float | None = None
    y_m: float | None = None

def wilson(hits, attempts):
    if attempts<=0 or not 0<=hits<=attempts:raise ValueError("Use a positive attempt count and valid hits.")
    z=1.959963984540054;p=hits/attempts
    denominator=1+z*z/attempts
    centre=(p+z*z/(2*attempts))/denominator
    radius=z*sqrt(p*(1-p)/attempts+z*z/(4*attempts*attempts))/denominator
    return (0.0 if hits==0 else max(0,centre-radius)),(1.0 if hits==attempts else min(1,centre+radius))

def parse_shot(row):
    session, distance, foot, result = (str(row[key]).strip() for key in REQUIRED)
    date.fromisoformat(session)
    distance_m = float(distance)
    if not isfinite(distance_m) or distance_m <= 0:
        raise ValueError("distance_m must be a positive number")
    if foot not in FEET:
        raise ValueError("foot must be dominant or weak")
    if result not in ("0", "1"):
        raise ValueError("on_target must be 1 (on target) or 0 (off target)")
    drill=str(row.get("drill") or "standard").strip()
    if not drill or len(drill)>60:raise ValueError("Use a drill label between 1 and 60 characters.")
    x,y=row.get("x_m"),row.get("y_m")
    if (x in ("",None)) != (y in ("",None)):raise ValueError("Record both pitch coordinates or neither.")
    if x not in ("",None):
        x,y=float(x),float(y)
        if not (isfinite(x) and isfinite(y) and -34<=x<=34 and 0<=y<=52):
            raise ValueError("Position must be on the 68 by 52 metre half pitch.")
        if abs(hypot(x,y)-distance_m)>.15:raise ValueError("Distance does not match the pitch coordinates.")
    else:x=y=None
    return Shot(session,distance_m,foot,int(result),drill,x,y)


def read_shots(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        if not rows.fieldnames or len(set(rows.fieldnames))!=len(rows.fieldnames) or not set(REQUIRED)<=set(rows.fieldnames) or not set(rows.fieldnames)<=set(FIELDS):
            raise ValueError("CSV needs session, distance_m, foot, on_target; optional drill, x_m, y_m.")
        for line, row in enumerate(rows, start=2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV line {line} has the wrong number of values")
            try:
                yield parse_shot(row)
            except ValueError as error:
                raise ValueError(f"CSV line {line}: {error}") from error


def add_shot(path, session, distance, foot, result, drill="standard", x_m=None, y_m=None):
    path=Path(path)
    row=dict(zip(FIELDS,(session,distance,foot,result,drill,x_m,y_m)))
    shot=parse_shot(row)
    if path.name == DEMO_FILE:
        raise ValueError("Choose a separate CSV for your own shots.")
    path.parent.mkdir(parents=True, exist_ok=True)
    previous=list(read_shots(path)) if path.exists() and path.stat().st_size else []
    temporary=None
    try:
        with tempfile.NamedTemporaryFile("w",newline="",encoding="utf-8",dir=path.parent,delete=False) as file:
            temporary=Path(file.name);writer=csv.DictWriter(file,fieldnames=FIELDS);writer.writeheader()
            for item in [*previous,shot]:writer.writerow(asdict(item))
        os.replace(temporary,path)
    finally:
        if temporary and temporary.exists():temporary.unlink()
    return shot


def summarize(shots, session=None, drill=None):
    counts = defaultdict(lambda: [0, 0])
    for shot in shots:
        if session and shot.session!=session:continue
        if drill and shot.drill!=drill:continue
        group = counts[shot.distance_m, shot.foot]
        group[0] += shot.on_target
        group[1] += 1
    if not counts:
        raise ValueError("Add at least one shot before making a chart.")
    return counts


def draw_chart(counts, output, demo):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    distances = sorted({distance for distance, _ in counts})
    width = 0.34
    size = max(8, len(distances) * 1.35 + 3)
    fig, ax = plt.subplots(figsize=(size, 4.5), layout="constrained")
    fig.set_facecolor("#f5f8f7")
    ax.set_facecolor("#f5f8f7")
    for (foot, name), color, offset in zip(FEET.items(), ("#176853", "#397eb2"), (-width / 2, width / 2)):
        bars, labels, errors = [], [], []
        for index, distance in enumerate(distances):
            if (distance, foot) not in counts:
                continue
            hits, attempts = counts[distance, foot]
            bars.append((index + offset, hits / attempts))
            lo,hi=wilson(hits,attempts);errors.append((hits/attempts-lo,hi-hits/attempts))
            labels.append(f"{hits}/{attempts}")
        if bars:
            positions, rates = zip(*bars)
            group = ax.bar(positions, rates, width, color=color, label=name, zorder=3,
                           yerr=list(zip(*errors)),capsize=3,error_kw={"elinewidth":1})
            ax.bar_label(group, labels=labels, padding=5, fontsize=10, color="#172a32")

    title = "On-target shots by foot and distance"
    if demo:
        title += "\nExample data from a simulated practice"
    ax.set_title(title, loc="left", pad=17, color="#172a32", fontweight="bold")
    ax.set_xticks(range(len(distances)), [f"{value:g} m" for value in distances])
    ax.set_xlabel("Distance from goal")
    ax.set_ylabel("On-target rate")
    ax.set_ylim(0, 1.14)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.grid(color="#cfdbd7")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="Record one shot")
    add.add_argument("csv", type=Path)
    add.add_argument("--session", default=date.today().isoformat())
    add.add_argument("--distance", required=True)
    add.add_argument("--foot", choices=FEET, required=True)
    add.add_argument("--on-target", choices=("0", "1"), required=True)
    add.add_argument("--drill",default="standard")
    chart = commands.add_parser("chart", help="Print on-target counts and save a chart")
    chart.add_argument("csv", type=Path)
    chart.add_argument("--output", type=Path, default=Path("output/shots.png"))
    chart.add_argument("--session",help="Only this ISO session date")
    chart.add_argument("--drill",help="Only this matched drill")

    args = parser.parse_args()
    try:
        if args.command == "add":
            add_shot(args.csv, args.session, args.distance, args.foot, args.on_target,args.drill)
            print(f"Added one shot to {args.csv}")
        else:
            counts = summarize(read_shots(args.csv),args.session,args.drill)
            print("Session:",args.session or "all sessions pooled","| Drill:",args.drill or "all drills pooled")
            for (distance, foot), (hits, attempts) in sorted(counts.items()):
                print(f"{distance:g} m | {FEET[foot]} | {hits}/{attempts} ({hits / attempts:.0%})")
            draw_chart(counts, args.output, demo=args.csv.name == DEMO_FILE)
            print(f"Saved {args.output}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

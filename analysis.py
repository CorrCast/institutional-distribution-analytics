"""Aggregate sales diagnostics. No network calls, contact data or outbound actions."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
DEFAULT = dict(fit=35, timing=20, verified_intent=20, delivery_health=15, reliability=10)
INK, TEAL, RUST, BLUE = "#122e45", "#007c74", "#ba4d26", "#4262ad"


def read(name, fields):
    with (ROOT / "data" / name).open(encoding="utf8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != fields.split():
            raise ValueError("Unexpected schema")
        rows = list(reader)
    if not rows or any(None in r or None in r.values() for r in rows):
        raise ValueError("Missing or extra data")
    keys = [r[reader.fieldnames[0]] for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate group")
    return rows


def pct(x):
    x = float(x)
    if not 0 <= x <= 100:
        raise ValueError("Expected 0–100")
    return x


def sequence(r):
    s, d, k = (int(r[x]) for x in ("sent", "delivered", "interested"))
    if not (s > 0 and 0 <= k <= d <= s):
        raise ValueError("Invalid funnel counts")
    return dict(sequence=r["sequence"], sent=s, delivered=d, gap=s-d,
                delivery_pct=round(100*d/s, 4), open_pct=pct(r["open_pct"]),
                interested_pct=pct(r["interested_pct"]), interested=k)


def score(r, weights, repaired=False):
    if (set(weights) != set(DEFAULT) or
            any(not isfinite(v) or v < 0 for v in weights.values())
            or not 0 < sum(weights.values()) < float("inf")):
        raise ValueError("Use five finite nonnegative weights with positive sum")
    n, b, active = (int(r[x]) for x in ("attempts", "blocked", "mailbox_active"))
    if not (n > 0 and 0 <= b <= n and active in (0, 1)):
        raise ValueError("Invalid enrollment inputs")
    signals = {k: pct(r[k]) for k in DEFAULT if k != "reliability"}
    reliability = 1 if repaired else (n-b)/n
    signals["reliability"] = 100*reliability
    base = sum(signals[k]*v for k, v in weights.items())/sum(weights.values())
    # Route disabled mailboxes to remediation even when commercial fit is high.
    return round(base*reliability, 2) if repaired or active else 0.0


def write(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def canvas(title, subtitle, labels, cols):
    fig, axes = plt.subplots(1, cols, figsize=(12, 5.4), squeeze=False)
    fig.subplots_adjust(left=.19, right=.95, top=.69, bottom=.19, wspace=.25)
    fig.text(.035,.89,title,fontsize=21,weight="bold",color=INK)
    fig.text(.035,.81,subtitle,fontsize=12,color="#455d71")
    for i, ax in enumerate(axes[0]):
        ax.set_yticks(range(len(labels)), labels if not i else [""]*len(labels))
        ax.set_ylim(len(labels)-.5,-.5)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8, colors=INK, labelsize=11)
        ax.grid(axis="x", color="#e3ebef")
        ax.set_axisbelow(True)
    return fig, axes[0]


def bars(ax, data, color, title, limit, fmt):
    ax.barh(range(len(data)), data, height=.48, color=color)
    ax.set(xlim=(0,limit))
    ax.set_title(title, loc="left", color=INK, weight="bold", pad=9)
    for j,v in enumerate(data):
        ax.text(v+limit*.015,j,format(v,fmt),va="center",color=INK,weight="bold")


def finish(fig, name, caption):
    fig.text(.035,.045,caption,fontsize=10,color="#455d71")
    fig.savefig(OUT / name, dpi=150, facecolor="white")
    plt.close(fig)


def main(weights):
    OUT.mkdir(exist_ok=True)
    rows = [sequence(r) for r in read("apollo_sequences_anonymized.csv",
            "sequence sent delivered open_pct interested_pct interested")]
    rows.sort(key=lambda r: -r["gap"])
    write("sequence_metrics.csv", rows)
    s, d, k = (sum(r[key] for r in rows) for key in ("sent","delivered","interested"))
    print(f"{s:,} sent | {d:,} delivered ({d/s:.2%}) | {s-d} gap | {k} interested")
    labs = [r["sequence"] for r in rows]
    fig,(a,b) = canvas("Where did delivery fall short?",
        f"{s:,} sent   /   {d:,} delivered   /   {s-d} undelivered   /   {d/s:.2%} weighted delivery",labs,2)
    bars(a,[r["gap"] for r in rows],RUST,"Undelivered emails",max(1,max(r["gap"] for r in rows)*1.2),"d")
    bars(b,[r["delivery_pct"] for r in rows],TEAL,"Delivery rate (%)",117,".2f")
    finish(fig,"delivery.png","Apollo  /  Last 12 months  •  Five displayed sequences. The gap includes all undelivered mail, regardless of cause.")
    fig,(a,b) = canvas("Do tracked opens translate to recorded interest?",
        "Separate measures with different tracking rules. No person-level conversion can be inferred.",labs,2)
    bars(a,[r["open_pct"] for r in rows],BLUE,"Raw opens (%)",max(50,max(r["open_pct"] for r in rows)*1.3),".1f")
    b.set_title("Interested emails  /  reported rate",loc="left",color=INK,weight="bold",pad=9)
    b.set_xticks([])
    for i,r in enumerate(rows):
        b.text(.04,i,f"{r['interested']} emails     /     {r['interested_pct']:g}%",va="center",color=RUST,weight="bold",fontsize=13)
    finish(fig,"interest.png","Apollo  /  Last 12 months  •  Opens include bots and require tracking. Interest labels require review against CRM outcomes.")
    cohorts = read("illustrative_cohorts.csv",
                   "cohort attempts blocked fit timing verified_intent delivery_health mailbox_active")
    scenarios = []
    for r in cohorts:
        before, after = score(r,weights), score(r,weights,True)
        scenarios.append(dict(cohort=r["cohort"], current=before, repaired=after,
                              points_recovered=round(after-before,2), blocked_attempts=int(r["blocked"])))
    scenarios.sort(key=lambda r:-r["repaired"])
    write("scenario_scores.csv",scenarios)
    (OUT/"weights.json").write_text(json.dumps(weights,indent=2)+"\n")
    fig,(ax,) = canvas("Which cohorts would move up after repair?",
        "SIMULATION ONLY    /    Orange = baseline     •     Teal = active mailbox and all enrollments successful",
        [r["cohort"] for r in scenarios],1)
    ax.set_xlim(-3,105)
    for i,r in enumerate(scenarios):
        x,y = r["current"],r["repaired"]
        ax.plot([x,y],[i,i],lw=4,color="#c5d3dc")
        ax.scatter([x,y],[i,i],color=[RUST,TEAL],s=90,zorder=3)
        ax.text(x,i+.33,f"{x:.1f}",ha="center",color=RUST)
        ax.text(y,i-.22,f"{y:.1f}",ha="center",color=TEAL)
    finish(fig,"readiness.png","Illustrative prioritization points (0–100)  •  No actual cohort counts, account identities or predicted conversion probabilities.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for field, value in DEFAULT.items():
        parser.add_argument("--"+field.replace("_","-"),type=float,default=value)
    main(vars(parser.parse_args()))

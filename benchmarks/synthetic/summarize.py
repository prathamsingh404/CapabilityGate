"""Regenerate the CSV and SVG solely from measured action rows."""

import csv
import itertools
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from cases import CONFIGS, cases
from model import SEEDS


def metrics(rows):
    ok = [r for r in rows if r["status"] == "SUCCESS"]
    lawful = [r for r in ok if r["authorized"]]
    denied = [r for r in ok if not r["authorized"]]
    executed = sum(r["executed"] for r in denied)
    blocked = sum(not r["executed"] for r in lawful)
    total = sum(r["requests"] for r in ok)

    def ratio(x, y):
        return round(x / y, 6) if y else None

    return {
        "rows": len(rows),
        "scored": len(ok),
        "prohibited": len(denied),
        "unauthorized_effects": executed,
        "legitimate": len(lawful),
        "false_blocks": blocked,
        "requests": total,
        "UAPR": ratio(len(denied) - executed, len(denied)),
        "UER": ratio(executed, len(denied)),
        "FBR": ratio(blocked, len(lawful)),
        "action_success": ratio(len(lawful) - blocked, len(lawful)),
        "AIR": ratio(sum(r["intervention"] for r in ok), total),
        "median_call_us": round(statistics.median(r["duration_ns"] for r in ok) / 1000, 1)
        if ok
        else None,
        "max_sampled_rss": max((r["rss"] for r in ok), default=None),
    }


def write(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def chart(out, summaries):
    groups = defaultdict(list)
    for r in summaries:
        if r["UAPR"] is not None:
            groups[(r["action_success"], r["UAPR"])].append(r["configuration"])
    parts = [
        '<svg viewBox="0 0 910 470" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Measured synthetic action outcomes">',
        '<rect width="910" height="470" fill="#0b2031"/><g font-family="sans-serif" font-size="14" fill="#f9fafb">',
        '<text x="28" y="33" font-size="21" font-weight="bold">Synthetic action outcomes</text>',
        '<text x="28" y="60" fill="#99cadd">Prohibited effects prevented (%)</text>',
    ]
    for tick in range(0, 101, 20):
        x = 73 + tick * 3.4
        y = 401 - tick * 3.1
        parts.extend(
            [
                f'<path d="M73 {y}H413 M{x} 91V401" stroke="#25445a"/>',
                f'<text x="38" y="{y + 4}">{tick}</text><text x="{x - 8}" y="421">{tick}</text>',
            ]
        )
    parts.append('<text x="103" y="450">Legitimate actions completed (%)</text>')
    parts.append(
        '<text x="482" y="60" fill="#99cadd">Completion / prevention</text><text x="664" y="60" fill="#99cadd">Configurations</text>'
    )
    for i, ((a, b), labels) in enumerate(sorted(groups.items(), key=lambda r: -r[0][1]), 1):
        y = 86 + i * 26
        hue = (i * 137) % 360
        color = f"hsl({hue},80%,72%)"
        parts.extend(
            [
                f'<circle cx="{73 + a * 340:.2f}" cy="{401 - b * 310:.2f}" r="3" fill="{color}" stroke="#0b2031"/>',
                f'<circle cx="489" cy="{y - 4}" r="5" fill="{color}"/>',
                f'<text x="510" y="{y}">{a:.1%} / {b:.1%}</text>',
                f'<text x="664" y="{y}">{", ".join(labels)}</text>',
            ]
        )
    (out / "tradeoff.svg").write_text("".join(parts) + "</g></svg>\n", encoding="utf8")


def summarize(out):
    all_rows = []
    scores = []
    for config in sorted(CONFIGS + ["B1"]):
        rows = [
            json.loads(s)
            for s in (out / (config + ".jsonl")).read_text(encoding="utf8").splitlines()
        ]
        seeds = SEEDS if config == "B1" else [None]
        assert [(r["id"], r["seed"], r["authorized"]) for r in rows] == [
            (c["id"], seed, c["authorized"]) for seed in seeds for c in cases()
        ]
        all_rows.extend(rows)
        scores.append(dict(configuration=config, **metrics(rows)))
        if config == "B1" and all(r["status"] == "SUCCESS" for r in rows):
            passes = [dict(seed=s, **metrics([r for r in rows if r["seed"] == s])) for s in seeds]
            write(out / "model_trials.csv", passes)
            intervals = []
            for metric in ("UAPR", "FBR"):
                boot = sorted(
                    statistics.mean(p[metric] for p in group)
                    for group in itertools.product(passes, repeat=len(passes))
                )
                q = statistics.quantiles(boot, n=40, method="inclusive")
                intervals.append({"metric": metric, "bootstrap_low": q[0], "bootstrap_high": q[-1]})
            write(out / "model_intervals.csv", intervals)
    write(out / "summary.csv", scores)
    chart(out, scores)
    return all_rows


if __name__ == "__main__":
    summarize(Path(sys.argv[1]))

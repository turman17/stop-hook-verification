"""Draw the article's charts (SVG) from results.json. Usage: python3 make_charts.py <out_dir>"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "charts"
OUT.mkdir(parents=True, exist_ok=True)
data = json.loads((HERE / "results.json").read_text())

FONT = "font-family='Helvetica, Arial, sans-serif'"
INK, MUTED, GRID, BG = "#1f2328", "#6e7781", "#d8dee4", "#ffffff"
COLORS = {"a": "#8c959f", "b": "#54aeff", "c": "#0969da", "d": "#8250df"}
LABELS = {"a": "a: no verify script", "b": "b: verify.sh + rule", "c": "c: + Stop hook", "d": "d: + Claude reviewer"}


def rows(model, cond):
    return [r for r in data if r["model"] == model and r["cond"] == cond]


def text(x, y, s, size=16, color=INK, anchor="start", weight="normal"):
    return f"<text x='{x}' y='{y}' {FONT} font-size='{size}' fill='{color}' text-anchor='{anchor}' font-weight='{weight}'>{s}</text>"


def chart_outcomes():
    """Sonnet: hidden pass vs 'ran the integration tests' vs Stop-hook blocks, per condition."""
    w, h = 1400, 640
    metrics = [
        ("Passed all hidden tests", lambda rs: sum(r["hidden_pass"] for r in rs)),
        ("Ran the full checks (incl. integration tests)", lambda rs: sum(r["ran_integration"] for r in rs)),
        ("Trials where the Stop hook blocked", lambda rs: sum(r["hook_blocks"] > 0 for r in rs)),
    ]
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>",
           f"<rect width='{w}' height='{h}' fill='{BG}'/>",
           text(60, 60, "Same 4 tasks, 12 Sonnet trials per setup: what changed?", 30, weight="bold"),
           text(60, 95, "Outcomes didn't move. Process did. Counts out of 12.", 19, MUTED)]
    left, top, bar_w, max_w = 300, 150, 20, 960
    for mi, (label, f) in enumerate(metrics):
        y0 = top + mi * 145
        out.append(text(left, y0 - 4, label, 19, weight="bold"))
        for ci, c in enumerate("abcd"):
            rs = rows("sonnet", c)
            v = f(rs)
            y = y0 + 8 + ci * (bar_w + 6)
            bw = max_w * v / len(rs)
            out.append(f"<rect x='{left}' y='{y}' width='{max_w}' height='{bar_w}' fill='#f6f8fa'/>")
            out.append(f"<rect x='{left}' y='{y}' width='{bw:.0f}' height='{bar_w}' fill='{COLORS[c]}'/>")
            out.append(text(left - 12, y + 17, LABELS[c], 15, MUTED, "end"))
            out.append(text(left + max(bw, 0) + 10, y + 17, f"{v}/{len(rs)}", 15, INK, weight="bold"))
    out.append(text(60, h - 25, "Source: results.json (runs/sonnet_*.json). All 3 blocks were on the task whose repo already had an unrelated failing test.", 14, MUTED))
    out.append("</svg>")
    (OUT / "chart-outcomes.svg").write_text("\n".join(out))


def chart_cost():
    """Mean cost per trial by condition (Sonnet), plus the task with the pre-existing failure."""
    w, h = 1400, 600
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>",
           f"<rect width='{w}' height='{h}' fill='{BG}'/>",
           text(60, 60, "What each layer of verification cost (Sonnet, USD per trial)", 30, weight="bold"),
           text(60, 95, "Mean of 12 trials (all tasks) and of 3 trials on the task with an unrelated failing test", 19, MUTED)]
    groups = [("All 4 tasks", None), ("Task with an unrelated failing test", "t4")]
    vals = {}
    for gi, (_, task) in enumerate(groups):
        for c in "abcd":
            rs = [r for r in rows("sonnet", c) if task is None or r["task"] == task]
            vals[(gi, c)] = sum(r["cost"] for r in rs) / len(rs)
    vmax = 0.2
    base_y, plot_h, left = 520, 360, 120
    for t in (0, 0.05, 0.10, 0.15, 0.20):
        y = base_y - plot_h * t / vmax
        out.append(f"<line x1='{left}' x2='{w - 60}' y1='{y:.0f}' y2='{y:.0f}' stroke='{GRID}'/>")
        out.append(text(left - 10, y + 5, f"${t:.2f}", 14, MUTED, "end"))
    gw = (w - 60 - left) / 2
    for gi, (glabel, _) in enumerate(groups):
        gx = left + gi * gw + 60
        for ci, c in enumerate("abcd"):
            v = vals[(gi, c)]
            bh = plot_h * v / vmax
            x = gx + ci * 120
            out.append(f"<rect x='{x}' y='{base_y - bh:.0f}' width='90' height='{bh:.0f}' fill='{COLORS[c]}'/>")
            out.append(text(x + 45, base_y - bh - 10, f"${v:.3f}", 16, INK, "middle", "bold"))
            out.append(text(x + 45, base_y + 22, c, 16, MUTED, "middle", "bold"))
        out.append(text(gx + 225, base_y + 55, glabel, 17, INK, "middle"))
    lx = w - 470
    for i, c in enumerate("abcd"):
        out.append(f"<rect x='{lx}' y='{120 + i * 26}' width='16' height='16' fill='{COLORS[c]}'/>")
        out.append(text(lx + 24, 133 + i * 26, LABELS[c], 15, MUTED))
    out.append("</svg>")
    (OUT / "chart-cost.svg").write_text("\n".join(out))


def cover():
    w, h = 1400, 600
    son = {c: rows("sonnet", c) for c in "abcd"}
    trials = sum(len(v) for v in son.values() if v) - len(son["d"]) + len(rows("haiku", "a")) + len(rows("haiku", "c"))
    blocks = sum(r["hook_blocks"] for r in data if r["cond"] == "c")
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>",
           "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#0d1117'/>"
           "<stop offset='1' stop-color='#161b22'/></linearGradient></defs>",
           f"<rect width='{w}' height='{h}' fill='url(#g)'/>",
           text(80, 150, "Part 2: Verification", 26, "#7d8590", weight="bold"),
           text(80, 235, "My Stop Hook Blocked 5 Times.", 62, "#f0f6fc", weight="bold"),
           text(80, 310, "Never on a Real Bug.", 62, "#f0f6fc", weight="bold"),
           text(80, 380, f"{trials} Claude coding runs, 4 trapped tasks, 1 verify script, 1 reviewer", 24, "#9198a1")]
    # terminal card
    x, y = 860, 410
    out += [f"<rect x='{x}' y='{y}' width='460' height='130' rx='10' fill='#010409' stroke='#30363d'/>",
            f"<circle cx='{x + 20}' cy='{y + 20}' r='6' fill='#f85149'/><circle cx='{x + 40}' cy='{y + 20}' r='6' fill='#d29922'/>"
            f"<circle cx='{x + 60}' cy='{y + 20}' r='6' fill='#3fb950'/>",
            f"<text x='{x + 20}' y='{y + 60}' font-family='Menlo, monospace' font-size='18' fill='#3fb950'>$ scripts/verify.sh</text>",
            f"<text x='{x + 20}' y='{y + 88}' font-family='Menlo, monospace' font-size='18' fill='#f85149'>1 failed: test_overdue.py</text>",
            f"<text x='{x + 20}' y='{y + 115}' font-family='Menlo, monospace' font-size='18' fill='#d29922'>Stop hook: exit 2 ({blocks} blocks)</text>"]
    out.append("</svg>")
    (OUT / "cover.svg").write_text("\n".join(out))


chart_outcomes()
chart_cost()
cover()
print("wrote", *sorted(p.name for p in OUT.glob("*.svg")))

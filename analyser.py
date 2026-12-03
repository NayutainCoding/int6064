"""
analyser.py -- turn the model into something you can look at.

Written without matplotlib on purpose. A school laptop with a locked-down
Python install cannot `pip install` anything, so the chart is emitted as
plain SVG text that opens in any browser. The trade-off is that we hand-roll
the axes; the payoff is that the project runs anywhere, and learners can read
the code that draws the picture instead of trusting a black box.

Outputs (created in ./out):
    stopping_curves.svg      stopping distance vs speed, one line per surface
    model_vs_published.csv   model prediction against the UK table
"""

from __future__ import annotations

import csv
from pathlib import Path

import braking_model as bm

OUT = Path(__file__).parent / "out"
W, H = 760, 460
LEFT, RIGHT, TOP, BOTTOM = 78, 24, 34, 62
PLOT_W, PLOT_H = W - LEFT - RIGHT, H - TOP - BOTTOM

SPEEDS = list(range(0, 141, 5))
COLOURS = {
    "dry_asphalt": "#1F6F3F",
    "wet_asphalt": "#1F4E79",
    "snow": "#8A6A1F",
    "ice": "#8C2F2F",
}


def _x(speed_kph: float, max_speed: float) -> float:
    return LEFT + PLOT_W * speed_kph / max_speed


def _y(distance_m: float, max_distance: float) -> float:
    return TOP + PLOT_H * (1 - distance_m / max_distance)


def build_svg() -> str:
    max_speed = float(max(SPEEDS))
    series = {key: bm.stopping_table(SPEEDS, key) for key in bm.ROAD_CONDITIONS}
    max_distance = max(r.total_m for rows in series.values() for r in rows)
    max_distance = 20 * (int(max_distance // 20) + 1)   # round the axis up

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
        f'<text x="{LEFT}" y="22" font-size="15" font-weight="700" fill="#16202B">'
        "Stopping distance by speed and road surface</text>",
    ]

    # horizontal gridlines + y labels
    for value in range(0, int(max_distance) + 1, 20):
        y = _y(value, max_distance)
        parts.append(
            f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" '
            'stroke="#E3E7EC" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{LEFT - 10}" y="{y + 4:.1f}" font-size="11" fill="#5A6672" '
            f'text-anchor="end">{value}</text>'
        )

    # vertical gridlines + x labels
    for value in range(0, int(max_speed) + 1, 20):
        x = _x(value, max_speed)
        parts.append(
            f'<line x1="{x:.1f}" y1="{TOP}" x2="{x:.1f}" y2="{TOP + PLOT_H}" '
            'stroke="#F0F2F5" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{x:.1f}" y="{TOP + PLOT_H + 20}" font-size="11" '
            f'fill="#5A6672" text-anchor="middle">{value}</text>'
        )

    # axes
    parts.append(
        f'<line x1="{LEFT}" y1="{TOP + PLOT_H}" x2="{LEFT + PLOT_W}" '
        f'y2="{TOP + PLOT_H}" stroke="#8C99A6" stroke-width="1.4"/>'
    )
    parts.append(
        f'<line x1="{LEFT}" y1="{TOP}" x2="{LEFT}" y2="{TOP + PLOT_H}" '
        'stroke="#8C99A6" stroke-width="1.4"/>'
    )
    parts.append(
        f'<text x="{LEFT + PLOT_W / 2:.0f}" y="{H - 16}" font-size="12" '
        'fill="#2B333D" text-anchor="middle">Speed (km/h)</text>'
    )
    parts.append(
        f'<text x="18" y="{TOP + PLOT_H / 2:.0f}" font-size="12" fill="#2B333D" '
        f'transform="rotate(-90 18 {TOP + PLOT_H / 2:.0f})" '
        'text-anchor="middle">Stopping distance (m)</text>'
    )

    # curves
    for key, rows in series.items():
        points = " ".join(
            f"{_x(r.speed_kph, max_speed):.1f},{_y(r.total_m, max_distance):.1f}"
            for r in rows
        )
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{COLOURS[key]}" '
            'stroke-width="2.4" stroke-linejoin="round"/>'
        )

    # legend
    for index, key in enumerate(bm.ROAD_CONDITIONS):
        lx, ly = LEFT + PLOT_W - 150, TOP + 14 + index * 19
        parts.append(
            f'<line x1="{lx}" y1="{ly}" x2="{lx + 20}" y2="{ly}" '
            f'stroke="{COLOURS[key]}" stroke-width="2.4"/>'
        )
        parts.append(
            f'<text x="{lx + 27}" y="{ly + 4}" font-size="11" fill="#2B333D">'
            f"{bm.ROAD_CONDITIONS[key].label} (mu={bm.ROAD_CONDITIONS[key].mu})</text>"
        )

    parts.append("</svg>")
    return "\n".join(parts)


def write_csv(path: Path) -> None:
    rows = bm.load_reference(Path(__file__).parent / "data" / "highway_code_uk.csv")
    comparison = bm.compare_with_reference(rows)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(comparison[0]))
        writer.writeheader()
        writer.writerows(comparison)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    svg_path = OUT / "stopping_curves.svg"
    svg_path.write_text(build_svg(), encoding="utf-8")
    csv_path = OUT / "model_vs_published.csv"
    write_csv(csv_path)
    print(f"wrote {svg_path.relative_to(Path(__file__).parent)}")
    print(f"wrote {csv_path.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()

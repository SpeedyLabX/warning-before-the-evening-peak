"""Draw figures/exposure-below-trigger*.svg from results/published_results.csv."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARBON, PAPER, LIME, GREY, REST = "#0A0A0A", "#F5F5F5", "#C8FF32", "#C2C2C2", "#4A4A4A"
SANS = "Inter, Arial, sans-serif"
MONO = "IBM Plex Mono, Consolas, monospace"


def text(x, y, content, size, fill=PAPER, weight=400, family=SANS, anchor="start"):
    return (
        f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
        f'font-family="{family}" text-anchor="{anchor}">{content}</text>'
    )


def rect(x, y, width, height, fill):
    return f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{fill}"/>'


def draw(shares, station_days, width):
    narrow = width < 600
    pad, bar = 20, width - 40
    title = (
        ["Half the exposure falls on", "days the trigger never flags"]
        if narrow
        else ["Half the exposure falls on days the trigger never flags"]
    )
    size = 23 if narrow else 27
    parts = [rect(pad, 21, 7, 7, LIME)]
    parts.append(text(36, 29, "SPEEDYLABX / PUBLISHED RESULT", 13, GREY, 500, MONO))
    y = 38
    for line in title:
        y += size + 6
        parts.append(text(pad, y, line, size, weight=700, family=f"Space Grotesk, {SANS}"))
    subtitle = (
        ["Share of PM2.5 exposure above 15 µg/m³", "on days with a mean of 25 µg/m³ or less"]
        if narrow
        else ["Share of PM2.5 exposure above 15 µg/m³ on days with a mean of 25 µg/m³ or less"]
    )
    y += 6
    for line in subtitle:
        y += 22
        parts.append(text(pad, y, line, 16, GREY))
    for network, country in (("Canterbury", "New Zealand"), ("Melbourne", "Australia")):
        share = shares[network]
        y += 44
        parts.append(text(pad, y, f"{network}, {country}", 18, weight=600))
        days = f"{station_days[network]:,} station-days"
        if narrow:
            y += 21
            parts.append(text(pad, y, days, 15, GREY))
        else:
            parts.append(text(width - pad, y, days, 15, GREY, anchor="end"))
        y += 11
        split = bar * share / 100
        parts.append(rect(pad, y, split, 38, LIME))
        parts.append(rect(pad + split, y, bar - split, 38, REST))
        never = f"{share:g}% never flagged"
        parts.append(text(pad + 10, y + 25, never, 17, CARBON, 700))
        rest = f"{100 - share:.1f}%" + ("" if narrow else " on flagged days")
        parts.append(text(width - pad - 10, y + 25, rest, 17, PAPER, 600, anchor="end"))
        y += 38
    y += 32
    parts.append(text(pad, y, "A perfect forecast of the daily label", 15, GREY))
    if narrow:
        y += 20
        parts.append(text(pad, y, "would still miss the lime share.", 15, GREY))
    else:
        parts[-1] = text(
            pad, y, "A perfect forecast of the daily label would still miss the lime share.", 15, GREY
        )
    height = y + 20
    description = "; ".join(f"{name} {value:g} percent" for name, value in shares.items())
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
        f'<title id="title">Half the exposure falls on days the trigger never flags</title>\n'
        f'<desc id="desc">Share of above-guideline PM2.5 exposure on days whose daily mean '
        f"does not pass 25 micrograms per cubic metre: {description}.</desc>\n"
        + "\n".join([rect(0, 0, width, height, CARBON), *parts])
        + "\n</svg>\n"
    )


def main():
    shares, station_days = {}, {}
    with open(ROOT / "results/published_results.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["result"] == "exposure_below_trigger" and "25" in row["condition"]:
                shares[row["network"]] = float(row["value"])
            elif row["result"] == "station_days":
                station_days[row["network"]] = int(row["value"])
    for name, width in (("exposure-below-trigger", 760), ("exposure-below-trigger-mobile", 380)):
        path = ROOT / "figures" / f"{name}.svg"
        path.write_bytes(draw(shares, station_days, width).encode("utf-8"))
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()

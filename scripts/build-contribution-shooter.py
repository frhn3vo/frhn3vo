# Draws the CRT space-shooter contributions screen (runs daily in GitHub Actions).
# Usage: python build-contribution-shooter.py OUTPUT_SVG [DAYS_JSON]
# With DAYS_JSON (a list of {"date", "count"}) it draws offline; otherwise it reads GitHub with GITHUB_TOKEN.
import datetime
import json
import os
import sys
import urllib.request

GITHUB_USER = "frhn3vo"
OUTPUT_PATH = sys.argv[1]
DAYS_JSON_PATH = sys.argv[2] if len(sys.argv) > 2 else None

# palette (60-30-10), same as the other screens
NEAR_BLACK = "#0D0D0D"
DARK_GREY = "#2B2B2B"
NEON_GREEN = "#39FF14"
LIGHT_GREY = "#D9D9D9"

SCREEN_WIDTH = 800
FRAME_STROKE_WIDTH = 4
HEADER_HEIGHT = 36
TEXT_LEFT = 32
FONT_FAMILY = "monospace"

DAYS_PER_WEEK = 7
CELL_SIZE = 10
CELL_GAP = 3
CELL_STEP = CELL_SIZE + CELL_GAP
STATS_BASELINE = 66
GRID_TOP = 84
SHIP_LANE_GAP = 24
BOTTOM_PADDING = 18
# green strength for activity levels 1 to 4 (level 0 is dark grey)
LEVEL_OPACITIES = (0.3, 0.55, 0.8, 1)
LEVEL_COUNT = len(LEVEL_OPACITIES)

# original pixel ship: "#" = body, "@" = green cockpit
SHIP_PIXELS = [
    "....#....",
    "...###...",
    "...#@#...",
    ".#######.",
    "#########",
    "##.#.#.##",
]
SHIP_PIXEL_SIZE = 3
SHIP_WIDTH = len(SHIP_PIXELS[0]) * SHIP_PIXEL_SIZE
SHIP_HEIGHT = len(SHIP_PIXELS) * SHIP_PIXEL_SIZE

LOOP_SECONDS = 24
MAX_TARGETS = 14
BULLET_WIDTH = 2
BULLET_HEIGHT = 6
# share of the loop a bullet takes to reach its target, and a hit cell stays "destroyed"
BULLET_TRAVEL_SHARE = 1.5
PERCENT = 100

CONTRIBUTIONS_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch_days():
    # past-year daily counts from the GitHub GraphQL API
    token = os.environ["GITHUB_TOKEN"]
    body = json.dumps({"query": CONTRIBUTIONS_QUERY, "variables": {"login": GITHUB_USER}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "contribution-shooter"},
    )
    with urllib.request.urlopen(request) as response:
        payload = json.load(response)
    if "errors" in payload:
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": day["date"], "count": day["contributionCount"]} for week in weeks for day in week["contributionDays"]]


def load_days():
    if DAYS_JSON_PATH:
        return json.load(open(DAYS_JSON_PATH, encoding="utf-8"))
    return fetch_days()


def streaks(days):
    # current streak may end today or yesterday (today can still be empty)
    counts = [day["count"] for day in days]
    longest = running = 0
    for count in counts:
        running = running + 1 if count > 0 else 0
        longest = max(longest, running)
    current = 0
    trimmed = counts[:-1] if counts and counts[-1] == 0 else counts
    for count in reversed(trimmed):
        if count == 0:
            break
        current += 1
    return current, longest


def activity_level(count, busiest):
    # 0 for no activity, otherwise 1..LEVEL_COUNT by share of the busiest day
    if count == 0:
        return 0
    return min(LEVEL_COUNT, 1 + (count * LEVEL_COUNT - 1) // busiest)


def text_line(x_position, y_position, size, content, colour=LIGHT_GREY, anchor="start", weight="normal"):
    # one line of monospace text
    return (
        f'<text x="{x_position}" y="{y_position}" font-family="{FONT_FAMILY}" font-size="{size}" '
        f'font-weight="{weight}" fill="{colour}" text-anchor="{anchor}">{content}</text>'
    )


def percent(share):
    # keyframe percent, clamped to the loop
    return round(min(max(share, 0), 1) * PERCENT, 2)


def build_svg(days):
    # pad the front so the grid starts on a full week column
    first_weekday = (datetime.date.fromisoformat(days[0]["date"]).weekday() + 1) % DAYS_PER_WEEK
    cells = [None] * first_weekday + days
    column_count = -(-len(cells) // DAYS_PER_WEEK)
    grid_width = column_count * CELL_STEP - CELL_GAP
    grid_left = (SCREEN_WIDTH - grid_width) // 2
    grid_bottom = GRID_TOP + DAYS_PER_WEEK * CELL_STEP - CELL_GAP
    ship_top = grid_bottom + SHIP_LANE_GAP
    screen_height = ship_top + SHIP_HEIGHT + BOTTOM_PADDING

    total = sum(day["count"] for day in days)
    current_streak, longest_streak = streaks(days)
    busiest = max([day["count"] for day in days] + [1])

    # targets: the busiest days, shot in order as the ship flies left to right (first half of the loop)
    ranked = sorted((index for index, cell in enumerate(cells) if cell and cell["count"] > 0),
                    key=lambda index: -cells[index]["count"])[:MAX_TARGETS]
    targets = sorted(ranked)
    ship_travel = grid_width - CELL_SIZE

    styles = [
        f".ship{{animation:ship {LOOP_SECONDS}s linear infinite}}",
        f"@keyframes ship{{0%{{transform:translateX(0)}}50%{{transform:translateX({ship_travel}px)}}100%{{transform:translateX(0)}}}}",
        ".bullet,.burst{opacity:0}",
        ".burst{transform-box:fill-box;transform-origin:center}",
    ]
    cell_rects = []
    effects = []
    bullet_share = BULLET_TRAVEL_SHARE / LOOP_SECONDS
    for index, cell in enumerate(cells):
        if cell is None:
            continue
        column, row = divmod(index, DAYS_PER_WEEK)
        cell_x = grid_left + column * CELL_STEP
        cell_y = GRID_TOP + row * CELL_STEP
        level = activity_level(cell["count"], busiest)
        fill = f'fill="{NEON_GREEN}" fill-opacity="{LEVEL_OPACITIES[level - 1]}"' if level else f'fill="{DARK_GREY}"'
        if index not in targets:
            cell_rects.append(f'<rect x="{cell_x}" y="{cell_y}" width="{CELL_SIZE}" height="{CELL_SIZE}" {fill}/>')
            continue
        target_number = targets.index(index)
        # time the ship is under this column, then the bullet flies up and hits
        fire_share = column * CELL_STEP / ship_travel / 2 if ship_travel else 0
        hit_share = fire_share + bullet_share
        fire, hit, after = percent(fire_share), percent(hit_share), percent(hit_share + bullet_share)
        bullet_x = cell_x + (CELL_SIZE - BULLET_WIDTH) // 2
        bullet_rise = ship_top - cell_y - CELL_SIZE
        styles += [
            f".bullet-{target_number}{{animation:bullet-{target_number} {LOOP_SECONDS}s linear infinite}}",
            f"@keyframes bullet-{target_number}{{0%,{fire}%{{opacity:0;transform:translateY(0)}}"
            f"{min(fire + 0.01, hit)}%{{opacity:1}}{hit}%{{opacity:1;transform:translateY(-{bullet_rise}px)}}"
            f"{min(hit + 0.01, PERCENT)}%,100%{{opacity:0;transform:translateY(-{bullet_rise}px)}}}}",
            # the hit cell flashes, stays destroyed until the ship's return trip ends, then respawns
            f".hit-{target_number}{{animation:hit-{target_number} {LOOP_SECONDS}s step-end infinite}}",
            f"@keyframes hit-{target_number}{{{hit}%{{fill:{LIGHT_GREY};fill-opacity:1}}{after}%{{fill:{DARK_GREY};fill-opacity:1}}99%{{fill:{DARK_GREY}}}}}",
            f".burst-{target_number}{{animation:burst-{target_number} {LOOP_SECONDS}s linear infinite}}",
            f"@keyframes burst-{target_number}{{0%,{hit}%{{opacity:0;transform:scale(0.5)}}"
            f"{min(hit + 0.01, after)}%{{opacity:1;transform:scale(0.5)}}{after}%,100%{{opacity:0;transform:scale(2.2)}}}}",
        ]
        cell_rects.append(f'<rect class="hit-{target_number}" x="{cell_x}" y="{cell_y}" width="{CELL_SIZE}" height="{CELL_SIZE}" {fill}/>')
        effects.append(f'<rect class="bullet bullet-{target_number}" x="{bullet_x}" y="{ship_top - BULLET_HEIGHT}" width="{BULLET_WIDTH}" height="{BULLET_HEIGHT}" fill="{NEON_GREEN}"/>')
        effects.append(f'<rect class="burst burst-{target_number}" x="{cell_x}" y="{cell_y}" width="{CELL_SIZE}" height="{CELL_SIZE}" fill="none" stroke="{NEON_GREEN}" stroke-width="1"/>')

    # HCI: respect the device's "reduce motion" setting; show a still grid and a parked ship
    styles.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    ship_rects = []
    ship_left = grid_left + (CELL_SIZE - SHIP_WIDTH) // 2
    for row_index, pixel_row in enumerate(SHIP_PIXELS):
        for column_index, pixel in enumerate(pixel_row):
            if pixel == ".":
                continue
            colour = NEON_GREEN if pixel == "@" else LIGHT_GREY
            ship_rects.append(
                f'<rect x="{ship_left + column_index * SHIP_PIXEL_SIZE}" y="{ship_top + row_index * SHIP_PIXEL_SIZE}" '
                f'width="{SHIP_PIXEL_SIZE}" height="{SHIP_PIXEL_SIZE}" fill="{colour}"/>'
            )

    title = (f"Contributions shooter: a pixel ship shoots my busiest days on my contribution grid. "
             f"Past year: {total} contributions, current streak {current_streak} days, best streak {longest_streak} days.")
    stats = (f'TOTAL <tspan fill="{NEON_GREEN}">{total}</tspan>   '
             f'STREAK <tspan fill="{NEON_GREEN}">{current_streak}</tspan>   '
             f'BEST <tspan fill="{NEON_GREEN}">{longest_streak}</tspan>')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SCREEN_WIDTH}" height="{screen_height}" viewBox="0 0 {SCREEN_WIDTH} {screen_height}" role="img" aria-labelledby="shooter-title">',
        f'<title id="shooter-title">{title}</title>',
        "<style>" + "".join(styles) + "</style>",
        '<defs><pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{DARK_GREY}" opacity="0.35"/></pattern></defs>',
        # screen background, pixel frame and header strip (same as the other screens)
        f'<rect width="{SCREEN_WIDTH}" height="{screen_height}" fill="{NEAR_BLACK}"/>',
        f'<rect x="2" y="2" width="{SCREEN_WIDTH - FRAME_STROKE_WIDTH}" height="{screen_height - FRAME_STROKE_WIDTH}" fill="none" stroke="{DARK_GREY}" stroke-width="{FRAME_STROKE_WIDTH}"/>',
        f'<rect x="4" y="4" width="{SCREEN_WIDTH - 8}" height="{HEADER_HEIGHT - 4}" fill="{DARK_GREY}"/>',
        f'<text x="{TEXT_LEFT}" y="25" font-family="{FONT_FAMILY}" font-size="14" letter-spacing="2" fill="{LIGHT_GREY}">[ CONTRIBUTIONS ]</text>',
        f'<text x="{SCREEN_WIDTH - TEXT_LEFT}" y="25" font-family="{FONT_FAMILY}" font-size="14" letter-spacing="2" fill="{NEON_GREEN}" text-anchor="end">PAST YEAR</text>',
        text_line(TEXT_LEFT, STATS_BASELINE, 14, stats, weight="bold"),
        text_line(SCREEN_WIDTH - TEXT_LEFT, STATS_BASELINE, 12, "UPDATED DAILY", anchor="end"),
        *cell_rects,
        *effects,
        '<g class="ship">', *ship_rects, "</g>",
        f'<rect width="{SCREEN_WIDTH}" height="{screen_height}" fill="url(#scanlines)"/>',
        "</svg>",
    ]
    return "\n".join(parts)


def self_check():
    # streak rules: an empty today does not break the streak
    sample = [{"date": "2026-01-0" + str(day), "count": count} for day, count in zip(range(1, 7), (1, 0, 2, 3, 4, 0))]
    assert streaks(sample) == (3, 3)
    assert activity_level(0, 10) == 0 and activity_level(10, 10) == LEVEL_COUNT and activity_level(1, 10) == 1


self_check()
days = load_days()
svg_text = build_svg(days)
os.makedirs(os.path.dirname(os.path.abspath(OUTPUT_PATH)), exist_ok=True)
open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n").write(svg_text)
print(f"wrote {OUTPUT_PATH}: {len(days)} days")

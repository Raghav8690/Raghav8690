"""Draws every year of GitHub contributions into profile/history.svg."""
import datetime as dt
import json
import os
import urllib.request

USER = "Raghav8690"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def gql(query, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"]},
    )
    reply = json.load(urllib.request.urlopen(request, timeout=30))
    if "errors" in reply:
        raise SystemExit(reply["errors"])
    return reply["data"]["user"]["contributionsCollection"]


def fetch():
    years = gql("query($u:String!){user(login:$u){contributionsCollection{contributionYears}}}", u=USER)
    query = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    days = {}
    for y in years["contributionYears"]:
        data = gql(query, u=USER, f=f"{y}-01-01T00:00:00Z", t=f"{y}-12-31T23:59:59Z")
        for week in data["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    return days


def text(x, y, s, color, size=15):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}">{s}</text>'


def render(days):
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
    days = {dt.date.fromisoformat(k): v for k, v in days.items() if k <= today.isoformat()}
    active = [d for d, n in days.items() if n]
    years = range(today.year, min(active).year - 1, -1)
    height = 92 + 120 * len(years)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}">',
           '<style>.c{animation:f .4s both}@keyframes f{from{opacity:0}}'
           '@media (prefers-reduced-motion:reduce){.c{animation:none}}</style>',
           f'<rect x="2" y="2" width="896" height="{height - 4}" fill="#0D0C22" stroke="#F2E6C9" stroke-width="2"/>',
           '<rect x="3" y="3" width="894" height="30" fill="#5B3FA8"/>',
           text(14, 23, "rahul@kali: ~ $ git log --all-time", "#F2E6C9", 14),
           text(20, 62, f"{sum(days.values())} contributions since {min(active):%d %b %Y}, "
                        f"updated {today:%d %b %Y}", "#9BE564", 17)]
    for row, year in enumerate(years):
        top = 84 + 120 * row
        first = dt.date(year, 1, 1)
        offset = (first.weekday() + 1) % 7
        total = sum(n for d, n in days.items() if d.year == year)
        out += [text(20, top + 40, year, "#F26B2A", 20), text(20, top + 62, f"{total} total", "#2EC4B6", 13)]
        columns = {}
        day = first
        while day.year == year and day <= today:
            column, weekday = divmod((day - first).days + offset, 7)
            n = days.get(day, 0)
            color = ["#221F4D", "#14605F", "#1FA5A0", "#2EC4B6", "#9BE564"][
                0 if n == 0 else 1 if n < 3 else 2 if n < 6 else 3 if n < 10 else 4]
            columns.setdefault(column, []).append(
                f'<rect x="{120 + column * 14}" y="{top + weekday * 14}" width="12" height="12" fill="{color}"/>')
            day += dt.timedelta(days=1)
        for column, cells in columns.items():
            out.append(f'<g class="c" style="animation-delay:{column * 0.03:.2f}s">{"".join(cells)}</g>')
    os.makedirs("profile", exist_ok=True)
    with open("profile/history.svg", "w") as f:
        f.write("".join(out) + "</svg>")


if __name__ == "__main__":
    render(fetch())

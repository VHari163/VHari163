import json, math, os, sys, urllib.request, datetime as dt

def fetch():
    now = dt.datetime.now(dt.timezone.utc)
    q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
    contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    v = {"u": os.environ["GH_USER"], "f": (now - dt.timedelta(days=30)).strftime("%Y-%m-%dT00:00:00Z"), "t": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": v}).encode(),
                                 {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    r = json.load(urllib.request.urlopen(req))
    if "errors" in r:
        sys.exit(str(r["errors"]))
    weeks = r["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(int(d["date"][-2:]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]][-31:]

def draw(data):
    top = max(5, math.ceil(max(c for _, c in data) / 5) * 5)
    pts = [(70 + i * 900 / (len(data) - 1), 300 - c * 230 / top) for i, (_, c) in enumerate(data)]
    path = "M%.1f %.1f" % pts[0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        m = (x1 + x2) / 2
        path += " C%.1f %.1f %.1f %.1f %.1f %.1f" % (m, y1, m, y2, x2, y2)
    lengths = [0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 360" font-family="Segoe UI,sans-serif" font-size="12" fill="#fb923c">',
         '<rect x="1" y="1" width="998" height="358" fill="#0d1117" stroke="#7c2d12"/>',
         '<text x="500" y="38" font-size="18" font-weight="600" text-anchor="middle">Contribution Activity</text>']
    for k in range(6):
        y = 300 - k * 46
        s.append(f'<path d="M70 {y}H970" stroke="#7c2d12" stroke-dasharray="2 3"/><text x="58" y="{y+4}" text-anchor="end">{top*k/5:g}</text>')
    s.append(f'<path d="{path}" fill="none" stroke="#ea580c" stroke-width="3" pathLength="1" stroke-dasharray="1 1">'
             '<animate attributeName="stroke-dashoffset" values="1;0;0" keyTimes="0;0.6;1" dur="8s" repeatCount="indefinite"/></path>')
    for (x, y), (day, c), n in zip(pts, data, lengths):
        t = 0.001 + 0.6 * n / lengths[-1]
        s.append(f'<text x="{x:.1f}" y="320" text-anchor="middle">{day}</text>'
                 f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff"><title>{c}</title>'
                 f'<animate attributeName="opacity" values="0;1;1" keyTimes="0;{t:.3f};1" calcMode="discrete" dur="8s" repeatCount="indefinite"/></circle>')
    s.append('<text x="500" y="345" text-anchor="middle">Days</text></svg>')
    return "".join(s)

if __name__ == "__main__":
    os.makedirs("profile", exist_ok=True)
    open("profile/activity.svg", "w").write(draw(fetch()))

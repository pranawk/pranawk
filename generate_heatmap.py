#!/usr/bin/env python3
"""Generate a GitHub contribution-style SVG for Codeforces handle pranawk3."""
import json, urllib.request, datetime, os, math

HANDLE = os.environ.get('CF_HANDLE', 'pranawk3')
OUTPUT = os.environ.get('OUTPUT', 'assets/codeforces-heatmap.svg')
DAYS = int(os.environ.get('DAYS', '365'))
URL = f'https://codeforces.com/api/user.status?handle={HANDLE}'
req = urllib.request.Request(URL, headers={'User-Agent': 'github-readme-codeforces-heatmap/1.0'})
with urllib.request.urlopen(req, timeout=30) as response:
    payload = json.load(response)
if payload.get('status') != 'OK':
    raise RuntimeError('Codeforces API returned an unsuccessful response')

now = datetime.date.today()
start = now - datetime.timedelta(days=DAYS-1)
# Align the grid to Sunday, similar to contribution calendars.
grid_start = start - datetime.timedelta(days=(start.weekday()+1)%7)
counts = {}
for submission in payload.get('result', []):
    day = datetime.date.fromtimestamp(submission['creationTimeSeconds'])
    if start <= day <= now:
        counts[day] = counts.get(day, 0) + 1

max_count = max(counts.values(), default=0)
colors = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353']
def color(n):
    if not n: return colors[0]
    if max_count <= 1: level = 4
    else: level = min(4, max(1, math.ceil(n / max_count * 4)))
    return colors[level]

cell, gap, left, top = 12, 3, 34, 28
num_weeks = ((now-grid_start).days//7)+1
width = left + num_weeks*(cell+gap)+8
height = top + 7*(cell+gap)+28
months = []
for week in range(num_weeks):
    d = grid_start + datetime.timedelta(days=week*7)
    if d.month != (grid_start + datetime.timedelta(days=max(0,week-1)*7)).month or week == 0:
        if start <= d <= now or (d < start and d.month == start.month):
            months.append((week,d.strftime('%b')))
# SVG with dark GitHub-style canvas; tooltips contain date and count.
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
         '<rect width="100%" height="100%" rx="8" fill="#0d1117"/>',
         '<style>text{font-family:system-ui,-apple-system,Segoe UI,Arial,sans-serif;fill:#8b949e;font-size:10px}.cell{stroke:#30363d;stroke-width:.5}</style>',
         f'<text x="{left}" y="16" font-size="12" fill="#c9d1d9">Codeforces activity · @{HANDLE} · last {DAYS} days</text>']
for week, label in months:
    parts.append(f'<text x="{left+week*(cell+gap)}" y="24">{label}</text>')
for row, label in enumerate(['Mon','','Wed','','Fri','','']):
    if label: parts.append(f'<text x="4" y="{top+row*(cell+gap)+9}">{label}</text>')
for day_offset in range((now-grid_start).days+1):
    day = grid_start + datetime.timedelta(days=day_offset)
    if day < start: continue
    week = day_offset//7
    row = (day.weekday()+1)%7 # Sunday=0
    n = counts.get(day,0)
    x,y = left+week*(cell+gap), top+row*(cell+gap)
    parts.append(f'<rect class="cell" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{color(n)}"><title>{day.isoformat()}: {n} submissions</title></rect>')
parts += [f'<text x="{left}" y="{height-8}">Less</text>']
for i,c in enumerate(colors):
    parts.append(f'<rect x="{width-100+i*17}" y="{height-19}" width="12" height="12" rx="2" fill="{c}"/>')
parts += ['</svg>']
os.makedirs(os.path.dirname(OUTPUT) or '.', exist_ok=True)
with open(OUTPUT,'w',encoding='utf-8') as f: f.write('\n'.join(parts))
print(f'Generated {OUTPUT}: {len(counts)} active days, {sum(counts.values())} submissions')

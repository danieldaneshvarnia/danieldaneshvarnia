"""Render the profile owner's GitHub contribution summary with the workflow token."""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ['totalCommitContributions', 'totalPullRequestContributions',
          'totalIssueContributions', 'totalPullRequestReviewContributions']


def fetch(now):
    query = '''query($login:String!, $start:DateTime!, $end:DateTime!) {
        user(login:$login) { contributionsCollection(from:$start, to:$end) {
          %s
        } }
    }''' % ' '.join(FIELDS)
    variables = {'login': os.environ['GITHUB_REPOSITORY_OWNER'],
                 'start': (now-timedelta(days=30)).isoformat(), 'end': now.isoformat()}
    request = urllib.request.Request('https://api.github.com/graphql',
        data=json.dumps({'query': query, 'variables': variables}).encode(),
        headers={'Authorization': 'Bearer '+os.environ['GH_TOKEN'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=25) as resp:
        result = json.load(resp)
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    data = result['data']['user']['contributionsCollection']
    return [int(data[key]) for key in FIELDS]


def render(values, stamp):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="145" viewBox="0 0 900 145">',
           '<rect width="900" height="145" rx="16" fill="#0b1424"/>',
           '<g font-family="DejaVu Sans Mono, monospace" fill="#b4c5df" font-size="16">',
           '<text x="28" y="34">LAST 30 DAYS</text>',
           f'<text x="872" y="34" text-anchor="end">{stamp}</text>']
    for i, (label, value, color) in enumerate(zip(['Commits', 'Pull requests', 'Issues', 'Reviews'], values,
            ['#79afff', '#51e2cf', '#ffae74', '#c2adff'])):
        x = 28+225*i
        svg.append(f'<text x="{x}" y="88" font-size="36" fill="{color}">{value}</text>')
        svg.append(f'<text x="{x}" y="121" font-size="19">{label}</text>')
    return ''.join(svg)+'</g></svg>'


if __name__ == '__main__':
    now = datetime.now(timezone.utc)
    Path('assets/activity.svg').write_text(render(fetch(now), now.strftime('UPDATED %Y-%m-%d UTC')))

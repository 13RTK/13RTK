"""Update only the contribution tables in the profile README."""
from collections import defaultdict
import json
from pathlib import Path
import sys

pages = [page["data"]["search"] for page in json.load(sys.stdin)]
pulls = [pr for page in pages for pr in page["nodes"]]
if not pulls or len(pulls) != pages[0]["issueCount"]:
    raise ValueError("Incomplete public pull request results")

groups = defaultdict(list)
for pr in sorted(pulls, key=lambda item: item["createdAt"]):
    groups[pr["repository"]["nameWithOwner"]].append(pr)

repos = sorted(groups, key=lambda repo: (len(groups[repo]), groups[repo][-1]["createdAt"]), reverse=True)


def date_link(url, pr):
    return f"[{pr['createdAt'][:10]}]({url}/pull/{pr['number']})"


def table(names, full=False):
    first = " First PR |" if full else ""
    lines = [f"| Repository | Stars | Merged / Total |{first} Latest PR |",
             "| :--- | ---: | ---: |" + (" ---: |" if full else "") + " ---: |"]
    for repo in names:
        items = groups[repo]
        url = f"https://github.com/{repo}"
        stars = items[-1]["repository"]["stargazerCount"]
        merged = sum(pr["merged"] for pr in items)
        count = f"[{merged} / {len(items)}]({url}/pulls?q=is%3Apr+author%3A13RTK)"
        first = f" {date_link(url, items[0])} |" if full else ""
        lines.append(f"| [{repo}]({url}) | {stars:,} | {count} |{first} {date_link(url, items[-1])} |")
    return "\n".join(lines)


summary = (f"**{len(repos)}** repositories · **{len(pulls)}** pull requests · "
           f"**{sum(pr['merged'] for pr in pulls)}** merged")
block = f"""{summary}

{table(repos[:5])}

<details>
<summary>View all {len(repos)} repositories and PR dates</summary>

{table(repos, full=True)}

</details>"""

readme = Path("README.md")
before, start, rest = readme.read_text().partition("<!-- contributions:start -->")
_, end, after = rest.partition("<!-- contributions:end -->")
if not start or not end:
    raise ValueError("Missing contribution markers")
readme.write_text(f"{before}{start}\n{block}\n{end}{after}")

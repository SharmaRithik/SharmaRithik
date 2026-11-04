"""Draw pr-bars.svg from the PRs GitHub reports for SharmaRithik."""
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

USER = "SharmaRithik"
PROJECTS = [
    ("LLVM", "llvm/llvm-project"),
    ("llama.cpp", "ggml-org/llama.cpp"),
    ("ONNX Runtime", "microsoft/onnxruntime"),
]
OUTPUT = Path(__file__).resolve().parents[2] / "pr-bars.svg"

BAR_X = 120
MAX_BAR = 400
BAR_HEIGHT = 14
ROW_HEIGHT = 34
RADIUS = 4
LABEL_GAP = 10

STYLE = """\
  <style>
    text { font-family: system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 13px; }
    .name { fill: #1f2328; font-size: 14px; font-weight: 600; }
    .value { fill: #59636e; }
    .bar { fill: #2a78d6; }
    @media (prefers-color-scheme: dark) {
      .name { fill: #f0f6fc; }
      .value { fill: #9198a1; }
      .bar { fill: #3987e5; }
    }
  </style>"""


def count_prs(repo):
    query = urllib.parse.urlencode({"q": f"repo:{repo} author:{USER} is:pr", "per_page": 1})
    request = urllib.request.Request(
        f"https://api.github.com/search/issues?{query}",
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result["incomplete_results"]:
        raise RuntimeError(f"GitHub returned incomplete results for {repo}")
    return result["total_count"]


def render(rows):
    longest = max(count for _, count in rows)
    parts = []
    for index, (name, count) in enumerate(rows):
        top = 8 + index * ROW_HEIGHT
        baseline = top + 12
        parts.append(f'  <text class="name" x="0" y="{baseline}">{name}</text>')
        end = BAR_X
        if count:
            # Never narrower than the rounded end, so small counts stay visible.
            end = BAR_X + max(RADIUS, count / longest * MAX_BAR)
            side = BAR_HEIGHT - 2 * RADIUS
            parts.append(
                f'  <path class="bar" d="M{BAR_X} {top}H{end - RADIUS:.5g}'
                f"a{RADIUS} {RADIUS} 0 0 1 {RADIUS} {RADIUS}v{side}"
                f'a{RADIUS} {RADIUS} 0 0 1-{RADIUS} {RADIUS}H{BAR_X}Z"/>'
            )
        label = "1 PR" if count == 1 else f"{count} PRs"
        parts.append(f'  <text class="value" x="{end + LABEL_GAP:.5g}" y="{baseline}">{label}</text>')
        parts.append("")

    height = 8 + len(rows) * ROW_HEIGHT - (ROW_HEIGHT - BAR_HEIGHT) + 6
    width = BAR_X + MAX_BAR + 80
    body = "\n".join(parts).rstrip()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
{STYLE}

{body}
</svg>
"""


def main():
    rows = [(name, count_prs(repo)) for name, repo in PROJECTS]
    rows.sort(key=lambda row: row[1], reverse=True)
    OUTPUT.write_text(render(rows), encoding="utf-8")


if __name__ == "__main__":
    main()

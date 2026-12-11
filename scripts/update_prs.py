import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "ABCllllx666")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = Path(__file__).resolve().parent.parent / "README.md"

START_MARKER = "<!-- OPEN_SOURCE_PRS_START -->"
END_MARKER = "<!-- OPEN_SOURCE_PRS_END -->"


def api_get(url: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def format_stars(count: int) -> str:
    if count >= 1000:
        return f"★{count / 1000:.1f}k"
    return f"★{count}"


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def fetch_merged_external_prs() -> list[dict]:
    query = f"is:pr is:merged author:{USERNAME} -user:{USERNAME}"
    url = (
        "https://api.github.com/search/issues?q="
        + urllib.parse.quote(query)
        + "&sort=updated&order=desc&per_page=50"
    )
    data = api_get(url)
    items = data.get("items", [])

    repo_stars: dict[str, int] = {}
    rows: list[dict] = []

    for item in items:
        repo_url = item.get("repository_url", "")
        repo_name = repo_url.split("/repos/")[-1] if "/repos/" in repo_url else ""
        if not repo_name:
            continue

        if repo_name not in repo_stars:
            try:
                repo_info = api_get(f"https://api.github.com/repos/{repo_name}")
                repo_stars[repo_name] = int(repo_info.get("stargazers_count", 0))
            except Exception:
                repo_stars[repo_name] = 0

        merged_date = (item.get("closed_at") or item.get("updated_at") or "")[:10]
        rows.append(
            {
                "repo": repo_name,
                "repo_url": f"https://github.com/{repo_name}",
                "stars": repo_stars[repo_name],
                "number": item["number"],
                "title": item.get("title", ""),
                "pr_url": item["html_url"],
                "date": merged_date,
            }
        )

    rows.sort(key=lambda r: (r["date"], r["stars"]), reverse=True)
    return rows


def render_section(rows: list[dict]) -> str:
    if not rows:
        return "持续贡献中，已合入的外部开源 PR 将自动同步展示在这里。"

    lines = [
        "<details open>",
        f"<summary>全部已合入外部开源 PR（{len(rows)}）</summary>",
        "",
        "| 仓库 | Star | PR | 合入日期 |",
        "| :--- | :---: | :--- | :---: |",
    ]
    for r in rows:
        title = escape_cell(r["title"])
        if len(title) > 72:
            title = title[:69] + "..."
        lines.append(
            f"| [{r['repo']}]({r['repo_url']}) | {format_stars(r['stars'])} | "
            f"[#{r['number']}]({r['pr_url']}) {title} | {r['date']} |"
        )
    lines.append("")
    lines.append("</details>")
    return "\n".join(lines)


def main() -> None:
    readme = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        flags=re.DOTALL,
    )
    if not pattern.search(readme):
        raise RuntimeError("Markers not found in README.md")

    rows = fetch_merged_external_prs()
    replacement = f"{START_MARKER}\n{render_section(rows)}\n{END_MARKER}"
    updated = pattern.sub(replacement, readme, count=1)

    if updated != readme:
        README_PATH.write_text(updated, encoding="utf-8")
        print(f"Updated README.md with {len(rows)} merged external PR(s).")
    else:
        print("README.md is already up to date.")


if __name__ == "__main__":
    main()

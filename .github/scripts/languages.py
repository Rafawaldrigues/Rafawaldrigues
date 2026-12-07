"""Draw the "Most used languages" card from the public repositories."""
import json
import os
import urllib.request

USER = "Rafawaldrigues"
HIDDEN = {"Makefile", "Dockerfile"}
COLORS = {
    "Assembly": "#6E4C13", "C": "#555555", "C++": "#f34b7d", "CSS": "#663399",
    "HTML": "#e34c26", "Java": "#b07219", "JavaScript": "#f1e05a", "Kotlin": "#A97BFF",
    "Python": "#3572A5", "Shell": "#89e051", "Swift": "#F05138", "TypeScript": "#3178c6",
}
THEMES = {
    "languages.svg": {"bg": "#ffffff", "border": "#d0d7de", "title": "#0969da", "text": "#1f2328"},
    "languages-dark.svg": {"bg": "#0d1117", "border": "#30363d", "title": "#58a6ff", "text": "#c9d1d9"},
}


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "languages-card"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def top_languages(count=6):
    totals = {}
    for repo in api(f"/users/{USER}/repos?type=owner&per_page=100"):
        if repo["fork"] or repo["name"] == USER:
            continue
        for name, size in api(f"/repos/{USER}/{repo['name']}/languages").items():
            if name not in HIDDEN:
                totals[name] = totals.get(name, 0) + size
    top = sorted(totals.items(), key=lambda item: -item[1])[:count]
    shown = sum(size for _, size in top)
    return [(name, size / shown) for name, size in top]


def render(languages, theme):
    bar, legend, x = [], [], 25.0
    for index, (name, share) in enumerate(languages):
        color = COLORS.get(name, "#8b949e")
        width = share * 270
        bar.append(f'<rect x="{x:.2f}" y="55" width="{width:.2f}" height="8" fill="{color}"/>')
        x += width
        column, row = index % 2, index // 2
        left, top = 25 + column * 145, 90 + row * 25
        legend.append(
            f'<circle cx="{left + 5}" cy="{top - 4}" r="5" fill="{color}"/>'
            f'<text x="{left + 15}" y="{top}">{name} {share:.2%}</text>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="165" viewBox="0 0 320 165" '
        'font-family="Segoe UI, Ubuntu, sans-serif" font-size="11" role="img" aria-label="Most used languages">'
        f'<rect x="0.5" y="0.5" width="319" height="164" rx="5" fill="{theme["bg"]}" stroke="{theme["border"]}"/>'
        f'<text x="25" y="35" font-size="17" font-weight="600" fill="{theme["title"]}">Most Used Languages</text>'
        '<clipPath id="bar"><rect x="25" y="55" width="270" height="8" rx="4"/></clipPath>'
        f'<g clip-path="url(#bar)">{"".join(bar)}</g>'
        f'<g fill="{theme["text"]}">{"".join(legend)}</g></svg>\n'
    )


if __name__ == "__main__":
    languages = top_languages()
    for filename, theme in THEMES.items():
        with open(filename, "w", encoding="utf-8") as output:
            output.write(render(languages, theme))
    print(", ".join(f"{name} {share:.1%}" for name, share in languages))

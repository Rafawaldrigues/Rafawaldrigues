"""Draw the "Most used languages" card from the public repositories."""
import json
import os
import urllib.request

USER = "Rafawaldrigues"
HIDDEN = {"Assembly", "CSS", "Dockerfile", "HTML", "Java", "Kotlin", "Lex", "Makefile", "Portugol", "Shell", "Swift", "Yacc"}
COLORS = {
    "Assembly": "#6E4C13", "C": "#555555", "C++": "#f34b7d", "CSS": "#663399",
    "HTML": "#e34c26", "Java": "#b07219", "JavaScript": "#f1e05a", "Kotlin": "#A97BFF",
    "Python": "#3572A5", "Shell": "#89e051", "Swift": "#F05138", "TypeScript": "#3178c6",
}

def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "languages-card"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def top_languages(count=6):
    sizes, repos = {}, {}
    for repo in api(f"/users/{USER}/repos?type=owner&per_page=100"):
        if repo["fork"] or repo["name"] == USER:
            continue
        for name, size in api(f"/repos/{USER}/{repo['name']}/languages").items():
            if name not in HIDDEN:
                sizes[name] = sizes.get(name, 0) + size
                repos[name] = repos.get(name, 0) + 1
    # Weigh size and number of repositories equally, so one large project does not hide the rest.
    scores = {name: (sizes[name] * repos[name]) ** 0.5 for name in sizes}
    top = sorted(scores.items(), key=lambda item: -item[1])[:count]
    shown = sum(score for _, score in top)
    return [(name, score / shown) for name, score in top]


def render(languages):
    bar, legend, x = [], [], 0.0
    rows = (len(languages) + 1) // 2
    for index, (name, share) in enumerate(languages):
        color = COLORS.get(name, "#8b949e")
        width = share * 250
        bar.append(f'<rect x="{x:.2f}" y="0" width="{width:.2f}" height="8" fill="{color}"/>')
        x += width
        left, top = (index // rows) * 150, 25 + (index % rows) * 25
        legend.append(
            f'<circle cx="{left + 5}" cy="{top + 6}" r="5" fill="{color}"/>'
            f'<text x="{left + 15}" y="{top + 10}">{name} {share:.2%}</text>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="165" viewBox="0 0 300 165" '
        'font-family="Segoe UI, Ubuntu, sans-serif" role="img" aria-label="Most used languages">'
        '<rect x="0.5" y="0.5" width="299" height="164" rx="4.5" fill="#151515" stroke="#e4e2e2"/>'
        '<text x="25" y="35" font-size="18" font-weight="600" fill="#fff">Most Used Languages</text>'
        '<g transform="translate(25, 55)">'
        '<clipPath id="bar"><rect width="250" height="8" rx="4"/></clipPath>'
        f'<g clip-path="url(#bar)">{"".join(bar)}</g>'
        f'<g font-size="11" fill="#9f9f9f">{"".join(legend)}</g></g></svg>\n'
    )


if __name__ == "__main__":
    languages = top_languages()
    with open("languages.svg", "w", encoding="utf-8") as output:
        output.write(render(languages))
    print(", ".join(f"{name} {share:.1%}" for name, share in languages))

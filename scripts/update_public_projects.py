import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


OWNER = "Praveens777"
PROFILE_REPOSITORY = OWNER.lower()
README = Path(__file__).resolve().parents[1] / "README.md"
START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"


def fetch_repositories():
    repositories = []
    page = 1

    while True:
        url = (
            f"https://api.github.com/users/{OWNER}/repos"
            f"?type=owner&sort=updated&per_page=100&page={page}"
        )
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-readme-project-sync",
        }
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        request = Request(url, headers=headers)
        with urlopen(request, timeout=30) as response:
            page_repositories = json.load(response)

        repositories.extend(page_repositories)
        if len(page_repositories) < 100:
            break
        page += 1

    return [
        repository
        for repository in repositories
        if repository["owner"]["login"].lower() == OWNER.lower()
        and repository["name"].lower() != PROFILE_REPOSITORY
        and not repository["fork"]
    ]


def render_repository(repository):
    description = " ".join((repository.get("description") or "No description yet.").split())
    description = description.replace("|", "&#124;")
    language = repository.get("language")
    language_label = f" · `{language}`" if language else ""
    return f"- **[{repository['name']}]({repository['html_url']})** — {description}{language_label}"


def main():
    readme = README.read_text(encoding="utf-8")
    if readme.count(START_MARKER) != 1 or readme.count(END_MARKER) != 1:
        raise ValueError("README must contain exactly one pair of project-list markers")

    start = readme.index(START_MARKER) + len(START_MARKER)
    end = readme.index(END_MARKER)
    if start >= end:
        raise ValueError("Project-list markers are out of order")

    repositories = fetch_repositories()
    project_list = "\n" + "\n".join(map(render_repository, repositories)) + "\n"
    if not repositories:
        project_list = "\n_No public projects found yet._\n"

    updated_readme = readme[:start] + project_list + readme[end:]
    if updated_readme != readme:
        README.write_text(updated_readme, encoding="utf-8")


if __name__ == "__main__":
    main()

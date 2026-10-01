import os
import base64

import httpx
from dotenv import load_dotenv
from langchain_core.tools import tool


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

GITHUB_API = "https://api.github.com"


# ============================================================
# GITHUB API REQUEST
# ============================================================

def github_request(
    method: str,
    endpoint: str,
    params: dict | None = None,
    json_data: dict | None = None,
):
    """
    Make an authenticated GitHub API request.
    """

    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise RuntimeError(
            "GITHUB_TOKEN is not configured in .env"
        )

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    with httpx.Client(timeout=30.0) as client:

        response = client.request(
            method,
            f"{GITHUB_API}{endpoint}",
            headers=headers,
            params=params,
            json=json_data,
        )

    if response.status_code >= 400:

        raise RuntimeError(
            f"GitHub API error "
            f"{response.status_code}: "
            f"{response.text}"
        )

    return response.json()


# ============================================================
# GET AUTHENTICATED USER
# ============================================================

@tool
def get_github_user() -> str:
    """
    Get information about the authenticated GitHub user.
    """

    user = github_request(
        "GET",
        "/user",
    )

    return (
        f"GitHub User\n"
        f"Login: {user['login']}\n"
        f"Name: {user.get('name')}\n"
        f"Public repositories: {user['public_repos']}"
    )


# ============================================================
# GET MY GITHUB USERNAME
# ============================================================

def get_authenticated_username() -> str:

    user = github_request(
        "GET",
        "/user",
    )

    return user["login"]


# ============================================================
# LIST MY REPOSITORIES ONLY
# ============================================================

@tool
def list_repositories() -> str:
    """
    List repositories owned by the authenticated GitHub user.

    This does NOT search public GitHub repositories.
    It only returns repositories owned by the logged-in user.
    """

    username = get_authenticated_username()

    repositories = github_request(
        "GET",
        "/user/repos",
        params={
            "per_page": 100,
            "sort": "updated",
            "affiliation": "owner",
        },
    )

    # Extra ownership protection
    repositories = [
        repo
        for repo in repositories
        if repo.get("owner", {}).get("login") == username
    ]

    if not repositories:
        return "No repositories owned by you were found."

    results = []

    for repo in repositories:

        results.append(
            f"Name: {repo['full_name']}\n"
            f"Description: "
            f"{repo.get('description') or 'No description'}\n"
            f"Private: {repo['private']}\n"
            f"URL: {repo['html_url']}"
        )

    return "\n\n".join(results)


# ============================================================
# CHECK REPOSITORY OWNERSHIP
# ============================================================

def verify_repository_owner(
    owner: str,
) -> bool:
    """
    Check whether the repository owner is
    the authenticated GitHub user.
    """

    username = get_authenticated_username()

    return owner.lower() == username.lower()


# ============================================================
# GET MY REPOSITORY
# ============================================================

@tool
def get_repository(
    owner: str,
    repo: str,
) -> str:
    """
    Get information about one of the authenticated
    user's own GitHub repositories.

    Example:
        owner = your_username
        repo = your_repository
    """

    if not verify_repository_owner(owner):

        return (
            "Access denied. "
            "This GitHub tool only works with "
            "your own repositories."
        )

    repository = github_request(
        "GET",
        f"/repos/{owner}/{repo}",
    )

    return (
        f"Repository: {repository['full_name']}\n"
        f"Description: "
        f"{repository.get('description') or 'No description'}\n"
        f"Language: "
        f"{repository.get('language') or 'Unknown'}\n"
        f"Stars: {repository['stargazers_count']}\n"
        f"Forks: {repository['forks_count']}\n"
        f"Open Issues: {repository['open_issues_count']}\n"
        f"Private: {repository['private']}\n"
        f"URL: {repository['html_url']}"
    )


# ============================================================
# SEARCH ISSUES IN MY REPOSITORY
# ============================================================

@tool
def search_issues(
    owner: str,
    repo: str,
    query: str,
    top_k: int = 10,
) -> str:
    """
    Search issues only inside one of your repositories.
    """

    if not verify_repository_owner(owner):

        return (
            "Access denied. "
            "This tool only works with "
            "your own repositories."
        )

    search_query = (
        f"{query} "
        f"is:issue "
        f"repo:{owner}/{repo}"
    )

    data = github_request(
        "GET",
        "/search/issues",
        params={
            "q": search_query,
            "per_page": top_k,
        },
    )

    items = data.get(
        "items",
        [],
    )

    if not items:
        return "No issues found."

    results = []

    for index, issue in enumerate(
        items,
        start=1,
    ):

        results.append(
            f"Result {index}\n"
            f"Title: "
            f"{issue.get('title', 'No title')}\n"
            f"State: "
            f"{issue.get('state', 'Unknown')}\n"
            f"URL: "
            f"{issue.get('html_url', 'No URL')}\n"
            f"Body: "
            f"{issue.get('body') or 'No description'}"
        )

    return "\n\n".join(results)


# ============================================================
# GET FILE CONTENT
# ============================================================

@tool
def get_file_content(
    owner: str,
    repo: str,
    path: str,
    ref: str = "main",
) -> str:
    """
    Get the content of a file from one of your
    GitHub repositories.
    """

    if not verify_repository_owner(owner):

        return (
            "Access denied. "
            "This tool only works with "
            "your own repositories."
        )

    data = github_request(
        "GET",
        f"/repos/{owner}/{repo}/contents/{path}",
        params={
            "ref": ref,
        },
    )

    if isinstance(data, list):

        return (
            "The specified path is a directory, "
            "not a file."
        )

    if data.get("type") != "file":

        return (
            "The specified path is not a file."
        )

    content = data.get(
        "content",
        "",
    )

    decoded_content = base64.b64decode(
        content
    ).decode(
        "utf-8",
        errors="replace",
    )

    return (
        f"File: {data['path']}\n"
        f"SHA: {data['sha']}\n"
        f"Branch: {ref}\n\n"
        f"--- FILE CONTENT ---\n"
        f"{decoded_content}"
    )


# ============================================================
# LIST FILES
# ============================================================

@tool
def list_files(
    owner: str,
    repo: str,
    path: str = "",
    ref: str = "main",
) -> str:
    """
    List files and directories inside one of
    your GitHub repositories.
    """

    if not verify_repository_owner(owner):

        return (
            "Access denied. "
            "This tool only works with "
            "your own repositories."
        )

    data = github_request(
        "GET",
        f"/repos/{owner}/{repo}/contents/{path}",
        params={
            "ref": ref,
        },
    )

    if not isinstance(data, list):

        return (
            "The specified path is a file. "
            "Use get_file_content() instead."
        )

    results = []

    for item in data:

        item_type = (
            "DIR"
            if item["type"] == "dir"
            else "FILE"
        )

        results.append(
            f"{item_type}: {item['path']}"
        )

    if not results:
        return "No files found."

    return "\n".join(results)


# ============================================================
# SEARCH CODE
# ============================================================

@tool
def search_code(
    owner: str,
    repo: str,
    query: str,
    top_k: int = 10,
) -> str:
    """
    Search code only inside one of your
    GitHub repositories.
    """

    if not verify_repository_owner(owner):

        return (
            "Access denied. "
            "This tool only works with "
            "your own repositories."
        )

    search_query = (
        f"{query} "
        f"repo:{owner}/{repo}"
    )

    data = github_request(
        "GET",
        "/search/code",
        params={
            "q": search_query,
            "per_page": top_k,
        },
    )

    items = data.get(
        "items",
        [],
    )

    if not items:

        return "No matching code found."

    results = []

    for index, item in enumerate(
        items,
        start=1,
    ):

        results.append(
            f"Result {index}\n"
            f"File: {item['path']}\n"
            f"Repository: "
            f"{item['repository']['full_name']}\n"
            f"URL: {item['html_url']}"
        )

    return "\n\n".join(results)


# ============================================================
# GITHUB TOOL LIST
# ============================================================

github_tools = [
    get_github_user,
    list_repositories,
    get_repository,
    search_issues,
    get_file_content,
    list_files,
    search_code,
]
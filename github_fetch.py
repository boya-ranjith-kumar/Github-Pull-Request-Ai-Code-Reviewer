import os
import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# this function takes PR URL as input and extract owner name, repo & pr_number
# if the user enters other links instead of entering PR URL , raise an error
def fetch_details(pr_url: str):
    parts = pr_url.strip("/").split("/")
    if "github.com" not in pr_url or "/pull/" not in pr_url:
        raise ValueError("Invalid GitHub PR URL. Please provide a valid Pull Request link.")
    if len(parts) < 7:
        raise ValueError("Invalid URL format. Expected format: https://github.com/owner/repo/pull/123")
    else:
        owner = parts[-4]
        repo = parts[-3]
        pr_number = parts[-1]
        return owner, repo, pr_number

# This function fetches PR details including file name, description & code difference
# https://github.com/boya-ranjith-kumar/code_review/pull/1
def fetch_pr_details(pr_url: str):
    # Fetch PR metadata + diff from GitHub API
    owner, repo, pr_number = fetch_details(pr_url)

    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
    }

    # PR metadata
    meta_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
    meta = requests.get(meta_url, headers=headers).json()

    # PR Code diff (files changed)
    files_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
    files = requests.get(files_url, headers=headers).json()

    # Build a readable Code diff string
    code_fetch = ""
    for f in files:
        code_fetch += f"\n\n### File: {f['filename']} ({f['status']})\n"
        code_fetch += f.get("patch", "[binary or no diff]")

    return {
        "title": meta.get("title", ""),
        "description": meta.get("body", ""),
        "author": meta.get("user", {}).get("login", ""),
        "diff": code_fetch,
    }


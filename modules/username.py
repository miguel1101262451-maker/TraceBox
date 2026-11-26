from typing import Any, Dict, List
import requests
from config import DEFAULT_TIMEOUT, USER_AGENT


def _check_github(username: str) -> Dict[str, Any]:
    url = f"https://api.github.com/users/{username}"
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"},
            timeout=DEFAULT_TIMEOUT,
        )
        if resp.status_code == 200:
            d = resp.json()
            return {
                "platform": "GitHub",
                "exists": True,
                "profile_url": d.get("html_url", f"https://github.com/{username}"),
                "name": d.get("name") or "",
                "bio": d.get("bio") or "",
                "blog": d.get("blog") or "",
                "location": d.get("location") or "",
                "public_repos": d.get("public_repos", 0),
            }
        return {"platform": "GitHub", "exists": False}
    except Exception:
        return {"platform": "GitHub", "exists": False, "error": "timeout/error"}


def _check_web_profile(platform: str, profile_url: str, not_found_markers: List[str]) -> Dict[str, Any]:
    try:
        resp = requests.get(
            profile_url,
            headers={"User-Agent": USER_AGENT},
            timeout=DEFAULT_TIMEOUT,
            allow_redirects=True,
        )
        body_low = resp.text.lower()
        if resp.status_code == 200 and not any(m in body_low for m in not_found_markers):
            return {
                "platform": platform,
                "exists": True,
                "profile_url": resp.url,
            }
        return {"platform": platform, "exists": False}
    except Exception:
        return {"platform": platform, "exists": False, "error": "timeout/error"}


def run_username_module(username: str) -> Dict[str, Any]:
    clean_user = username.strip().lstrip("@")
    results: List[Dict[str, Any]] = [
        _check_github(clean_user),
        _check_web_profile(
            "GitLab",
            f"https://gitlab.com/{clean_user}",
            ["page not found", "sign in · gitlab"],
        ),
        _check_web_profile(
            "Reddit",
            f"https://www.reddit.com/user/{clean_user}/",
            ["sorry, nobody on reddit goes by that name", "this account has been suspended"],
        ),
        _check_web_profile(
            "Keybase",
            f"https://keybase.io/{clean_user}",
            ["not found", "404"],
        ),
    ]

    found_profiles = [r for r in results if r.get("exists")]
    summary = f"Alias @{clean_user}: encontrado en {len(found_profiles)}/{len(results)} plataformas verificadas"

    return {
        "target": clean_user,
        "target_type": "username",
        "module": "username",
        "summary": summary,
        "data": {
            "username": clean_user,
            "found_count": len(found_profiles),
            "profiles": results,
        },
    }
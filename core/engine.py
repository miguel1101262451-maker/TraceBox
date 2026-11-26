import re
from typing import Any, Dict, List
from core.db import save_finding, save_relation
from modules.domain import run_domain_module
from modules.email_osint import run_email_module
from modules.username import run_username_module


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DOMAIN_REGEX = re.compile(r"^(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}$")


def detect_target_type(target: str) -> str:
    t = (
        target.strip()
        .lower()
        .removeprefix("https://")
        .removeprefix("http://")
        .split("/")[0]
    )
    if EMAIL_REGEX.match(t):
        return "email"
    if DOMAIN_REGEX.match(t):
        return "domain"
    return "username"


def run_investigation(target: str, case_name: str = "default") -> List[Dict[str, Any]]:
    t_type = detect_target_type(target)
    outputs: List[Dict[str, Any]] = []

    if t_type == "domain":
        res = run_domain_module(target)
        outputs.append(res)
        dom = res["data"]["domain"]
        save_finding(case_name, dom, "domain", res["module"], res["summary"], res["data"])
        for ip in res["data"]["dns"].get("A", []):
            save_relation(case_name, dom, "resolves_to_ip", ip)
        for sub in res["data"]["subdomains"]:
            save_relation(case_name, dom, "has_subdomain", sub)

    elif t_type == "email":
        res = run_email_module(target)
        outputs.append(res)
        em = res["data"]["email"]
        dom = res["data"]["domain"]
        save_finding(case_name, em, "email", res["module"], res["summary"], res["data"])
        if dom:
            save_relation(case_name, em, "belongs_to_domain", dom)

    else:
        res = run_username_module(target)
        outputs.append(res)
        usr = res["data"]["username"]
        save_finding(case_name, usr, "username", res["module"], res["summary"], res["data"])
        for prof in res["data"]["profiles"]:
            if prof.get("exists"):
                save_relation(case_name, usr, "found_on_platform", prof["platform"])
                if prof.get("blog"):
                    save_relation(case_name, usr, "links_url", prof["blog"])

    return outputs
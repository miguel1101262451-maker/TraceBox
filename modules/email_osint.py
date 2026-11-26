import hashlib
from typing import Any, Dict, List
from modules.domain import _query_dns_doh


FREE_PROVIDERS = {
    "gmail.com",
    "outlook.com",
    "hotmail.com",
    "yahoo.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "gmx.com",
    "yandex.com",
}


def _build_dorks(email: str, domain: str) -> List[str]:
    return [
        f'"{email}"',
        f'"{email}" site:github.com',
        f'"{email}" site:pastebin.com',
        f'site:{domain} "@{domain}"',
    ]


def run_email_module(email: str) -> Dict[str, Any]:
    clean_email = email.strip().lower()
    user_part, _, domain_part = clean_email.partition("@")
    mx_records = _query_dns_doh(domain_part, "MX") if domain_part else []
    is_free = domain_part in FREE_PROVIDERS

    md5_hash = hashlib.md5(clean_email.encode("utf-8")).hexdigest()
    sha256_hash = hashlib.sha256(clean_email.encode("utf-8")).hexdigest()
    gravatar_url = f"https://www.gravatar.com/avatar/{md5_hash}?d=404"

    provider_type = "gratuito/personal" if is_free else "corporativo/propio"
    summary = (
        f"Correo {clean_email}: dominio {provider_type}, "
        f"{len(mx_records)} registros MX"
    )

    return {
        "target": clean_email,
        "target_type": "email",
        "module": "email_osint",
        "summary": summary,
        "data": {
            "email": clean_email,
            "username_part": user_part,
            "domain": domain_part,
            "provider_type": provider_type,
            "mx_records": mx_records,
            "hashes": {
                "md5": md5_hash,
                "sha256": sha256_hash,
            },
            "gravatar_check_url": gravatar_url,
            "dorks": _build_dorks(clean_email, domain_part),
        },
    }
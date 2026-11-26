from typing import Any, Dict, List
import requests
from config import DEFAULT_TIMEOUT, USER_AGENT


def _query_dns_doh(domain: str, record_type: str) -> List[str]:
    """Consulta DNS via Cloudflare DoH para evitar problemas en Windows."""
    try:
        resp = requests.get(
            "https://cloudflare-dns.com/dns-query",
            params={"name": domain, "type": record_type},
            headers={"Accept": "application/dns-json", "User-Agent": USER_AGENT},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        payload = resp.json()
        answers = payload.get("Answer", [])
        return [str(item.get("data", "")).strip() for item in answers if item.get("data")]
    except Exception:
        return []


def _get_subdomains_crtsh(domain: str) -> List[str]:
    """Obtiene subdominios registrados en Certificate Transparency logs."""
    found = set()
    try:
        resp = requests.get(
            "https://crt.sh/",
            params={"q": f"%.{domain}", "output": "json"},
            headers={"User-Agent": USER_AGENT},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        rows = resp.json()
        if isinstance(rows, list):
            for row in rows:
                name_val = str(row.get("name_value", ""))
                for line in name_val.splitlines():
                    clean = line.strip().lower().lstrip("*.")
                    if clean.endswith(domain) and clean != domain:
                        found.add(clean)
    except Exception:
        pass
    return sorted(found)[:50]


def _inspect_http(domain: str) -> Dict[str, Any]:
    """Inspecciona respuesta HTTP/HTTPS, servidor y cabeceras clave."""
    for scheme in ("https", "http"):
        url = f"{scheme}://{domain}"
        try:
            resp = requests.get(
                url,
                headers={"User-Agent": USER_AGENT},
                timeout=DEFAULT_TIMEOUT,
                allow_redirects=True,
            )
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return {
                "reachable": True,
                "final_url": resp.url,
                "status_code": resp.status_code,
                "server": headers.get("server", "desconocido"),
                "powered_by": headers.get("x-powered-by", ""),
                "hsts": "strict-transport-security" in headers,
                "csp": "content-security-policy" in headers,
                "x_frame_options": headers.get("x-frame-options", ""),
            }
        except Exception:
            continue
    return {"reachable": False}


def run_domain_module(domain: str) -> Dict[str, Any]:
    clean_domain = (
        domain.strip()
        .lower()
        .removeprefix("https://")
        .removeprefix("http://")
        .split("/")[0]
    )
    dns_records = {
        "A": _query_dns_doh(clean_domain, "A"),
        "AAAA": _query_dns_doh(clean_domain, "AAAA"),
        "MX": _query_dns_doh(clean_domain, "MX"),
        "NS": _query_dns_doh(clean_domain, "NS"),
        "TXT": _query_dns_doh(clean_domain, "TXT"),
    }
    subdomains = _get_subdomains_crtsh(clean_domain)
    http_info = _inspect_http(clean_domain)

    summary = (
        f"Dominio {clean_domain}: {len(dns_records['A'])} IPv4, "
        f"{len(dns_records['MX'])} MX, {len(subdomains)} subdominios CT, "
        f"HTTP={'OK' if http_info.get('reachable') else 'N/A'}"
    )

    return {
        "target": clean_domain,
        "target_type": "domain",
        "module": "domain",
        "summary": summary,
        "data": {
            "domain": clean_domain,
            "dns": dns_records,
            "subdomains": subdomains,
            "http": http_info,
        },
    }
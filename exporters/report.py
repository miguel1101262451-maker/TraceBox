import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from config import DATA_DIR


def export_case_json(case_name: str, findings: List[Dict[str, Any]], relations: List[Dict[str, Any]]) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = DATA_DIR / f"report_{case_name}_{stamp}.json"
    payload = {
        "case": case_name,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "findings": findings,
        "relations": relations,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def export_case_markdown(case_name: str, findings: List[Dict[str, Any]], relations: List[Dict[str, Any]]) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = DATA_DIR / f"report_{case_name}_{stamp}.md"

    lines = [
        f"# Reporte OSINT — Caso: `{case_name}`",
        "",
        f"- **Fecha (UTC):** {datetime.now(timezone.utc).isoformat()}",
        f"- **Total de hallazgos:** {len(findings)}",
        f"- **Total de relaciones:** {len(relations)}",
        "",
        "## Hallazgos",
        "",
    ]

    for f in findings:
        lines.extend([
            f"### `{f['target']}` ({f['target_type']})",
            f"- **Módulo:** `{f['module']}`",
            f"- **Resumen:** {f['summary']}",
            "",
        ])

    lines.extend(["## Relaciones detectadas", ""])
    for r in relations:
        lines.append(f"- `{r['source_entity']}` --[{r['relation_type']}]--> `{r['target_entity']}`")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from config import APP_NAME, HOST, PORT, VERSION, WEB_DIR
from core.db import get_case_findings, get_case_relations, init_db, list_cases
from core.engine import run_investigation
from exporters.report import export_case_json, export_case_markdown


ETHICAL_BANNER = (
    f"[{APP_NAME} v{VERSION}] Uso ético y legal: solo fuentes abiertas (OSINT) "
    "y objetivos autorizados."
)


class TraceBoxHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_html(self, html_text: str, status: int = 200) -> None:
        raw = html_text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            html_file = WEB_DIR / "index.html"
            if html_file.exists():
                self._send_html(html_file.read_text(encoding="utf-8"))
            else:
                self._send_html("<h1>TraceBox OSINT</h1><p>Falta web/index.html</p>", 404)
            return

        if parsed.path == "/api/state":
            qs = parse_qs(parsed.query)
            case_name = qs.get("case", ["default"])[0]
            self._send_json({
                "case": case_name,
                "cases": list_cases(),
                "findings": get_case_findings(case_name),
                "relations": get_case_relations(case_name),
            })
            return

        self._send_json({"error": "Ruta no encontrada"}, 404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            self._send_json({"error": "JSON inválido"}, 400)
            return

        if parsed.path == "/api/scan":
            target = str(data.get("target", "")).strip()
            case_name = str(data.get("case", "default")).strip() or "default"
            if not target:
                self._send_json({"error": "Debes indicar un target"}, 400)
                return
            results = run_investigation(target, case_name)
            self._send_json({
                "ok": True,
                "results": results,
                "findings": get_case_findings(case_name),
                "relations": get_case_relations(case_name),
            })
            return

        if parsed.path == "/api/export":
            case_name = str(data.get("case", "default")).strip() or "default"
            fmt = str(data.get("format", "md")).strip().lower()
            findings = get_case_findings(case_name)
            relations = get_case_relations(case_name)
            if fmt == "json":
                path = export_case_json(case_name, findings, relations)
            else:
                path = export_case_markdown(case_name, findings, relations)
            self._send_json({"ok": True, "path": str(path)})
            return

        self._send_json({"error": "Endpoint no encontrado"}, 404)

    def log_message(self, format: str, *args) -> None:
        return


def run_web_server() -> None:
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), TraceBoxHandler)
    print(ETHICAL_BANNER)
    print(f"[+] Panel web activo en http://{HOST}:{PORT} (Ctrl+C para detener)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Servidor detenido.")
    finally:
        server.server_close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tracebox", description=ETHICAL_BANNER)
    sub = parser.add_subparsers(dest="command")

    scan_p = sub.add_parser("scan", help="Ejecuta investigación OSINT sobre un objetivo")
    scan_p.add_argument("target", help="Dominio, correo o alias/username")
    scan_p.add_argument("--case", default="default", help="Nombre del caso (por defecto: default)")

    web_p = sub.add_parser("web", help="Inicia la interfaz web local en 127.0.0.1:8000")
    web_p.add_argument("--case", default="default", help="Caso inicial")

    exp_p = sub.add_parser("export", help="Exporta un caso a markdown o json")
    exp_p.add_argument("--case", default="default", help="Nombre del caso")
    exp_p.add_argument("--format", choices=["md", "json"], default="md", help="Formato de salida")

    return parser


def main() -> int:
    init_db()
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "scan":
        print(ETHICAL_BANNER)
        results = run_investigation(args.target, args.case)
        for item in results:
            print(f"[+] {item['summary']}")
            print(json.dumps(item["data"], indent=2, ensure_ascii=False))
        return 0

    if args.command == "web":
        run_web_server()
        return 0

    if args.command == "export":
        findings = get_case_findings(args.case)
        relations = get_case_relations(args.case)
        out = (
            export_case_json(args.case, findings, relations)
            if args.format == "json"
            else export_case_markdown(args.case, findings, relations)
        )
        print(f"[+] Reporte generado en: {out}")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
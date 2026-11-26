# 🔍 TraceBox OSINT

> **Herramienta híbrida (CLI + Panel Web Local) ligera y rápida para inteligencia de fuentes abiertas (OSINT), correlación de entidades y generación de reportes.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Donate](https://img.shields.io/badge/Donate-PayPal%20($5%20USD)-00457C?logo=paypal&logoColor=white)](https://www.paypal.com/cgi-bin/webscr?cmd=_donations&business=ladyviedaart%40gmail.com&item_name=Invitame+un+cafe+-+Lady+Vieda+Art&currency_code=USD)

---

## ⚠️ Uso Ético y Legal (Disclaimer)

**TraceBox OSINT** ha sido diseñado exclusivamente con fines educativos, de investigación defensiva, auditoría autorizada y análisis de inteligencia en **fuentes abiertas (OSINT)**.
- No realiza intrusiones, explotación de vulnerabilidades ni acceso no autorizado a sistemas privados.
- El usuario es el único responsable de cumplir con las leyes locales e internacionales aplicables.

---

## ✨ Características Principales

- **Modo Híbrido:** Úsalo desde la terminal (**CLI** estilo analista) o desde su **interfaz web local** (`http://127.0.0.1:8000`) sin dependencias pesadas.
- **Detección Automática de Objetivos:** Identifica si ingresaste un **dominio**, un **correo electrónico** o un **alias (`username`)** y ejecuta el módulo correspondiente.
- **Reconocimiento de Dominios:** Consulta registros DNS (`A`, `AAAA`, `MX`, `NS`, `TXT`) vía DoH, extrae subdominios desde *Certificate Transparency Logs* (`crt.sh`) e inspecciona cabeceras HTTP/HTTPS.
- **OSINT de Correos:** Clasifica proveedores, verifica registros MX, genera hashes MD5/SHA256 para verificación pública (Gravatar) y construye *dorks* listos para búsqueda abierta.
- **Búsqueda de Alias (`Username`):** Verifica presencia en plataformas públicas clave (GitHub, GitLab, Reddit, Keybase) extrayendo metadatos visibles del perfil.
- **Memoria Persistente en SQLite + Correlación:** Guarda casos, hallazgos y relaciones entre entidades en `data/tracebox.db`.
- **Exportación en 1 Clic:** Genera reportes limpios en **Markdown (`.md`)** y **JSON (`.json`)**.

---

## 🚀 Instalación Rápida

1. Clona este repositorio:
   ```bash
   git clone [https://github.com/TU_USUARIO/TraceBox.git](https://github.com/TU_USUARIO/TraceBox.git)
   cd TraceBox
# SkillSpector ↔ Odysseus integration

[SkillSpector](https://github.com/NVIDIA/SkillSpector) (NVIDIA) is a security
scanner for AI agent skills. It is vendored here and wired into Odysseus so the
agent and the UI can vet a skill — or any path / git URL / zip — for
vulnerabilities and malicious patterns before it is trusted.

## How it runs (isolation)

SkillSpector pulls in a heavy dependency tree (LangGraph, LangChain,
yara-python, openai). To keep those **out** of the Odysseus environment, it runs
in its **own virtualenv** and Odysseus invokes its CLI as a subprocess, asking
for `--format json`.

```
integrations/skillspector/
  .venv/                      ← isolated env (created by the setup script)
  src/skillspector/           ← the scanner package (installed editable)
```

### One-time setup

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File scripts\setup_skillspector.ps1
```
```bash
# POSIX / Git-Bash
bash scripts/setup_skillspector.sh
```

The service auto-detects `.venv`. Until it exists, every scan returns a
structured *"unavailable"* result (nothing crashes).

## Wiring (what was added)

| Surface | Location |
|---|---|
| **Service wrapper** | `services/security/skillspector_service.py` — locates the venv, runs the CLI, normalizes the JSON report. Singleton via `get_skillspector_service()`. |
| **MCP server** | `mcp_servers/skillspector_server.py`, registered as built-in `skillspector` in `src/builtin_mcp.py`. Tool: `scan_skill_security`. |
| **Agent tool** | `src/agent_tools/security_tools.py` (`SkillScanTool`), registered in `TOOL_HANDLERS` / `TOOL_TAGS` as `scan_skill_security`. |
| **REST API** | `routes/security_routes.py`, mounted in `app.py`. |
| **Skills hook** | Opt-in auto-scan after import-from-URL in `routes/skills_routes.py`. |

## REST endpoints

| Method | Path | Notes |
|---|---|---|
| `GET`  | `/api/security/status` | Is the scanner installed? |
| `POST` | `/api/security/scan-skill/{name}?use_llm=false` | Scan a skill in the caller's library (owner-scoped). |
| `POST` | `/api/security/scan` | Scan an arbitrary path/URL/zip. **Admin only.** Body: `{ "target": "...", "use_llm": false }` |

## Result shape

```jsonc
{
  "available": true, "ok": true,
  "risk_score": 100, "risk_severity": "CRITICAL", "risk_recommendation": "DO_NOT_INSTALL",
  "suspicious": true, "finding_count": 6,
  "findings": [
    { "rule_id": "P5", "severity": "CRITICAL", "category": "...",
      "message": "...", "file": "SKILL.md", "line": 38, "remediation": "..." }
  ]
}
```

## Configuration (see `.env.example`)

| Env var | Default | Meaning |
|---|---|---|
| `ODYSSEUS_SKILLSPECTOR_USE_LLM` | `0` | Run the semantic (LLM) analyzers too. Needs a provider key for SkillSpector. |
| `ODYSSEUS_SKILLSPECTOR_AUTOSCAN` | `0` | Auto-scan a skill right after import-from-URL. |
| `ODYSSEUS_SKILLSPECTOR_TIMEOUT` | `180` | Per-scan timeout (seconds). |
| `ODYSSEUS_SKILLSPECTOR_PYTHON` | _(auto)_ | Override the scanner interpreter. |

Default mode is **static-only** — fast, fully offline, no API key. The LLM path
needs `SKILLSPECTOR_PROVIDER` + the matching key configured for the scanner
(see `integrations/skillspector/.env.example`).

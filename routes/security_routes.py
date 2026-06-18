# routes/security_routes.py
"""REST API for security scanning of skills (SkillSpector).

Lets the UI vet a skill from the library, or an arbitrary path / git URL / zip,
for vulnerabilities and malicious patterns before trusting it. The heavy scanner
runs in its own venv (see services/security); these endpoints are thin and
owner-scoped, mirroring the skills API.
"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from services.memory.skills import SkillsManager
from services.security import get_skillspector_service
from src.auth_helpers import get_current_user

logger = logging.getLogger(__name__)


class ScanTargetRequest(BaseModel):
    target: str = Field(..., min_length=1, max_length=2000)
    use_llm: bool = False


def setup_security_routes(skills_manager: SkillsManager) -> APIRouter:
    router = APIRouter(prefix="/api/security", tags=["security"])
    service = get_skillspector_service()

    def _owner(request: Request) -> Optional[str]:
        return get_current_user(request)

    @router.get("/status")
    async def scanner_status():
        """Whether the SkillSpector scanner is installed and how it's configured."""
        return service.status()

    @router.post("/scan-skill/{name}")
    async def scan_skill(name: str, request: Request, use_llm: bool = False):
        """Scan a named skill from the current user's library."""
        user = _owner(request)
        result = await service.scan_skill(skills_manager, name, owner=user, use_llm=use_llm)
        if result.get("error_kind") == "not_found":
            raise HTTPException(404, f"Skill {name!r} not found")
        if not result.get("available"):
            raise HTTPException(503, result.get("error") or "Scanner unavailable")
        return result

    @router.post("/scan")
    async def scan_target(request: Request, body: ScanTargetRequest):
        """Scan an arbitrary path, directory, git URL, or zip.

        Admin-only: scanning an arbitrary path/URL is a more privileged action
        than vetting one's own skill (it can clone remote repos and read paths
        outside the skills library).
        """
        from core.middleware import require_admin
        require_admin(request)
        result = await service.scan_path(body.target.strip(), use_llm=body.use_llm)
        if not result.get("available"):
            raise HTTPException(503, result.get("error") or "Scanner unavailable")
        return result

    return router

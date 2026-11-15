from typing import Any, Dict

from fastapi import APIRouter

from app.core.config import settings

from app.services.ai.factory import get_ai_provider

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get(
    "/ai",
    summary="Check AI provider configuration health",
    response_model=Dict[str, Any],
)
async def ai_health_check() -> Dict[str, Any]:
    """
    Returns AI engine readiness without making paid API calls or revealing secret keys.
    """
    try:
        provider = get_ai_provider(settings)
        return await provider.health_check()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "status": "unavailable",
            "provider": getattr(settings, "ai_provider", "unknown"),
            "model": getattr(settings, "groq_model", "unknown"),
            "error_code": type(e).__name__,
            "message": str(e)
        }

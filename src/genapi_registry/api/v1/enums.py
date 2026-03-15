"""Enums endpoint - returns all valid enum values for filtering."""

from fastapi import APIRouter

router = APIRouter(tags=["Enums"])

ENUMS = {
    "provider_categories": [
        "first_party",
        "aggregator",
        "marketplace",
        "infrastructure",
        "workflow",
        "proxy",
        "enterprise",
        "self_hosted",
    ],
    "provider_statuses": ["active", "beta", "deprecated", "unknown"],
    "model_statuses": ["active", "beta", "deprecated", "preview", "limited_access"],
    "model_types": [
        "text_to_image",
        "image_to_image",
        "text_to_video",
        "image_to_video",
        "inpainting",
        "outpainting",
        "upscaling",
        "background_removal",
        "style_transfer",
        "face_swap",
        "face_restore",
        "3d_generation",
        "video_editing",
        "image_enhancement",
        "colorization",
        "vectorization",
        "avatar_generation",
        "lip_sync",
        "multi_modal",
    ],
    "auth_methods": ["api_key", "oauth", "bearer", "credentials", "none"],
    "pricing_models": [
        "per_generation",
        "per_second",
        "subscription",
        "credits",
        "free",
        "custom",
        "marketplace",
    ],
    "pricing_units": ["image", "second", "minute", "request", "megapixel", "token", "credit", "step"],
    "output_formats": ["png", "jpg", "jpeg", "webp", "gif", "mp4", "webm", "svg", "b64_json", "url"],
}


@router.get("/enums")
async def get_enums():
    """Get all valid enum values for API filtering parameters."""
    return ENUMS

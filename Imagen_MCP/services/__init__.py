"""Core services for image generation."""

from Imagen_MCP.services.nexos_client import NexosClient
from Imagen_MCP.services.session_manager import SessionManager, get_session_manager
from Imagen_MCP.services.model_registry import ModelRegistry, get_model_registry
from Imagen_MCP.services.background_remover import (
    remove_background_from_bytes,
    remove_background_from_b64,
    remove_background_from_file,
    get_available_models as get_background_models,
    clear_session_cache as clear_background_cache,
)

__all__ = [
    "NexosClient",
    "SessionManager",
    "get_session_manager",
    "ModelRegistry",
    "get_model_registry",
    # Background removal
    "remove_background_from_bytes",
    "remove_background_from_b64",
    "remove_background_from_file",
    "get_background_models",
    "clear_background_cache",
]

"""Constants for Imagen MCP Server."""

from typing import Literal

# Default model for image generation
DEFAULT_MODEL = "imagen-4"

# Default image generation parameters
DEFAULT_SIZE = "1024x1024"
DEFAULT_QUALITY = "standard"
DEFAULT_STYLE = "vivid"

# Supported image sizes
SUPPORTED_SIZES = [
    "256x256",
    "512x512",
    "1024x1024",
    "1792x1024",
    "1024x1792",
]

# Type aliases for literal types
ImageSize = Literal["256x256", "512x512", "1024x1024", "1792x1024", "1024x1792"]
ImageQuality = Literal["standard", "hd"]
ImageStyle = Literal["vivid", "natural"]

# API configuration
DEFAULT_API_BASE_URL = "https://api.nexos.ai/v1"

# Session configuration
DEFAULT_SESSION_TTL = 3600  # seconds
DEFAULT_MAX_CONCURRENT_SESSIONS = 10

# Batch generation limits
MIN_BATCH_COUNT = 2
MAX_BATCH_COUNT = 10
DEFAULT_BATCH_COUNT = 4

# Timeout configuration
DEFAULT_GENERATION_TIMEOUT = 120.0  # seconds
MIN_TIMEOUT = 1.0
MAX_TIMEOUT = 300.0

# Background removal configuration
DEFAULT_BACKGROUND_MODEL = "u2net"  # Best quality for illustrations based on testing
SUPPORTED_BACKGROUND_MODELS = [
    "u2net",  # General purpose (176MB)
    "u2netp",  # Lightweight (4MB)
    "silueta",  # General, smaller (43MB)
    "isnet-general-use",  # General, newer (176MB)
    "isnet-anime",  # Anime/illustrations (176MB)
    "birefnet-general",  # Best quality (400MB)
    "birefnet-general-lite",  # Balanced (100MB)
    "sam",  # Segment Anything Model (400MB)
]

# Type alias for background model
BackgroundModel = Literal[
    "u2net",
    "u2netp",
    "silueta",
    "isnet-general-use",
    "isnet-anime",
    "birefnet-general",
    "birefnet-general-lite",
    "sam",
]

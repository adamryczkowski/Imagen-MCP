"""Simple image generation tool."""

import base64
import tempfile
import uuid
from pathlib import Path
from typing import cast

from pydantic import BaseModel, Field

from Imagen_MCP.services.nexos_client import NexosClient
from Imagen_MCP.services.model_registry import get_model_registry
from Imagen_MCP.models.generation import (
    GenerateImageRequest,
    ImageSize,
    ImageQuality,
    ImageStyle,
)
from Imagen_MCP.exceptions import InvalidRequestError


class GenerateImageInput(BaseModel):
    """Input schema for generate_image tool."""

    prompt: str = Field(description="Text description of the image to generate")
    output_path: str | None = Field(
        default=None,
        description="File path where the image will be saved. If not provided, a temporary file will be created.",
    )
    model: str = Field(
        default="imagen-4",
        description="Model to use for generation (imagen-4, imagen-4-fast, imagen-4-ultra, flux-1.1-pro, gpt-image-1)",
    )
    size: str = Field(
        default="1024x1024",
        description="Image size (256x256, 512x512, 1024x1024, 1792x1024, 1024x1792)",
    )
    quality: str = Field(
        default="standard",
        description="Image quality (standard, hd)",
    )
    style: str = Field(
        default="vivid",
        description="Image style (vivid, natural)",
    )


class GenerateImageOutput(BaseModel):
    """Output schema for generate_image tool."""

    success: bool = Field(description="Whether the generation was successful")
    file_path: str | None = Field(
        default=None, description="Path to the saved image file"
    )
    file_size_bytes: int | None = Field(
        default=None, description="Size of the saved image file in bytes"
    )
    model_used: str = Field(description="Model that was used for generation")
    revised_prompt: str | None = Field(
        default=None, description="Revised prompt if the model modified it"
    )
    error: str | None = Field(
        default=None, description="Error message if generation failed"
    )


def _generate_temp_path() -> str:
    """Generate a temporary file path for an image.

    Returns:
        Path to a temporary file with .png extension.
    """
    temp_dir = Path(tempfile.gettempdir()) / "imagen_mcp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    return str(temp_dir / f"image_{uuid.uuid4().hex[:8]}.png")


def _save_image_to_file(b64_data: str, output_path: str) -> tuple[str, int]:
    """Save base64-encoded image data to a file.

    Args:
        b64_data: Base64-encoded image data.
        output_path: Path where the image will be saved.

    Returns:
        Tuple of (absolute_path, file_size_bytes).
    """
    path = Path(output_path)
    # Create parent directories if they don't exist
    path.parent.mkdir(parents=True, exist_ok=True)

    # Decode and save
    image_bytes = base64.b64decode(b64_data)
    path.write_bytes(image_bytes)

    return str(path.absolute()), len(image_bytes)


async def generate_image(
    prompt: str,
    output_path: str | None = None,
    model: str = "imagen-4",
    size: str = "1024x1024",
    quality: str = "standard",
    style: str = "vivid",
    client: NexosClient | None = None,
) -> GenerateImageOutput:
    """Generate a single image from a text prompt.

    Args:
        prompt: Text description of the image to generate.
        output_path: File path where the image will be saved. If not provided,
            a temporary file will be created.
        model: Model to use for generation.
        size: Image size.
        quality: Image quality (standard or hd).
        style: Image style (vivid or natural).
        client: Optional NexosClient instance (for testing).

    Returns:
        GenerateImageOutput with the file path and metadata.
    """
    # Generate temp path if not provided
    if output_path is None:
        output_path = _generate_temp_path()

    # Validate model
    registry = get_model_registry()
    if not registry.is_valid_model(model):
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"Invalid model: {model}. Available models: {[m.id for m in registry.get_all_models()]}",
        )

    # Validate size for the model
    model_info = registry.get_model(model)
    if model_info and size not in model_info.capabilities.supported_sizes:
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"Size {size} not supported by {model}. Supported sizes: {model_info.capabilities.supported_sizes}",
        )

    # Validate quality for the model
    if (
        quality == "hd"
        and model_info
        and not model_info.capabilities.supports_hd_quality
    ):
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"HD quality not supported by {model}.",
        )

    # Create client if not provided
    if client is None:
        client = NexosClient.from_env()

    # Get the API model ID for the request
    api_model_id = registry.get_api_id(model)
    if not api_model_id:
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"Could not find API ID for model: {model}",
        )

    try:
        # Create request - cast strings to literal types
        # Use the API model ID for the actual API request
        request = GenerateImageRequest(
            prompt=prompt,
            model=api_model_id,
            n=1,
            size=cast(ImageSize, size),
            quality=cast(ImageQuality, quality),
            style=cast(ImageStyle, style),
        )

        # Generate image
        response = await client.generate_image(request)

        if response.images and len(response.images) > 0:
            image = response.images[0]

            # Save image to file
            if image.b64_json:
                try:
                    file_path, file_size = _save_image_to_file(
                        image.b64_json, output_path
                    )
                    return GenerateImageOutput(
                        success=True,
                        file_path=file_path,
                        file_size_bytes=file_size,
                        model_used=model,
                        revised_prompt=image.revised_prompt,
                    )
                except Exception as e:
                    return GenerateImageOutput(
                        success=False,
                        model_used=model,
                        error=f"Failed to save image to file: {e}",
                    )
            else:
                return GenerateImageOutput(
                    success=False,
                    model_used=model,
                    error="No image data returned from API (only URL-based responses not supported)",
                )
        else:
            return GenerateImageOutput(
                success=False,
                model_used=model,
                error="No images returned from API",
            )

    except InvalidRequestError as e:
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"Invalid request: {e}",
        )
    except Exception as e:
        return GenerateImageOutput(
            success=False,
            model_used=model,
            error=f"Generation failed: {e}",
        )

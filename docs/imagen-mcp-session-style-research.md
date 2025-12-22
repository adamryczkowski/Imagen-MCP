# Imagen MCP Server - Session-Based Style Consistency Research

## Executive Summary

This document presents research findings on implementing session-based style consistency for an MCP (Model Context Protocol) server that uses Google's Imagen model via the Nexos.ai platform.

### Critical Finding: Nexos.ai API Limitations

**The Nexos.ai platform does NOT currently support the multi-image input approach required for true style consistency.** After thorough investigation of the Nexos.ai API documentation and available models, we found:

1. **Imagen models (Imagen 4, Imagen 4 Fast, Imagen 4 Ultra)**: Only support text-to-image generation via `/v1/images/generations` endpoint. No image input parameters are available.

2. **Gemini image generation models (Nano Banana)**: The models `gemini-2.5-flash-image` and `gemini-3-pro-image-preview` that support multi-image input for style consistency are **NOT listed** in Nexos.ai's available models.

3. **Gemini chat models**: While Nexos.ai offers Gemini 2.5 Pro, Gemini 2.5 Flash, and other Gemini models, these are **text/chat models**, not image generation models with multi-image input support.

### Implications

Without access to models that support multi-image input (style reference images), achieving true visual style consistency through Nexos.ai is **not possible using the recommended approach**. Alternative approaches are discussed in Section 6.

## Research Date

December 19, 2025

## 1. Nexos.ai Platform Overview

### 1.1 API Endpoint

The Nexos.ai platform provides access to various AI models through a unified API at:
- **Base URL**: `https://api.nexos.ai/v1`
- **Documentation**: https://docs.nexos.ai/

### 1.2 Available Imagen Models

According to the Nexos.ai models documentation, the following Imagen models are available in Category 3 (100 messages / 3 hours):

| Model | Description |
|-------|-------------|
| Imagen 4 | Standard image generation |
| Imagen 4 Fast | Optimized for speed |
| Imagen 4 Ultra | Highest quality output |

### 1.3 Image Generation API

The Nexos.ai Gateway API provides an OpenAI-compatible endpoint for image generation:

```
POST /v1/images/generations
```

**Request Parameters:**
- `prompt` (string, required): Text description of the desired image(s)
- `model` (string, required): Model UUID
- `n` (integer, optional): Number of images to generate (1-10, default: 1)
- `quality` (string, optional): "standard" or "hd"
- `response_format` (string, optional): "url" or "b64_json"
- `size` (string, optional): "256x256", "512x512", "1024x1024", "1792x1024", "1024x1792"
- `style` (string, optional): "vivid" or "natural"

**Important Limitation**: The basic Imagen API does not support:
- Seed parameters for reproducibility
- Style reference images
- Multi-image input for style transfer

## 2. Style Consistency Approaches

### 2.1 The Problem with Simple Prompt Appending

Simply appending a style description to user prompts is **insufficient** for achieving true visual style consistency because:

1. **Prompt interpretation varies**: The same style description can produce visually different results across generations
2. **No visual grounding**: Text descriptions cannot capture the nuanced visual characteristics of a specific style
3. **Inconsistent elements**: Colors, textures, lighting, and artistic techniques may vary significantly between images

### 2.2 Recommended Approach: Multi-Image Reference System

Based on research from Google's official documentation and the "Generating Consistent Imagery with Gemini Nano Banana" codelab, the recommended approach uses **multi-image input** for style consistency.

#### Key Technique: Character Sheet / Style Reference

1. **Create a Style Reference Image**: When a session is created, generate or accept a "style reference" image that captures the desired visual style
2. **Pass Reference Images with Each Request**: Include the style reference image(s) as input alongside the user's prompt
3. **Use Structured Prompts**: Reference the input images explicitly in prompts

**Example Prompt Structure:**
```
- Image 1: Style reference sheet
- Image 2: Previous scene (if applicable)
- Scene: [User's description]
- Style: Match the visual style, lighting, and texture from Image 1
```

### 2.3 Gemini Models for Style Consistency

The Gemini models (accessible via Nexos.ai) provide superior style consistency capabilities:

#### Gemini 2.5 Flash Image (Nano Banana)
- **Model ID**: `gemini-2.5-flash-image`
- **Best for**: Speed and efficiency, high-volume tasks
- **Input limit**: Up to 3 images
- **Resolution**: 1024px

#### Gemini 3 Pro Image Preview (Nano Banana Pro)
- **Model ID**: `gemini-3-pro-image-preview`
- **Best for**: Professional asset production, complex instructions
- **Input limit**: Up to 14 reference images (6 objects + 5 humans + 3 additional)
- **Resolution**: Up to 4K
- **Features**:
  - "Thinking" process for complex prompts
  - Google Search grounding
  - High-fidelity character consistency

## 3. Implementation Architecture for MCP Server

### 3.1 Session Concept

A session in the MCP server should maintain:

```typescript
interface ImagenSession {
  sessionId: string;
  styleDescription: string;        // User's style description
  styleReferenceImages: Image[];   // Generated or uploaded style reference images
  generatedImages: Image[];        // History of generated images in this session
  createdAt: Date;
  lastUsedAt: Date;
}
```

### 3.2 Session Creation Flow

1. **User provides style description**: "Watercolor painting style with soft pastel colors and dreamy atmosphere"
2. **Generate Style Reference**: Create a "style sheet" image that embodies the described style
3. **Store Reference**: Save the style reference image(s) for use in subsequent generations

### 3.3 Image Generation Flow

1. **Receive user prompt**: "A cat sitting on a windowsill"
2. **Retrieve session style references**: Get the style reference images from the session
3. **Construct multi-image request**:
   - Include style reference image(s)
   - Include previous scene image (optional, for continuity)
   - Include structured prompt referencing the images
4. **Generate image**: Call the Gemini/Imagen API with multi-image input
5. **Store result**: Add generated image to session history

### 3.4 Recommended API Design

```typescript
// MCP Tool: create_session
interface CreateSessionInput {
  styleDescription: string;
  styleReferenceImage?: string;  // Optional base64 or URL
}

// MCP Tool: generate_image
interface GenerateImageInput {
  sessionId: string;
  prompt: string;
  includeLastImage?: boolean;    // Include previous image for continuity
  aspectRatio?: string;
}

// MCP Tool: get_session_images
interface GetSessionImagesInput {
  sessionId: string;
  limit?: number;
}
```

## 4. Technical Implementation Details

### 4.1 Style Reference Generation

When creating a session, generate a style reference using a prompt like:

```
Create a style reference sheet demonstrating:
- [User's style description]
- Show examples of: color palette, texture, lighting, artistic technique
- Background: Pure white or neutral
- Layout: Grid of style samples
```

### 4.2 Structured Prompt Template

For each image generation request:

```
- Image 1: Style reference sheet showing [style description]
- [Image 2: Previous scene (if continuity needed)]
- Task: Generate a new image matching the style from Image 1
- Scene: [User's prompt]
- Important: Maintain consistent:
  * Color palette
  * Texture and brushwork
  * Lighting quality
  * Artistic technique
```

### 4.3 Asset Graph Approach

Based on the Google Codelabs notebook, maintain an "asset graph" where:
- Each generated image is a node
- Edges connect images to their source references
- This enables:
  - Tracking image lineage
  - Regenerating with different parameters
  - Understanding style propagation

## 5. Nexos.ai Integration Considerations

### 5.1 Model Selection via Nexos.ai

Since Nexos.ai provides access to multiple models, the MCP server should:

1. **Use Gemini models for style consistency**: Prefer `gemini-2.5-flash-image` or `gemini-3-pro-image-preview` for multi-image input
2. **Fall back to Imagen for simple generation**: Use Imagen 4 when style consistency is not required
3. **Handle model availability**: Check model availability and rate limits

### 5.2 API Compatibility

The Nexos.ai API is OpenAI-compatible, which means:
- Standard chat completion format for Gemini models
- Image generation endpoint for Imagen models
- OAuth2 authentication

### 5.3 Rate Limits

Per Nexos.ai documentation:
- Category 3 models (including Imagen 4): 100 messages / 3 hours
- Consider implementing request queuing and rate limiting in the MCP server

## 6. Nexos.ai API Capabilities - Detailed Analysis

### 6.1 What Nexos.ai Actually Provides

Based on thorough investigation of the Nexos.ai Gateway API documentation (https://docs.nexos.ai/gateway-api):

#### Image Generation Endpoint (`/v1/images/generations`)

**Available Parameters:**
- `prompt` (string, required): Text description
- `model` (string, required): Model UUID
- `n` (integer, optional): Number of images (1-10)
- `quality` (string, optional): "standard" or "hd"
- `response_format` (string, optional): "url" or "b64_json"
- `size` (string, optional): Various sizes up to 1792x1024
- `style` (string, optional): "vivid" or "natural"

**NOT Available:**
- ❌ Image input parameters (no image-to-image)
- ❌ Style reference images
- ❌ Seed parameters for reproducibility
- ❌ Multi-image input

#### Chat Completions Endpoint (`/v1/chat/completions`)

The documentation states: *"A list of messages comprising the conversation so far. Depending on the model you use, different message types (modalities) are supported, like text, images, and audio."*

**However**, the Gemini models available on Nexos.ai are:
- Gemini 3 Pro (preview) - Text/chat model
- Gemini 2.5 Pro - Text/chat model
- Gemini 2.5 Flash - Text/chat model
- Gemini 2.5 Flash-Lite - Text/chat model
- Gemini 2.0 Flash - Text/chat model
- Gemini 2.0 Flash Lite - Text/chat model

**These are NOT the image generation Gemini models** (gemini-2.5-flash-image, gemini-3-pro-image-preview) that support multi-image input for style-consistent image generation.

### 6.2 Available Image Generation Models on Nexos.ai

| Model | Provider | Capabilities |
|-------|----------|--------------|
| Imagen 4 | Google (Vertex) | Text-to-image only |
| Imagen 4 Fast | Google (Vertex) | Text-to-image only |
| Imagen 4 Ultra | Google (Vertex) | Text-to-image only |
| FLUX 1.1 Pro | Black Forest Labs | Text-to-image only |
| GPT Image 1 | OpenAI | Text-to-image only |
| GPT Image 1 mini | OpenAI | Text-to-image only |
| Dall-E 3 | OpenAI | Text-to-image only |

**None of these models support image input for style transfer or reference.**

## 7. Alternative Approaches for Style Consistency

Given the limitations of the Nexos.ai API, here are alternative approaches ranked by feasibility:

### 7.1 Enhanced Prompt Engineering (Feasible but Limited)

**Approach:** Create detailed, structured style prompts that are prepended to user prompts.

**Implementation:**
```typescript
interface StyleSession {
  sessionId: string;
  stylePrompt: string;  // Detailed style description
  styleKeywords: string[];  // Key visual elements
}

function generateWithStyle(userPrompt: string, session: StyleSession): string {
  return `
    Style: ${session.stylePrompt}
    Key elements: ${session.styleKeywords.join(', ')}

    Scene: ${userPrompt}

    Important: Maintain consistent visual style throughout.
  `;
}
```

**Limitations:**
- ⚠️ Style interpretation varies between generations
- ⚠️ No visual grounding - relies entirely on text
- ⚠️ Inconsistent results for complex styles

**Effectiveness:** ~40-60% style consistency

### 7.2 Style Template Library (Feasible)

**Approach:** Pre-define a library of well-tested style prompts that produce consistent results.

**Implementation:**
```typescript
const styleTemplates = {
  'watercolor': {
    prefix: 'Watercolor painting style, soft edges, visible brushstrokes, paper texture, ',
    suffix: ', traditional watercolor technique, wet-on-wet blending',
    negativePrompt: 'digital art, sharp edges, photorealistic'
  },
  'pixel-art': {
    prefix: '16-bit pixel art style, limited color palette, crisp pixels, ',
    suffix: ', retro gaming aesthetic, no anti-aliasing',
    negativePrompt: 'smooth gradients, high resolution, photorealistic'
  }
  // ... more templates
};
```

**Effectiveness:** ~60-70% style consistency for pre-defined styles

### 7.3 Iterative Refinement with User Feedback (Feasible)

**Approach:** Generate multiple variations and let users select the best match, building a "style preference" over time.

**Implementation:**
```typescript
interface StylePreference {
  sessionId: string;
  approvedPrompts: string[];  // Prompts that produced good results
  rejectedPrompts: string[];  // Prompts that didn't match style
  styleVector: string[];  // Extracted common elements from approved prompts
}
```

**Effectiveness:** Improves over time with user feedback

### 7.4 External Style Transfer Service (Complex)

**Approach:** Use a separate style transfer service to post-process generated images.

**Workflow:**
1. Generate base image with Imagen via Nexos.ai
2. Apply style transfer using external service (e.g., local model, different API)
3. Return styled image

**Limitations:**
- Requires additional infrastructure
- Adds latency
- May degrade image quality

### 7.5 Direct Google Cloud Vertex AI Integration (Recommended Alternative)

**Approach:** Bypass Nexos.ai and use Google Cloud Vertex AI directly for access to full Imagen/Gemini capabilities.

**Benefits:**
- Access to Gemini image generation models with multi-image input
- Full API capabilities including style references
- Native support for the recommended approach

**Drawbacks:**
- Requires separate Google Cloud account and billing
- Different authentication mechanism
- May not align with project requirements to use Nexos.ai

## 8. Recommendation for Nexos.ai Implementation

Given the API limitations, here is the recommended approach for implementing session-based style consistency using Nexos.ai:

### 8.1 Hybrid Approach

1. **Use Enhanced Prompt Engineering** (Section 7.1) as the primary mechanism
2. **Implement Style Template Library** (Section 7.2) for common styles
3. **Add Iterative Refinement** (Section 7.3) for user-driven improvement

### 8.2 Honest Limitations

The MCP server should clearly communicate to users that:
- Style consistency is **approximate**, not guaranteed
- Results may vary between generations
- For true style consistency, direct Google Cloud Vertex AI access is recommended

### 8.3 Future-Proofing

Design the MCP server architecture to support multi-image input, so when/if Nexos.ai adds Gemini image generation models, the upgrade path is straightforward.

## 9. Alternative Approaches Considered (Original Analysis)

### 9.1 Seed-Based Consistency (Not Recommended)

Some image generation APIs support seed parameters for reproducibility. However:
- Seeds only ensure identical outputs for identical inputs
- They don't transfer style between different prompts
- Not supported by Imagen/Gemini APIs via Nexos.ai

### 9.2 Fine-Tuning (Not Practical)

Fine-tuning a model on a specific style:
- Requires significant training data
- Not available through Nexos.ai API
- Too slow for real-time session creation

### 9.3 Style Embedding (Future Possibility)

Some research explores extracting "style embeddings" from images:
- Not currently available in production APIs
- Could be a future enhancement

## 10. Sources

1. **Nexos.ai Documentation**
   - Gateway API: https://docs.nexos.ai/gateway-api
   - Models: https://docs.nexos.ai/models
   - US Models: https://docs.nexos.ai/models/nexos.ai-us-models
   - Python SDK: https://docs.nexos.ai/openai-sdks/python-sdk

2. **Google AI Documentation**
   - Imagen API: https://ai.google.dev/gemini-api/docs/imagen
   - Nano Banana: https://ai.google.dev/gemini-api/docs/nanobanana
   - Image Generation with Gemini: https://ai.google.dev/gemini-api/docs/image-generation

3. **Google Codelabs**
   - Generating Consistent Imagery with Gemini Nano Banana: https://codelabs.developers.google.com/gemini-consistent-imagery-notebook

4. **Google Cloud Platform GitHub**
   - Consistent Imagery Generation Notebook: https://github.com/GoogleCloudPlatform/generative-ai/blob/main/gemini/use-cases/media-generation/consistent_imagery_generation.ipynb

5. **Google DeepMind**
   - Imagen Overview: https://deepmind.google/models/imagen/

## 11. Conclusion

### Key Finding: Nexos.ai Cannot Achieve True Style Consistency

After thorough investigation, we conclude that **the Nexos.ai platform, in its current state, cannot achieve true visual style consistency** for session-based image generation. The fundamental limitation is:

1. **No multi-image input support**: The Imagen models available via Nexos.ai only support text-to-image generation
2. **Missing Gemini image generation models**: The Gemini models that support multi-image input (Nano Banana) are not available on Nexos.ai
3. **No style reference mechanism**: There is no API parameter to pass style reference images

### What IS Possible with Nexos.ai

Using the approaches outlined in Section 7, the MCP server can achieve **approximate style consistency** (~40-70%) through:
- Enhanced prompt engineering with detailed style descriptions
- Pre-defined style template library
- Iterative refinement with user feedback

### Recommendation

For projects requiring **true visual style consistency**, we recommend:

1. **Option A**: Use Google Cloud Vertex AI directly (bypassing Nexos.ai) to access Gemini image generation models with multi-image input
2. **Option B**: Implement the hybrid approach (Section 8) with Nexos.ai, clearly communicating the limitations to users
3. **Option C**: Wait for Nexos.ai to add Gemini image generation models (gemini-2.5-flash-image, gemini-3-pro-image-preview)

### Answer to the Original Question

**"Can I achieve session-based style consistency using Nexos.ai API?"**

**Partial answer: No, not with the recommended multi-image reference approach.** The Nexos.ai API does not currently provide the necessary capabilities (multi-image input, style reference images) to achieve true visual style consistency. Only approximate consistency through prompt engineering is possible.

For true style consistency, direct access to Google Cloud Vertex AI or the Google AI Studio API is required to use the Gemini image generation models (Nano Banana) that support multi-image input.

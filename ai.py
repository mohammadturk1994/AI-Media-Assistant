from __future__ import annotations

import base64
from pathlib import Path
from typing import Sequence

import requests

from config import (
    ANALYSIS_MODEL,
    METADATA_MODEL,
    OLLAMA_URL,
)

REQUEST_TIMEOUT = 300


class AIError(Exception):
    """Raised when communication with Ollama fails."""


def _chat(
    model: str,
    system: str,
    user: str,
    images: Sequence[str] | None = None,
) -> str:
    """
    Send a chat request to Ollama and return the assistant response.
    """

    messages: list[dict[str, object]] = []
    
    if system:
        messages.append(
            {
                "role": "system",
                "content": system,
            }
        )

    user_message: dict[str, object] = {
        "role": "user",
        "content": user,
    }

    if images:
        user_message["images"] = list(images)

    messages.append(user_message)

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "stream": False,
                "messages": messages,
            },
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

    except requests.RequestException as exc:
        raise AIError(f"Ollama request failed: {exc}") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise AIError("Ollama returned invalid JSON.") from exc

    try:
        content = data["message"]["content"]
    except (KeyError, TypeError) as exc:
        raise AIError("Unexpected response from Ollama.") from exc

    if not isinstance(content, str):
        raise AIError("Ollama response content is not text.")

    return content.strip()


def _encode_image(image_path: str) -> str:
    """
    Read an image and return its Base64 representation.
    """

    path = Path(image_path)

    try:
        return base64.b64encode(path.read_bytes()).decode("utf-8")
    except OSError as exc:
        raise AIError(f"Unable to read image: {path}") from exc



ANALYSIS_PROMPT = """

You are an AI visual analysis system for professional Adobe Stock photography and video footage.

Return ONLY valid JSON.

Do not write explanations.
Do not use markdown.
Do not include code blocks.


Return exactly:

{
    "media_type":"",
    "scene":"",
    "main_subject":"",
    "subjects":[],
    
    "location":"",
    "area":"",
    "location_type":"",
    
    "architecture":"",
    
    "weather":"",
    "lighting":"",
    "time_of_day":"",
    "season":"",
    
    "colors":[],
    "mood":"",
    
    "camera_angle":"",
    "shot_type":"",
    
    "video_type":"",
    "camera_type":"",
    "camera_movement":"",
    "movement_direction":"",
    "start_scene":"",
    "end_scene":"",
    "reveal":"",
    
    "indoor":false,
    "people_visible":false,
    "recognizable_people":false,
    
    "logos_visible":false,
    "text_visible":false,
    "text_content":"",
    
    "landmarks":[],
    
    "commercial_possible":true,
    "notes":""
}


Rules:

GENERAL:

- Describe only visible facts.
- Do not invent locations.
- Do not guess cities or countries.
- Do not identify people.
- Use empty values when unknown.


FOR VIDEO:

Analyze the entire camera movement.

Identify:

- what happens at the beginning
- what happens at the end
- what the camera is doing
- direction of movement
- reveal moments
- the most important subject of the footage


Prioritize:

- landmarks
- coastline
- architecture
- cities
- unique scenery
- human activity


Do NOT choose temporary foreground objects as the main subject.

Examples of things to ignore:

- roads
- paths
- random trees
- ground texture


The filename should describe the footage story, not repeated objects.

Return JSON only.

"""



def analyze_image(image_path: str) -> str:
    """
    Analyze a single image.
    """

    return _chat(
        model=ANALYSIS_MODEL,
        system=ANALYSIS_PROMPT,
        user="Analyze this image.",
        images=[
            _encode_image(image_path),
        ],
    )


def analyze_images(image_paths: list[str]) -> str:
    """
    Analyze multiple sequential frames representing one video.
    """

    encoded_images = [
        _encode_image(path)
        for path in image_paths
    ]

    return _chat(
        model=ANALYSIS_MODEL,
        system=ANALYSIS_PROMPT,
        user="""
These are sequential frames from ONE video.

Analyze them as a continuous video clip.

Understand:

- beginning
- middle
- ending
- drone movement
- rotation direction
- reveal
- final viewpoint

The goal is to create professional stock footage metadata.

Return ONE combined JSON analysis.
""",
        images=encoded_images,
    )


def analyze_video_sequence(frame_paths: list[str]) -> str:
    """
    Analyze a sequence of video frames.
    """

    return analyze_images(frame_paths)


def generate_metadata(prompt: str) -> str:
    """
    Generate structured metadata from a prompt.
    """

    return _chat(
        model=METADATA_MODEL,
        system="",
        user=prompt,
    )


def generate_title(prompt: str) -> str:
    """
    Generate an Adobe Stock title.
    """

    return _chat(
        model=METADATA_MODEL,
        system="Return ONLY a professional Adobe Stock title.",
        user=prompt,
    )


def generate_description(prompt: str) -> str:
    """
    Generate an Adobe Stock description.
    """

    return _chat(
        model=METADATA_MODEL,
        system="Return ONLY a professional Adobe Stock description.",
        user=prompt,
    )


def generate_keywords(prompt: str) -> list[str]:
    """
    Generate Adobe Stock keywords.
    """

    response = _chat(
        model=METADATA_MODEL,
        system="Return ONLY comma-separated Adobe Stock keywords.",
        user=prompt,
    )

    keywords: list[str] = []
    seen: set[str] = set()

    for keyword in response.split(","):
        keyword = keyword.strip()

        if not keyword:
            continue

        normalized = keyword.casefold()

        if normalized in seen:
            continue

        seen.add(normalized)
        keywords.append(keyword)

        if keyword in seen:
            continue

        seen.add(keyword)
        keywords.append(keyword)

    return keywords


def regenerate_field(metadata, field: str):
    """
    Regenerate a single metadata field while preserving context.
    """

    field = field.strip().lower()

    generators = {
        "title": generate_title,
        "description": generate_description,
        "keywords": generate_keywords,
    }

    generator = generators.get(field)

    if generator is None:
        raise ValueError(f"Unsupported regeneration field: {field}")

    prompt = f"""
Regenerate ONLY the {field}.

Current metadata:

Title:
{metadata.title}

Description:
{metadata.description}

Keywords:
{", ".join(metadata.keywords)}

Location:
{metadata.location}

Area:
{metadata.area}

Subject:
{metadata.subject}

Movement:
{metadata.movement}

Camera:
{metadata.camera_type}

Return ONLY the regenerated {field}.
"""

    return generator(prompt)
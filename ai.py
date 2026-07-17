import base64
from pathlib import Path

import requests

from config import (
    ANALYSIS_MODEL,
    METADATA_MODEL,
    OLLAMA_URL,
)


REQUEST_TIMEOUT = 300



class AIError(Exception):
    pass



def _chat(
    model: str,
    system: str,
    user: str,
    images=None,
) -> str:


    messages = []


    if system:

        messages.append(
            {
                "role": "system",
                "content": system,
            }
        )


    message = {
        "role": "user",
        "content": user,
    }


    if images:

        message["images"] = images


    messages.append(
        message
    )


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


        return (
            response.json()
            ["message"]
            ["content"]
            .strip()
        )


    except Exception as exc:

        raise AIError(
            str(exc)
        ) from exc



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



def _encode_image(
    image_path: str,
) -> str:


    image = Path(
        image_path
    ).read_bytes()


    return base64.b64encode(
        image
    ).decode()



def analyze_image(
    image_path: str,
) -> str:


    return _chat(
        ANALYSIS_MODEL,
        ANALYSIS_PROMPT,
        "Analyze this image.",
        [
            _encode_image(
                image_path
            )
        ],
    )



def analyze_images(
    image_paths: list[str],
) -> str:


    images = []


    for image_path in image_paths:

        images.append(
            _encode_image(
                image_path
            )
        )


    return _chat(
        ANALYSIS_MODEL,
        ANALYSIS_PROMPT,
        """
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
        images,
    )



def analyze_video_sequence(
    frame_paths: list[str],
) -> str:


    return analyze_images(
        frame_paths
    )



def generate_metadata(
    prompt: str,
) -> str:


    return _chat(
        METADATA_MODEL,
        "",
        prompt,
    )

def optimize_metadata(
    metadata,
) -> str:

    prompt = f"""
You are an Adobe Stock metadata expert.

Your job is NOT to rewrite everything.

Improve the metadata only if necessary.

Rules:

- Keep the title factual.
- Keep the description natural.
- Keep between 45 and 49 keywords.
- Remove duplicate keywords.
- Remove weak words like:
  beautiful
  amazing
  nice
  stunning
  gorgeous
- Remove repeated concepts.
- Keep the most important keywords first.
- Do not invent anything not visible.
- Preserve commercial/editorial suitability.

Return ONLY valid JSON.

{{
    "title":"",
    "description":"",
    "keywords":[]
}}

Current metadata

Title:
{metadata.title}

Description:
{metadata.description}

Keywords:
{", ".join(metadata.keywords)}
"""

    return _chat(
        METADATA_MODEL,
        "",
        prompt,
    )

def generate_title(
    prompt: str,
) -> str:


    return _chat(
        METADATA_MODEL,
        "Return ONLY a professional Adobe Stock title.",
        prompt,
    )



def generate_description(
    prompt: str,
) -> str:


    return _chat(
        METADATA_MODEL,
        "Return ONLY a professional Adobe Stock description.",
        prompt,
    )



def generate_keywords(
        prompt: str,
) -> list[str]:


    response = _chat(
        METADATA_MODEL,
        "Return ONLY comma-separated Adobe Stock keywords.",
        prompt,
    )


    return [
        keyword.strip()
        for keyword in response.split(",")
        if keyword.strip()
    ]



def regenerate_field(
    metadata,
    field: str,
):

    field = field.lower()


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


    generators = {

        "title": generate_title,

        "description": generate_description,

        "keywords": generate_keywords,

    }


    try:

        return generators[field](
            prompt
        )


    except KeyError:

        raise ValueError(
            f"Unsupported regeneration field: {field}"
        )
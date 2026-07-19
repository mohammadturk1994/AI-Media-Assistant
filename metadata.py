import json
import re

from ai import generate_metadata as ai_generate_metadata
from config import MAX_KEYWORDS

from knowledge import knowledge

from models import (
    MediaAnalysis,
    Metadata,
)

from normalization import (
    normalize_location,
    normalize_season,
    normalize_subject,
    normalize_time,
    normalize_view,
)

from keyword_optimizer import (
    optimize_keywords,
)



def _build_location_context(
    analysis: MediaAnalysis,
) -> str:

    info = None


    if analysis.landmarks:

        info = knowledge.location(
            " ".join(
                analysis.landmarks
            )
        )


    if not info and analysis.area:

        info = knowledge.location(
            analysis.area
        )


    if not info and analysis.main_subject:

        info = knowledge.location(
            analysis.main_subject
        )


    if not info:

        return ""


    return f"""
City:
{info.get("city", "")}

Province:
{info.get("province", "")}

Country:
{info.get("country", "")}

Region:
{info.get("region", "")}

Suggested keywords:
{", ".join(info.get("keywords", []))}
"""



def _build_prompt(
    analysis: MediaAnalysis,
    location_context: str,
) -> str:


    return f"""

You are an Adobe Stock photo and video metadata expert.

Return ONLY valid JSON.

Do NOT generate a filename.

Return exactly:

{{
    "location":"",
    "area":"",
    "subject":"",
    "view":"",
    "time":"",
    "season":"",
    "movement":"",
    "camera_type":"",
    "title":"",
    "description":"",
    "keywords":[],
    "editorial":false,
    "editorial_reason":""
}}


Rules:


LOCATION:

- Use a location only when clearly known.
- Never invent locations.
- Area can be a neighborhood/district if known.


VIDEO:

For video footage prioritize:

- camera movement
- direction
- drone movement
- reveal moments
- final view


Examples:

Good:
"Drone rotating left to right revealing coastline"

Bad:
"Road through mountains"


TITLE:

Create a professional Adobe Stock title.

PHOTO TITLE FORMAT:

Main subject + key characteristic + location

Examples:

- Modern apartment living room with sea view in Alanya, Turkey
- Sandy beach with turquoise water in Antalya, Turkey
- Luxury residential building exterior at sunset
- Traditional fishing boats in a quiet Mediterranean harbor

VIDEO TITLE FORMAT:

Camera movement + main subject + location

Examples:

- Drone orbit around Alanya Castle overlooking the Mediterranean Sea
- Forward aerial flight above Mahmutlar coastline in Turkey
- Slow gimbal walk through a modern apartment living room
- Ascending drone reveal of a coastal city skyline

Rules:

- Natural English only.
- 6–15 words.
- No marketing language.
- No keyword stuffing.
- Do not repeat words.
- Do not use ALL CAPS.
- Be specific and factually accurate.
- Include the location only when it is known with confidence.
- For videos, describe the camera movement when it is visible.

DESCRIPTION:

Write a professional Adobe Stock description.

Rules:

- 1–2 sentences.
- Describe what is actually visible.
- Mention the main subject first.
- Mention the location only if known.
- For videos, include the camera movement naturally.
- Do not invent facts.
- Do not use promotional language.
- Write in clear, natural English.

Return exactly {MAX_KEYWORDS} unique keywords.

Order the keywords by Adobe Stock importance.

Priority:

1. Main subject
2. Primary concepts
3. Location
4. Environment
5. Camera angle, view and movement
6. Supporting descriptive keywords

The first keywords must be the strongest and most searchable.

Rules:

- Do not exceed {MAX_KEYWORDS} keywords.
- Do not use duplicate keywords.
- Do not repeat the same concept using singular/plural forms.
- Do not include irrelevant or weak filler keywords.
- Prefer highly searchable Adobe Stock keywords.


Location knowledge:

{location_context}



Analysis:

Scene:
{analysis.scene}

Main subject:
{analysis.main_subject}

Subjects:
{analysis.subjects}

Area:
{analysis.area}

Location:
{analysis.location}

Location type:
{analysis.location_type}

Architecture:
{analysis.architecture}

Landmarks:
{analysis.landmarks}


Camera:

Camera type:
{analysis.camera_type}

Camera movement:
{analysis.camera_movement}

Movement direction:
{analysis.movement_direction}

Start scene:
{analysis.start_scene}

End scene:
{analysis.end_scene}

Reveal:
{analysis.reveal}


Environment:

Weather:
{analysis.weather}

Lighting:
{analysis.lighting}

Time:
{analysis.time_of_day}

Season:
{analysis.season}

Mood:
{analysis.mood}

Notes:
{analysis.notes}

"""



def _parse_response(response: str) -> dict:
    """
    Parse the JSON returned by the AI.
    """

    response = response.strip()

    match = re.search(
        r"```(?:json)?\s*(.*?)\s*```",
        response,
        re.DOTALL,
    )

    if match:
        response = match.group(1)

    decoder = json.JSONDecoder()

    start = response.find("{")

    while start != -1:
        try:
            data, _ = decoder.raw_decode(response[start:])
            return data
        except json.JSONDecodeError:
            start = response.find("{", start + 1)

    raise ValueError("AI did not return valid JSON.")



def generate_metadata(
    analysis: MediaAnalysis,
) -> Metadata:


    location_context = _build_location_context(
        analysis
    )


    prompt = _build_prompt(
        analysis,
        location_context,
    )


    response = ai_generate_metadata(
        prompt
    )


    data = _parse_response(
        response
    )


    return Metadata(

        location=normalize_location(
            data.get(
                "location",
                "",
            )
        ),


        area=data.get(
            "area",
            "",
        ).strip(),


        subject=normalize_subject(
            data.get(
                "subject",
                "",
            )
        ),


        view=normalize_view(
            data.get(
                "view",
                "",
            )
        ),


        time=normalize_time(
            data.get(
                "time",
                "",
            )
        ),


        season=normalize_season(
            data.get(
                "season",
                "",
            )
        ),


        movement=data.get(
            "movement",
            "",
        ).strip(),


        camera_type=data.get(
            "camera_type",
            "",
        ).strip(),


        title=data.get(
            "title",
            "",
        ).strip(),


        description=data.get(
            "description",
            "",
        ).strip(),


        keywords=optimize_keywords(
            data.get(
                "keywords",
                [],
            ),
            analysis,
        )[:MAX_KEYWORDS],

        editorial=bool(
            data.get(
                "editorial",
                False,
            )
        ),


        editorial_reason=data.get(
            "editorial_reason",
            "",
        ).strip(),
    )
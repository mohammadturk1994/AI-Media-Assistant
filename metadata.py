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
    normalize_keywords,
    normalize_location,
    normalize_season,
    normalize_subject,
    normalize_time,
    normalize_view,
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
{info['city']}

Province:
{info['province']}

Country:
{info['country']}

Region:
{info['region']}

Suggested keywords:
{", ".join(info["keywords"])}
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

Create a professional stock title.

DESCRIPTION:

Describe the footage story, not only objects.


Generate approximately {MAX_KEYWORDS} keywords.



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



def _parse_response(
    response: str,
) -> dict:


    response = response.strip()


    if response.startswith("```"):

        response = re.sub(
            r"^```(?:json)?",
            "",
            response,
        )

        response = re.sub(
            r"```$",
            "",
            response,
        ).strip()


    start = response.find("{")

    end = response.rfind("}")


    if start == -1 or end == -1:

        raise ValueError(
            "AI did not return valid JSON."
        )


    return json.loads(
        response[start:end + 1]
    )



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


    print(
        "\n========== RAW AI RESPONSE =========="
    )

    print(response)

    print(
        "=====================================\n"
    )


    data = _parse_response(
        response
    )

    print(
    "PARSED KEYWORDS:",
    data.get("keywords")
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


        keywords=normalize_keywords(
            data.get(
                "keywords",
                [],
            )
        ),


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
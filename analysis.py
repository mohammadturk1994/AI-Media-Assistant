import json
import re

from ai import (
    analyze_image,
    analyze_images,
)

from models import MediaAnalysis



def _extract_json(
    text: str,
) -> dict:

    text = text.strip()


    match = re.search(
        r"```(?:json)?\s*(.*?)\s*```",
        text,
        re.DOTALL,
    )


    if match:

        text = match.group(1)


    start = text.find("{")

    end = text.rfind("}")


    if start == -1 or end == -1:

        raise ValueError(
            "AI did not return valid JSON."
        )


    return json.loads(
        text[start:end + 1]
    )



def _to_string(
    value,
) -> str:

    if value is None:

        return ""


    if isinstance(value, list):

        return ", ".join(
            str(v).strip()
            for v in value
            if str(v).strip()
        )


    return str(value).strip()



def _to_list(
    value,
) -> list[str]:

    if value is None:

        return []


    if isinstance(value, list):

        return [
            str(v).strip()
            for v in value
            if str(v).strip()
        ]


    if isinstance(value, str):

        value = value.strip()

        if not value:

            return []


        return [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]


    return [
        str(value).strip()
    ]



def _to_bool(
    value,
) -> bool:

    if isinstance(value, bool):

        return value


    if isinstance(value, str):

        return value.lower().strip() in (
            "true",
            "yes",
            "1",
        )


    return bool(value)



def _build_analysis(
    data: dict,
) -> MediaAnalysis:


    return MediaAnalysis(

        media_type=data.get(
            "media_type",
            "image",
        ),


        scene=_to_string(
            data.get("scene")
        ),


        main_subject=_to_string(
            data.get("main_subject")
        ),


        subjects=_to_list(
            data.get("subjects")
        ),



        # --------------------------
        # Location
        # --------------------------

        location=_to_string(
            data.get("location")
        ),


        area=_to_string(
            data.get("area")
        ),


        location_type=_to_string(
            data.get("location_type")
        ),



        # --------------------------
        # Environment
        # --------------------------

        architecture=_to_string(
            data.get("architecture")
        ),


        weather=_to_string(
            data.get("weather")
        ),


        lighting=_to_string(
            data.get("lighting")
        ),


        time_of_day=_to_string(
            data.get("time_of_day")
        ),


        season=_to_string(
            data.get("season")
        ),


        colors=_to_list(
            data.get("colors")
        ),


        mood=_to_string(
            data.get("mood")
        ),



        # --------------------------
        # Camera
        # --------------------------

        camera_angle=_to_string(
            data.get("camera_angle")
        ),


        shot_type=_to_string(
            data.get("shot_type")
        ),



        # --------------------------
        # Video
        # --------------------------

        video_type=_to_string(
            data.get("video_type")
        ),


        camera_type=_to_string(
            data.get("camera_type")
        ),


        camera_movement=_to_string(
            data.get("camera_movement")
        ),


        movement_direction=_to_string(
            data.get("movement_direction")
        ),


        start_scene=_to_string(
            data.get("start_scene")
        ),


        end_scene=_to_string(
            data.get("end_scene")
        ),


        reveal=_to_string(
            data.get("reveal")
        ),



        # --------------------------
        # Detection
        # --------------------------

        indoor=_to_bool(
            data.get("indoor")
        ),


        people_visible=_to_bool(
            data.get("people_visible")
        ),


        recognizable_people=_to_bool(
            data.get("recognizable_people")
        ),


        logos_visible=_to_bool(
            data.get("logos_visible")
        ),


        text_visible=_to_bool(
            data.get("text_visible")
        ),


        text_content=_to_string(
            data.get("text_content")
        ),


        landmarks=_to_list(
            data.get("landmarks")
        ),


        commercial_possible=_to_bool(
            data.get(
                "commercial_possible",
                True,
            )
        ),


        notes=_to_string(
            data.get("notes")
        ),
    )



def analyze_media(
    image_path: str,
) -> MediaAnalysis:


    response = analyze_image(
        image_path
    )


    data = _extract_json(
        response
    )


    return _build_analysis(
        data
    )



def analyze_video_media(
    frame_paths: list[str],
) -> MediaAnalysis:


    response = analyze_images(
        frame_paths
    )


    data = _extract_json(
        response
    )


    data["media_type"] = "video"


    return _build_analysis(
        data
    )
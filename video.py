from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont


class VideoError(Exception):
    pass



def extract_keyframes(
    video_path: Path,
    output_dir: Path,
    count: int = 8,
) -> list[Path]:

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    cap = cv2.VideoCapture(
        str(video_path)
    )

    if not cap.isOpened():

        raise VideoError(
            f"Cannot open video: {video_path}"
        )


    total_frames = int(
        cap.get(
            cv2.CAP_PROP_FRAME_COUNT
        )
    )


    if total_frames <= 0:

        raise VideoError(
            "Video contains no frames."
        )


    positions = [
        int(total_frames * ratio)
        for ratio in (
             0.05,
             0.18,
             0.31,
             0.44,
             0.57,
             0.70,
             0.83,
             0.95,
        )
    ]


    frames = []


    for index, position in enumerate(
        positions[:count]
    ):

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            position,
        )

        success, frame = cap.read()


        if not success:
            continue


        output = (
            output_dir
            / f"frame_{index + 1}.jpg"
        )


        cv2.imwrite(
            str(output),
            frame,
        )


        frames.append(output)


    cap.release()


    return frames




def create_contact_sheet(
    frames: list[Path],
    output_path: Path,
) -> Path:


    images = [
        Image.open(frame).convert("RGB")
        for frame in frames
    ]


    width = 1400


    resized = []


    for image in images:

        ratio = width / image.width

        resized.append(
            image.resize(
                (
                    width,
                    int(
                        image.height * ratio
                    ),
                )
            )
        )


    label_height = 80


    total_height = sum(
        image.height + label_height
        for image in resized
    )


    sheet = Image.new(
        "RGB",
        (
            width,
            total_height,
        ),
        "white",
    )


    draw = ImageDraw.Draw(
        sheet
    )


    try:

        font = ImageFont.truetype(
            "arial.ttf",
            50,
        )

    except Exception:

        font = None



    y = 0


    for index, image in enumerate(resized):


        draw.text(
            (
                30,
                y + 15,
            ),
            f"Video Frame {index + 1} / {len(resized)}",
            fill="black",
            font=font,
        )


        y += label_height


        sheet.paste(
            image,
            (
                0,
                y,
            ),
        )


        y += image.height



    sheet.save(
        output_path,
        quality=95,
    )


    return output_path
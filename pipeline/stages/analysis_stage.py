from pathlib import Path
import shutil

from analysis import (
    analyze_media,
    analyze_video_media,
)

from video import (
    extract_keyframes,
)

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


VIDEO_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".m4v",
    ".avi",
    ".mkv",
}



class AnalysisStage(PipelineStage):

    name = "Analysis"


    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:


        temp_dir = None


        try:

            suffix = (
                context.current_path
                .suffix
                .lower()
            )


            if suffix in VIDEO_EXTENSIONS:


                temp_dir = (
                    context.current_path
                    .parent
                    / ".video_frames"
                    / context.current_path.stem
                )


                frames = extract_keyframes(
                    context.current_path,
                    temp_dir,
                    count=8,
                )


                if not frames:

                    raise ValueError(
                        "No video frames extracted."
                    )


                context.analysis = (
                    analyze_video_media(
                        [
                            str(frame)
                            for frame in frames
                        ]
                    )
                )


            else:


                context.analysis = (
                    analyze_media(
                        str(
                            context.current_path
                        )
                    )
                )


        except Exception as exc:


            context.errors.append(
                str(exc)
            )


        finally:


            # Remove temporary video frames
            if temp_dir and temp_dir.exists():

                try:

                    shutil.rmtree(
                        temp_dir
                    )

                except Exception:

                    pass


            # Remove empty parent folder
            parent = (
                context.current_path
                .parent
                / ".video_frames"
            )


            if parent.exists():

                try:

                    if not any(
                        parent.iterdir()
                    ):

                        parent.rmdir()

                except Exception:

                    pass


        return context
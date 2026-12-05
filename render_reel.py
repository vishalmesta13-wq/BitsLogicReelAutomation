"""Create a vertical 1080x1920 reel from background media and an audio track."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def _subtitle_filter_path(path: Path) -> str:
    """Escape a filename for FFmpeg's subtitles filter argument."""
    value = str(path.resolve()).replace("\\", "/")
    value = value.replace(":", r"\:").replace("'", r"\'")
    return value


def render_reel_ffmpeg(
    background_media: str,
    audio_path: str,
    output_mp4: str,
    srt_path: str | None = None,
) -> str:
    background = Path(background_media)
    audio = Path(audio_path)
    output = Path(output_mp4)
    resolution = "1080:1920"
    is_image = background.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    input_args = (
        ["-loop", "1", "-i", str(background)]
        if is_image
        else ["-stream_loop", "-1", "-i", str(background)]
    )

    vf_filters = [
        f"scale={resolution}:force_original_aspect_ratio=increase",
        f"crop={resolution}",
        "format=yuv420p",
    ]
    if srt_path:
        subtitles = Path(srt_path)
        if not subtitles.is_file():
            raise FileNotFoundError(f"Subtitle file not found: {subtitles}")
        escaped_srt = _subtitle_filter_path(subtitles)
        style = (
            "FontName=Noto Sans Devanagari,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
            "BorderStyle=3,Alignment=2,MarginV=120"
        ).replace(",", r"\,")
        vf_filters.append(f"subtitles='{escaped_srt}':force_style='{style}'")

    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        *input_args,
        "-i",
        str(audio),
        "-vf",
        ",".join(vf_filters),
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(output),
    ]
    subprocess.run(cmd, check=True)
    return str(output)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render a vertical reel from an image or video, audio, and optional SRT subtitles."
    )
    parser.add_argument("--background", required=True, help="Background image or video file")
    parser.add_argument("--audio", required=True, help="Audio track file")
    parser.add_argument("--output", required=True, help="Output MP4 path")
    parser.add_argument("--subtitles", help="Optional .srt subtitle file")
    args = parser.parse_args()

    for label, filename in (("Background", args.background), ("Audio", args.audio)):
        if not Path(filename).is_file():
            parser.error(f"{label} file not found: {filename}")
    if not shutil.which("ffmpeg"):
        parser.error("FFmpeg was not found. Install FFmpeg and make sure it is on PATH.")

    try:
        result = render_reel_ffmpeg(
            args.background,
            args.audio,
            args.output,
            args.subtitles,
        )
    except subprocess.CalledProcessError as exc:
        print(f"FFmpeg failed with exit code {exc.returncode}.", file=sys.stderr)
        return exc.returncode or 1
    except OSError as exc:
        print(f"Could not render reel: {exc}", file=sys.stderr)
        return 1

    print(f"Reel saved to: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Select owned or explicitly licensed gameplay clips and licensed supporting images."""
import json
import subprocess
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
CATEGORY_DIRS = {
    "India gaming and technology trends": ["tech", "gta6", "gta5", "bgmi", "freefire"],
    "GTA 6 and GTA 5": ["gta6", "gta5"],
    "BGMI, Free Fire and mobile gaming": ["bgmi", "freefire"],
}


def select_media_assets(category: str, root: Path) -> dict:
    folders = CATEGORY_DIRS.get(category, [])
    videos = []
    credits = []
    for folder in folders:
        directory = root / "media" / "gameplay" / folder
        if directory.exists():
            videos.extend(sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS))
    manifest_path = root / "media" / "licensed" / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("Licensed media manifest missing; refusing upload.")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise RuntimeError("Licensed media manifest is invalid; upload blocked.") from exc

    licensed_videos, images = [], []\n    credit_by_asset = {}
    for item in manifest.get("assets", []):
        if not isinstance(item, dict):
            continue
        if not item.get("commercial_use") or not item.get("license_url") or not item.get("attribution"):
            continue
        if not set(folders).intersection(item.get("games", [])):
            continue
        relative = Path(str(item.get("path", "")))
        asset = (root / relative).resolve()
        if root.resolve() not in asset.parents or not asset.is_file():
            continue
        suffix = asset.suffix.lower()
        credit = str(item["attribution"]).strip() + " — " + str(item["license_url"]).strip()
        if suffix in VIDEO_EXTS and item.get("media_type") == "video":
            licensed_videos.append(asset)
            credits.append("Licensed gameplay: " + credit)
        elif suffix in IMAGE_EXTS and item.get("media_type", "image") == "image":
            images.append(asset)
            credits.append("Licensed image: " + credit)

    videos.extend(licensed_videos)
    if not videos:
        raise RuntimeError("No usable gameplay clip found. Add your own recording or a commercially licensed creator clip to media/licensed/ and list it in manifest.json; upload safely skipped.")
    if not images:
        raise RuntimeError("No commercially licensed supporting image with attribution found; upload safely skipped.")
    if any(video in licensed_videos for video in videos[:2]) is False and not any(video in licensed_videos for video in videos[:2]):
        pass
    return {"videos": videos[:2], "images": images[:2], "credits": credits[:4]}


def build_visual_track(selection: dict, output: Path, workdir: Path) -> Path:
    """Create a real gameplay-and-image sequence; never fall back to a text card."""
    segments = []
    sources = list(selection["videos"][:2]) + list(selection["images"][:2])
    for index, source in enumerate(sources):
        segment = workdir / ("visual-%02d.mp4" % index)
        if source.suffix.lower() in VIDEO_EXTS:
            args = ["ffmpeg", "-y", "-i", str(source), "-t", "6", "-vf",
                    "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(segment)]
        else:
            args = ["ffmpeg", "-y", "-loop", "1", "-i", str(source), "-t", "3", "-vf",
                    "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(segment)]
        subprocess.run(args, check=True)
        segments.append(segment)
    concat = workdir / "visual-concat.txt"
    concat.write_text("".join("file '" + p.as_posix() + "'\\n" for p in segments), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-c", "copy", "-movflags", "+faststart", str(output)], check=True)
    return output

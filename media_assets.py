"""Select owned gameplay recordings and licensed supporting images."""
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
    for folder in folders:
        directory = root / "media" / "gameplay" / folder
        if directory.exists():
            videos.extend(sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS))
    manifest_path = root / "media" / "licensed" / "manifest.json"
    if not manifest_path.is_file():
        raise RuntimeError("Licensed media manifest missing; refusing text-only upload.")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        raise RuntimeError("Licensed media manifest is invalid; upload blocked.") from exc
    images, credits = [], []
    for item in manifest.get("assets", []):
        if not item.get("commercial_use") or not item.get("license_url") or not item.get("attribution"):
            continue
        if not set(folders).intersection(item.get("games", [])):
            continue
        asset = (root / item.get("path", "")).resolve()
        if root.resolve() not in asset.parents or not asset.is_file() or asset.suffix.lower() not in IMAGE_EXTS:
            continue
        images.append(asset)
        credits.append(str(item["attribution"]) + " — " + str(item["license_url"]))
    if not videos:
        raise RuntimeError("No own gameplay recording found for this category. Add a recording under media/gameplay/<game>/; upload safely skipped.")
    if not images:
        raise RuntimeError("No commercially licensed supporting image with attribution found; upload safely skipped.")
    return {"videos": videos[:2], "images": images[:2], "credits": credits[:2]}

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
    concat.write_text("".join("file '" + p.as_posix() + "'\n" for p in segments), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-c", "copy", "-movflags", "+faststart", str(output)], check=True)
    return output

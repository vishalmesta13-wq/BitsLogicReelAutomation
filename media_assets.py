"""Select owned/licensed gameplay and generate original visuals when footage is absent."""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
CATEGORY_DIRS = {
    "India gaming and technology trends": ["tech", "gta6", "gta5", "bgmi", "freefire"],
    "GTA 6 and GTA 5": ["gta6", "gta5"],
    "BGMI, Free Fire and mobile gaming": ["bgmi", "freefire"],
}


def select_media_assets(category: str, root: Path) -> dict:
    """Prefer owned/licensed footage; mark an original visual fallback if assets are absent."""
    folders = CATEGORY_DIRS.get(category, [])
    root = root.resolve()
    videos = []
    for folder in folders:
        directory = root / "media" / "gameplay" / folder
        if directory.is_dir():
            videos.extend(sorted(
                p for p in directory.iterdir()
                if p.is_file() and p.suffix.lower() in VIDEO_EXTS
            ))

    manifest_path = root / "media" / "licensed" / "manifest.json"
    manifest = {"assets": []}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            raise RuntimeError("Licensed media manifest is invalid; upload blocked.") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("assets", []), list):
        raise RuntimeError("Licensed media manifest must contain an assets array; upload blocked.")

    licensed_videos, images = [], []
    credit_by_path = {}
    for item in manifest.get("assets", []):
        if not isinstance(item, dict) or item.get("commercial_use") is not True:
            continue
        license_url = str(item.get("license_url", "")).strip()
        attribution = str(item.get("attribution", "")).strip()
        if not license_url or not attribution:
            continue
        if not set(folders).intersection(item.get("games", [])):
            continue
        relative = Path(str(item.get("path", "")))
        if relative.is_absolute():
            continue
        asset = (root / relative).resolve()
        if root not in asset.parents or not asset.is_file():
            continue
        suffix = asset.suffix.lower()
        credit = attribution + " — " + license_url
        if suffix in VIDEO_EXTS and item.get("media_type") == "video":
            licensed_videos.append(asset)
            credit_by_path[asset] = "Licensed gameplay: " + credit
        elif suffix in IMAGE_EXTS and item.get("media_type", "image") == "image":
            images.append(asset)
            credit_by_path[asset] = "Licensed image: " + credit

    videos.extend(p for p in licensed_videos if p not in videos)
    selected_videos = videos[:2]
    selected_images = images[:2]
    credits = [
        credit_by_path[p]
        for p in selected_videos + selected_images
        if p in credit_by_path
    ]
    return {
        "videos": selected_videos,
        "images": selected_images,
        "credits": credits,
        "use_original_visuals": not selected_videos and not selected_images,
    }


def _font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _create_original_visual(path: Path, index: int) -> Path:
    """Draw a generic, original gaming-tech illustration; no game logos or copied footage."""
    width, height = 1080, 1920
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    palettes = [
        ((8, 15, 42), (24, 8, 58), (0, 220, 255)),
        ((5, 26, 38), (15, 13, 58), (0, 255, 174)),
        ((28, 8, 42), (7, 16, 48), (255, 90, 190)),
    ]
    top, bottom, accent = palettes[index % len(palettes)]
    for y in range(height):
        t = y / max(1, height - 1)
        row = tuple(int(top[c] * (1 - t) + bottom[c] * t) for c in range(3))
        for x in range(width):
            glow = max(0.0, 1.0 - (((x - width * 0.78) / width) ** 2 + ((y - height * 0.28) / height) ** 2) ** 0.5)
            pixels[x, y] = tuple(min(255, int(row[c] + accent[c] * glow * 0.18)) for c in range(3))

    draw = ImageDraw.Draw(image, "RGBA")
    for radius in range(150, 650, 90):
        draw.ellipse((width - radius, 240 - radius, width + radius, 240 + radius),
                     outline=(*accent, 75), width=3)
    for x in range(70, width, 90):
        draw.line((x, 0, x, height), fill=(120, 170, 255, 16), width=1)
    for y in range(80, height, 90):
        draw.line((0, y, width, y), fill=(120, 170, 255, 16), width=1)

    # Original controller-inspired geometric silhouette.
    draw.rounded_rectangle((210, 650, 870, 1050), radius=150,
                           fill=(10, 18, 38, 230), outline=(*accent, 235), width=10)
    draw.rounded_rectangle((315, 755, 485, 795), radius=12, fill=(225, 245, 255, 245))
    draw.rounded_rectangle((378, 690, 420, 860), radius=12, fill=(225, 245, 255, 245))
    for cx, cy in [(690, 770), (770, 850), (770, 690), (850, 770)]:
        draw.ellipse((cx-20, cy-20, cx+20, cy+20), fill=(*accent, 245))

    title_font = _font(72)
    sub_font = _font(38)
    small_font = _font(28)
    draw.text((82, 150), "TECHBYTE DAILY", font=sub_font, fill=(235, 245, 255, 255))
    draw.rounded_rectangle((82, 300, 440, 310), radius=5, fill=(*accent, 255))
    draw.text((82, 1190), "GAMING", font=title_font, fill=(255, 255, 255, 255))
    draw.text((82, 1280), "UPDATE", font=title_font, fill=(*accent, 255))
    draw.text((86, 1430), "ORIGINAL VISUAL • HINDI COMMENTARY", font=small_font,
              fill=(215, 225, 245, 255))
    draw.text((86, 1780), "Illustrative graphics — not gameplay footage", font=small_font,
              fill=(185, 195, 220, 255))
    image.save(path, quality=92)
    return path


def build_visual_track(selection: dict, output: Path, workdir: Path) -> Path:
    """Create a vertical visual sequence from selected media or original generated graphics."""
    segments = []
    sources = list(selection.get("videos", [])[:2]) + list(selection.get("images", [])[:2])
    if not sources:
        sources = [
            _create_original_visual(workdir / f"original-visual-{index}.jpg", index)
            for index in range(3)
        ]

    for index, source in enumerate(sources):
        segment = workdir / ("visual-%02d.mp4" % index)
        if source.suffix.lower() in VIDEO_EXTS:
            args = [
                "ffmpeg", "-y", "-i", str(source), "-t", "6", "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(segment)
            ]
        else:
            args = [
                "ffmpeg", "-y", "-loop", "1", "-i", str(source), "-t", "3", "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(segment)
            ]
        subprocess.run(args, check=True)
        segments.append(segment)

    concat = workdir / "visual-concat.txt"
    concat.write_text("".join("file '" + p.as_posix() + "'\\n" for p in segments),
                      encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(output)
    ], check=True)
    return output

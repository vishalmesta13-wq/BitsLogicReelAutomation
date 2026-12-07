# TechByte Daily media assets

The workflow uses real gameplay footage plus licensed supporting images. It skips a slot rather than publishing a text-only placeholder when required media is missing.

## Use your own gameplay

Copy your own MP4, MOV, M4V, WebM or MKV recordings into `media/gameplay/gta6/`, `gta5/`, `bgmi/`, `freefire/` or `tech/`.

## Use another creator's gameplay

You may add a creator's clip only when you have permission or a license that clearly allows commercial reuse on YouTube and editing/derivative works. A Creative Commons label is not automatically sufficient: check the exact license conditions. Do not rip videos from YouTube or use downloaded Shorts/trailers without permission.

Place the permitted clip in `media/licensed/` and add a manifest entry. Example:

```json
{
  "assets": [
    {
      "path": "media/licensed/creator-bgmi-clip.mp4",
      "media_type": "video",
      "games": ["bgmi"],
      "commercial_use": true,
      "license_url": "https://example.com/license-or-permission",
      "attribution": "Creator name — video title"
    },
    {
      "path": "media/licensed/bgmi-map-image.jpg",
      "media_type": "image",
      "games": ["bgmi"],
      "commercial_use": true,
      "license_url": "https://example.com/image-license",
      "attribution": "Image creator / source"
    }
  ]
}
```

For direct permission, use a link to the written permission record if available and keep the original message/email as proof. Only set `commercial_use` to true when the permission explicitly covers commercial YouTube use and editing.

## Supporting images

Place JPG/JPEG/PNG/WebP images in `media/licensed/` and list each one in `media/licensed/manifest.json` with `media_type: "image"`, the matching game key, commercial-use permission, license URL and attribution.

The workflow checks manifest fields and file existence; it cannot independently verify whether the license is genuine or broad enough. Credit does not replace permission. Do not add third-party music unless it is separately cleared.

Each Short combines up to two gameplay clips and two licensed images with Hindi narration and subtitles. If required media is missing, the upload is blocked.

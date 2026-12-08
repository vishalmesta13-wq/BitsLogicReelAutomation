# TechByte Daily media assets

The workflow prefers your own gameplay recordings and third-party clips with documented commercial-use permission. When no footage is available, it generates original gaming-tech illustration cards so the Hindi narration, subtitles and scheduled Short can still be rendered. These generated illustrations are not real gameplay and do not imitate a specific game.

## Add your own gameplay

Copy MP4, MOV, M4V, WebM or MKV recordings into `media/gameplay/gta6/`, `gta5/`, `bgmi/`, `freefire/` or `tech/`.

## Add another creator's gameplay

Only use a creator clip when you have written permission or a license that clearly permits commercial YouTube reuse, editing and derivative works. Do not rip YouTube videos, Shorts, Twitch streams or trailers without permission.

Place the permitted clip in `media/licensed/` and register it in `media/licensed/manifest.json` with its path, media type, matching game key, `commercial_use: true`, license/permission URL and attribution. Keep the original permission record. Credit does not replace permission.

## Supporting images

JPG/JPEG/PNG/WebP images with suitable commercial-use rights can be added to the manifest. When none are supplied, the workflow uses original generated graphics instead of blocking the scheduled video.

The workflow validates manifest fields and file existence; it cannot independently authenticate a license. Do not add third-party music unless separately cleared.

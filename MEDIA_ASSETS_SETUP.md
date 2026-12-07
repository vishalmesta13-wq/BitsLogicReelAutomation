# TechByte Daily media assets

The workflow now requires real gameplay footage plus licensed supporting images. It skips a slot rather than publishing a text-only placeholder when media is missing.

## Add your own gameplay recordings

Copy your own MP4, MOV, M4V, WebM or MKV recordings into `media/gameplay/gta6/`, `gta5/`, `bgmi/`, `freefire/` or `tech/`.

Recording gameplay yourself does not automatically grant commercial rights to the game's underlying content. Check the publisher's current video/commercial-use terms before monetizing.

## Add licensed images

Place JPG/JPEG/PNG/WebP images in `media/licensed/` and list them in `media/licensed/manifest.json` like this:

```json
{"assets":[{"path":"media/licensed/gta6-map.jpg","games":["gta6"],"commercial_use":true,"license_url":"https://example.com/license-terms","attribution":"Creator / source name"}]}
```

Only set `commercial_use` true if the actual license permits commercial YouTube use. Keep proof of permission. The workflow checks the manifest fields and file existence; it cannot independently verify legal terms.

Each Short combines up to two gameplay clips and two licensed images with Hindi narration and subtitles. If either required source type is missing, the upload is blocked instead of falling back to a text card. Do not add third-party creators' gameplay, downloaded trailers, leaked footage or unlicensed music.

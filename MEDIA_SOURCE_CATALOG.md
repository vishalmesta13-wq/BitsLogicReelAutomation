# TechByte Daily — Third-party media sources

This catalog lists source libraries that publish downloadable stock footage under licenses that can allow commercial video use. Review the license and the individual asset page before downloading each clip. The presence of a clip in a stock library does not grant rights to game characters, trademarks, music, or other third-party elements shown in it.

## Gaming footage discovery

- **Pixabay gaming videos:** https://pixabay.com/videos/search/gaming/
  - Pixabay states that its content can be used and modified for commercial purposes under the Pixabay Content License.
  - License summary: https://pixabay.com/service/license-summary/
  - Full terms: https://pixabay.com/service/terms/
  - Select a specific clip, inspect its page and download it manually. Avoid clips showing recognizable copyrighted game footage, logos, music, or other third-party IP unless separately cleared.

## General gaming / technology B-roll

- **Pexels gaming videos:** https://www.pexels.com/search/videos/gaming/
- **Pexels technology videos:** https://www.pexels.com/search/videos/technology/
  - Pexels states that its videos may be used for commercial projects under the Pexels License.
  - License: https://www.pexels.com/license/
  - Full terms: https://www.pexels.com/terms-of-service/
  - Do not imply endorsement by people or brands shown. The Pexels license covers the uploaded footage, not necessarily all trademarks, logos, music, or other third-party rights visible in it.

## Add an approved clip to the automation

1. Download a clip from its original asset page after checking its license and any visible third-party rights.
2. Put the file in `media/licensed/`.
3. Add a matching record to `media/licensed/manifest.json`, including:
   - `path`: repository-relative local file path
   - `media_type`: `video`
   - `games`: one or more of `gta6`, `gta5`, `bgmi`, `freefire`, `tech`
   - `commercial_use`: `true` only after confirming the license permits this use
   - `license_url`: exact license or asset page URL
   - `attribution`: creator and asset title (even when attribution is optional)
4. Keep a copy or screenshot of the asset page and license terms for your records.

Example manifest entry:

```json
{
  "path": "media/licensed/pixabay-gaming-clip.mp4",
  "media_type": "video",
  "games": ["tech"],
  "commercial_use": true,
  "license_url": "https://pixabay.com/service/license-summary/",
  "attribution": "Creator name — exact asset title (Pixabay)"
}
```

## Important limits

- This catalog does **not** grant permission to copy gameplay videos from YouTube, Twitch, Instagram, or another creator's channel.
- For a creator's own gameplay recording, obtain explicit written permission that covers commercial use, editing, and publication on YouTube; retain that permission.
- Stock-footage licenses do not automatically grant rights to game publisher IP appearing inside the footage. YouTube says monetized gameplay requires commercial-use rights from the game publisher: https://support.google.com/youtube/answer/2490020
- The automation checks local file presence and manifest metadata; it cannot authenticate a license or determine whether all depicted IP is cleared.

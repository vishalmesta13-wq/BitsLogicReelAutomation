# Daily YouTube Reel Setup

This workflow uses GitHub Actions to make one vertical Bitsnlogic Short, upload it to the configured YouTube channel, and schedule it using `publish.postTime` in `config.json`. It uses web research to write a 170–210 word narration, Edge TTS for voice and captions, the existing FFmpeg renderer, and a generated title background. The daily workflow runs at 3:30 PM India time and schedules publication for 6:00 PM India time. It honors `publish.notBefore`.

## Add the required GitHub secrets

In the repository, open **Settings → Secrets and variables → Actions → New repository secret**. Add:

- `ANTHROPIC_API_KEY`: an Anthropic API key. API usage may incur charges on your Anthropic account.
- `YOUTUBE_TOKEN_JSON`: the full OAuth token JSON for the YouTube channel that should receive the videos. Create/authorize this locally with the YouTube Data API OAuth flow. Never commit the token or paste it into chat.

The OAuth token must include a refresh token and YouTube upload permission. If Google revokes it, create a fresh token and replace the secret.

Optional repository variables under **Settings → Secrets and variables → Actions → Variables**:

- `ANTHROPIC_MODEL`: override the default model if needed.
- `EDGE_TTS_VOICE`: override the default voice `en-IN-PrabhatNeural`.

## Start a run

Open **Actions → Daily Bitsnlogic YouTube Short → Run workflow** for a manual run. After secrets are valid, the daily workflow runs at about 3:30 PM India time. The uploaded video is scheduled privately for 6:00 PM India time; YouTube makes it public at that time. The MP4 is available under the run's **Artifacts** for seven days.

Google may restrict uploads from an unverified API project to private videos. Confirm the channel and publishing status in YouTube Studio during the first run.

If a run fails, open it under **Actions** and inspect the failed step. Missing secrets, expired OAuth, generation/API errors, or FFmpeg failures stop the upload. The workflow only records a hook after YouTube confirms the upload.

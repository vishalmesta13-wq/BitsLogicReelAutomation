# Daily YouTube Reel Setup

This workflow uses GitHub Actions to make one vertical Bitsnlogic Short, upload it to the configured YouTube channel, and schedule it using `publish.postTime` in `config.json`. It uses web research to write a 170–210 word narration, Edge TTS for voice and captions, the existing FFmpeg renderer, and a generated title background. The daily workflow runs at 3:30 PM India time and schedules publication for 6:00 PM India time. It honors `publish.notBefore`.

## Add the required GitHub secrets

In the repository, open **Settings → Secrets and variables → Actions → New repository secret**. Add:

- `YOUTUBE_TOKEN_JSON`: the full OAuth token JSON for the YouTube channel that should receive the videos. Create/authorize this locally with the YouTube Data API OAuth flow. Never commit the token or paste it into chat.

Also add these two GitHub secrets from the same Google Cloud Desktop OAuth app:

- `YT_CLIENT_ID`: the OAuth client ID.
- `YT_CLIENT_SECRET`: the OAuth client secret.

To create the token, enable **YouTube Data API v3** in Google Cloud Console, configure the OAuth consent screen and add your Google account as a test user if required, then create **Credentials → OAuth client ID → Desktop app**. On your computer, put the client ID and secret in the repo's `.env` as `YT_CLIENT_ID` and `YT_CLIENT_SECRET`, run `npm install`, then run `node agent.mjs login` and sign in to the intended YouTube channel. Copy the entire `data/youtube-token.json` contents into the `YOUTUBE_TOKEN_JSON` GitHub secret.

Keep all these values private. Do not commit them or paste them into chat. If Google revokes the token, log in again and replace `YOUTUBE_TOKEN_JSON`.

## Script sources

An optional `ANTHROPIC_API_KEY` repository secret enables live research. If the key is absent or Anthropic reports insufficient credit, the workflow reads the next unused entry in [the free script queue](content/reel-scripts.json). Each entry contains original narration and links to its sources. Add more entries before the queue runs out. The same word limits and source checks apply to both paths. The hook is reserved after YouTube accepts the upload. A later run skips a publication slot already recorded in the hook bank.

Optional repository variables under **Settings → Secrets and variables → Actions → Variables**:

- `ANTHROPIC_MODEL`: override the default model if needed.
- `EDGE_TTS_VOICE`: override the default voice `en-IN-PrabhatNeural`.

## Start a run

Open **Actions → Daily Bitsnlogic YouTube Short → Run workflow** for a manual run. After secrets are valid, the daily workflow runs at about 3:30 PM India time. The uploaded video is scheduled privately for 6:00 PM India time; YouTube makes it public at that time. The MP4 is available under the run's **Artifacts** for seven days.

Google may restrict uploads from an unverified API project to private videos. Confirm the channel and publishing status in YouTube Studio during the first run.

If a run fails, open it under **Actions** and inspect the failed step. Missing secrets, expired OAuth, generation/API errors, or FFmpeg failures stop the upload. The workflow only records a hook after YouTube confirms the upload.

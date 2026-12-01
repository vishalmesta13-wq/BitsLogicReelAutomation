# Render a reel with GitHub Actions

This workflow runs the repository's existing `render_reel.py` on GitHub-hosted Linux. It does not need Python dependencies or YouTube credentials.

## Prepare media

Commit a background image or video and an audio file to the repository. Example paths:

- `assets/background.jpg`
- `assets/audio.mp3`
- Optional: `assets/captions.srt`

Use **Actions → Render reel → Run workflow**. Enter the paths to your files, then start the run. When it finishes, open the run and download the `reel-<run id>` artifact. The artifact is available for seven days.

The workflow is manual because this repository does not currently contain a reel generator, daily media source, or `run_bitslogic_reel.py`. It only renders the media supplied to it. It does not publish to YouTube. Daily generation and automatic YouTube publishing need a content/audio generation step, an input schedule, and YouTube OAuth credentials configured as GitHub Actions secrets.

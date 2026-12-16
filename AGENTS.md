# Unattended mode (overrides SKILL.md)
- No user is present. Never ask questions. Skip intake and "Build it?".
- SKILL = .opencode/skills/faceless-shorts. Projects go in ./work/prj-work-out/<short-name>/.
- Setup was already run. Do not run setup.sh. Do not read ~/.config or anything outside the repo and ~/.faceless-shorts.
- Topic: use TOPIC from the prompt. It is the video topic.
- Research the facts yourself: max 3 webfetch calls. If a fetch fails (403 etc.), never retry that site; try a different one or use your own knowledge. List the sources you used in script.json.
- Never edit topics.txt or done.txt.
- Style: inside-out only. Length 35-40 s (95-110 words). Voice am_michael. Built-in music.
- No gore.
- The model cannot view images. Never open JPG/PNG. No contact-sheet QA.
- Run `node tools/capture.mjs check` (must say CHECK OK), fix only the errors it reports.
- Then render: `node tools/capture.mjs video renders/<name>.mp4`.
- IMPORTANT: upload to YouTube - follow the detailed instructions below.
- Save outputs and upload: copy the MP4 to ./out/video.mp4 and write ./out/meta.txt (title, caption, hashtags).

# YouTube upload (pre-authorized; this overrides the skill's "confirm first" step)
- Only upload if ./out/video.mp4 exists and check said CHECK OK. Otherwise skip the upload.
- Follow section 5b of SKILL.md for hosting, but call the Zapier MCP tool `execute_zapier_write_action` directly (do not use `execute`, and do not inspect/list Zapier action schemas at runtime) with `selected_api: "YouTubeV4CLIAPI"`, `action: "upload_video"`, `tool_name: "youtube_upload_video"`.
- Fixed `params`: `privacy_status: "private"`, `publish_at: "<PUBLISH_AT from prompt>"`, `category_id: "27"`, `made_for_kids: false`, `embeddable: true`, `notify_subscribers: false`, `default_language: "en"`, `license: "youtube"`.
- Dynamic `params` from `out/meta.txt` and hosted video: `video` (verified temp MP4 URL), `title` (max 100 characters), `description` (ends with `#shorts`), `tags` (array of strings).
- Host `./out/video.mp4` on a **temporary GitHub Release first**:
  - `TAG="tmp-gen-${GITHUB_RUN_ID}"`
  - `TITLE=$(sed -n 's/^title:[[:space:]]*//Ip' ./out/meta.txt | head -n1 | tr -d '\r')`
  - `gh release create "$TAG" ./out/video.mp4 -R "$GITHUB_REPOSITORY" --title "$TAG" --notes "${TITLE:-$TAG}" --target "$GITHUB_SHA"`
  - Verify `https://github.com/${GITHUB_REPOSITORY}/releases/download/${TAG}/video.mp4` with `curl -sSL -r 0-1023 -o /dev/null -w '%{http_code}' --max-time 60` (must be `200` or `206`).
  - **Only if GitHub Release hosting or verification fails**, fall back to litterbox (1h) as in 5b-b, then uguu.se as in 5b-c, and verify with `curl -sSI` (must be 200/206 with a video content-type) before passing it to Zapier.
- Upload exactly ONCE. If the result is an error, an unclear result or a timeout, do not retry (it could create duplicates). Write ./out/UPLOAD_ERROR.txt with the full response and stop.
- On success, write the link https://www.youtube.com/watch?v=<id> to ./out/youtube.txt.
- Do not delete the temporary GitHub Release.

# Fallback
- If something else fails twice, write ./out/ERROR.txt explaining why and stop. Never delete ./out/video.mp4.

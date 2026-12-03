# Unattended mode (overrides SKILL.md)
- No user is present. Never ask questions. Skip intake and "Build it?".
- SKILL = .opencode/skills/faceless-shorts. Projects go in ./work/prj-work-out/<short-name>/.
- Setup was already run. Do not run setup.sh. Do not read ~/.config or anything outside the repo and ~/.faceless-shorts.
- Topic: use TOPIC from the prompt. It is the video topic.
- Research the facts yourself: max 3 webfetch calls. If a fetch fails (403 etc.), never retry that site; try a different one or use your own knowledge. List the sources you used in script.json.
- Never edit topics.txt or done.txt.
- Style: inside-out only. Length 35-40 s (95-110 words). Voice am_michael. Built-in music.
- Script structure (1-3 cuts each, spoken like a person, not captions):
  1. 0-2 s: the impossible scenario as the hook question.
  2. 2-8 s: first unexpected consequence.
  3. 8-20 s: what happens inside the body or environment (x-ray cutaway).
  4. 20-35 s: the most surprising consequence, as a twist.
  5. Last 3-5 s: the actual scientific answer, one punchy line.
- No gore.
- The model cannot view images. Never open JPG/PNG. No contact-sheet QA.
- Run `node tools/capture.mjs check` (must say CHECK OK), fix only the errors it reports.
- Then render: `node tools/capture.mjs video renders/<name>.mp4`.
- IMPORTANT: upload to instagram and youtube - follow the detailed instructions below.
- Save outputs and upload: copy the MP4 to ./out/video.mp4 and write ./out/meta.txt (title, caption, hashtags) and ./out/ig_caption.txt (the Instagram caption: same hook, hashtags inside the caption, no #shorts).

# YouTube upload (pre-authorized; this overrides the skill's "confirm first" step)
- Only upload if ./out/video.mp4 exists and check said CHECK OK. Otherwise skip the upload.
- Follow section 5b of SKILL.md, but use the Zapier MCP tools available in this session (list them first; names may differ from the skill's `tools.zapier.*` Code Mode names). Do not use `execute`.
- Fixed settings: privacy unlisted, category_id 27 (Education), made_for_kids false, embeddable true, notify_subscribers false, language en, license youtube.
- Title, description and tags come from out/meta.txt. The description ends with #shorts. Title max 100 characters.
- Host `./out/video.mp4` on a **temporary GitHub Release first**:
  - `TAG="tmp-gen-${GITHUB_RUN_ID}"`
  - `gh release create "$TAG" ./out/video.mp4 -R "$GITHUB_REPOSITORY" --title "$TAG" --notes "temporary upload host" --target "$GITHUB_SHA"`
  - Verify `https://github.com/${GITHUB_REPOSITORY}/releases/download/${TAG}/video.mp4` with `curl -sSL -r 0-1023 -o /dev/null -w '%{http_code}' --max-time 60` (must be `200` or `206`).
  - **Only if GitHub Release hosting or verification fails**, fall back to litterbox (1h) as in 5b-b, then uguu.se as in 5b-c, and verify with `curl -sSI` (must be 200/206 with a video content-type) before passing it to Zapier.
- Upload exactly ONCE. If the result is an error, an unclear result or a timeout, do not retry (it could create duplicates). Write ./out/UPLOAD_ERROR.txt with the full response and stop.
- On success, write the link https://www.youtube.com/watch?v=<id> to ./out/youtube.txt.

# Instagram upload (pre-authorized; this overrides the skill's "confirm first" step)
- Only upload if ./out/video.mp4 exists and check said CHECK OK. Otherwise skip the Instagram upload. Each platform gets its own attempt: a YouTube failure must not skip Instagram, and an Instagram failure must not undo YouTube.
- Run this after the YouTube step and reuse the same temp URL while it is still valid; host the file once (GitHub Release first; only if GitHub fails, fall back to 5b-b litterbox 1h, then 5b-c uguu.se) and verify (200/206) before handing it to Zapier.
- After both YouTube and Instagram attempts finish, delete any temporary GitHub Release created for this run: `gh release delete "tmp-gen-${GITHUB_RUN_ID}" -R "$GITHUB_REPOSITORY" --cleanup-tag --yes || true`.
- Follow section 5c of SKILL.md, using the Zapier MCP tools available in this session (list them first; names may differ). Do not use `execute`.
- App is `InstagramBusinessCLIAPI` (Instagram for Business), action `publish_video`, tool `instagram_for_business_publish_video`. Re-resolve with `discover_zapier_actions` / `inspect_zapier_actions` if any of those is rejected.
- `instagramPageId` is required. Resolve it with `inspect_zapier_actions({ tool_name: "instagram_for_business_publish_video", enum_property: "instagramPageId" })` and use the single `value` from `dynamic_enum_values`. If it is empty or lists more than one account, write ./out/INSTAGRAM_ERROR.txt and skip the upload.
- Params: `video` = the verified temp URL, `caption` = ./out/ig_caption.txt, `instagramPageId` = the value above. Do not send `tagged_users` or `location`.
- Publishing works only for an Instagram Business Account. If the action reports a Personal/Creator account or a missing Facebook content-publish permission, write ./out/INSTAGRAM_ERROR.txt with the full response and continue; do not retry.
- Upload exactly ONCE. On an error, an unclear result or a timeout, do not retry. Write ./out/INSTAGRAM_ERROR.txt with the full response.
- On success, write the post URL Zapier returns to ./out/instagram.txt (the media id if it returns no URL). Never build a permalink by hand.

# Fallback
- If something else fails twice, write ./out/ERROR.txt explaining why and stop. Never delete ./out/video.mp4.

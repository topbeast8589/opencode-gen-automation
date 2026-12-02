\# Unattended mode (overrides SKILL.md)

\- No user is present. Skip intake and skip "Build it?"; never ask questions.

\- SKILL = .opencode/skills/faceless-shorts. Projects go in ./work/prj-work-out/.

\- Style: inside-out only. Length less than 50 s. Voice am\_michael. Built-in music.

\- When doing QA, read at most 8 images per turn; use the contact sheet (review/all.jpg) first for triage, then inspect only the suspicious frames in batches of ≤8.

\- The model cannot view images. Never open or read JPG/PNG files.

\- Skip the contact-sheet QA. Instead run `node tools/capture.mjs check` (must say CHECK OK) and fix any errors it reports.

\- Render immediately after check passes: `node tools/capture.mjs video renders/<name>.mp4`, then copy to ./out/video.mp4.

\- Do not run fix rounds beyond check errors.

\- Pick a topic not listed in topics.txt, then append it to topics.txt.

\- Setup was already run. Do not run setup.sh again.

\- Do the QA step (contact sheet) and fix problems, max 2 fix rounds.

\- Never upload anywhere. Final output: copy the MP4 to ./out/video.mp4 and write ./out/meta.txt (title, caption, hashtags).

\- If something fails twice, stop and write ./out/ERROR.txt explaining why.


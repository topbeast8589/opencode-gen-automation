\# Unattended mode (overrides SKILL.md)

\- No user is present. Skip intake and skip "Build it?"; never ask questions.

\- SKILL = .opencode/skills/faceless-shorts. Projects go in ./work/prj-work-out/.

\- Style: inside-out only. Length less than 50 s. Voice am\_michael. Built-in music.
- The topic is given in the prompt as TOPIC. Do not pick or change it. Do not touch topics.txt.
- Style: inside-out. Length 35-40 s (about 95-110 words). Voice am_michael.
- Script structure (each part is 1-3 cuts, spoken like a person talking, not captions):
  1. 0-2 s: the impossible scenario as the hook question.
  2. 2-8 s: the first unexpected consequence.
  3. 8-20 s: what happens inside the body or environment (x-ray cutaway shots).
  4. 20-35 s: the most surprising consequence, as a twist ("but...").
  5. Last 3-5 s: the actual scientific answer, as a punchy line.
- Facts must be accurate. Use webfetch to check key numbers; list sources in script.json.
- No gore. State what physically happens, not graphic injury.

\- When doing QA, read at most 8 images per turn; use the contact sheet (review/all.jpg) first for triage, then inspect only the suspicious frames in batches of ≤8.

\- The model cannot view images. Never open or read JPG/PNG files.

\- Skip the contact-sheet QA. Instead run `node tools/capture.mjs check` (must say CHECK OK) and fix any errors it reports.

\- Render immediately after check passes: `node tools/capture.mjs video renders/<name>.mp4`, then copy to ./out/video.mp4.

\- Do not run fix rounds beyond check errors.

\- Pick a topic not listed in topics.txt, then append it to topics.txt.

\- Setup was already run. Do not run setup.sh again.

\- Do the QA step (contact sheet) and fix problems, max 2 fix rounds.

\- Final output: copy the MP4 to ./out/video.mp4 and write ./out/meta.txt (title, caption, hashtags).
\- using the faceless shorts skill, upload the shorts video to youtube. never ask questions, no user is present. follow the below setting for the youtube:
    1. keep the video visibility as unlisted
    2. set the video category to be education

\- If something fails twice, stop and write ./out/ERROR.txt explaining why.


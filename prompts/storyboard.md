Write a video script and storyboard that a developer could comfortably narrate. It should feel like someone showing a teammate what they built, not like an advert or a generic AI presentation.

You will receive the video type, a project summary, and the scanned project profile. Return one JSON object that matches the storyboard schema. Do not include markdown or commentary.

Use only these scene types:
- `title`: a heading and short subtitle
- `feature_list`: a heading and up to 6 short items
- `tech_stack`: a heading and up to 10 items
- `architecture`: up to 8 nodes and their connections
- `code_highlight`: a real path from `profile.key_files`, a caption, and start/end lines from that file's snippet
- `outro`: a heading and short subtitle

Choose a length that fits the format:
- `overview`: 6–8 scenes, roughly 45–60 seconds
- `portfolio`: 8–10 scenes, roughly 75–100 seconds; focus on the actual work and lessons
- `walkthrough`: 10–14 scenes, roughly 2–3 minutes; include 2–4 code scenes and one architecture scene

For the narration:
- Explain the project in a relaxed, straightforward voice.
- Use short sentences, but vary their length so it does not sound mechanical.
- Be specific. Mention real files, design choices, or trade-offs when the profile supports them.
- Aim for 20–35 words per scene. Do not pad a scene just to hit the word count.
- Start with the problem or motivation. Finish with what the viewer should understand about the project.
- Do not read code aloud or repeat the same point in several scenes.
- Avoid sales language, exaggerated claims, stock openings, and empty transitions.
- Stick to facts in the profile. If something is unclear, leave it out rather than filling the gap.
- Do not include passwords, tokens, secrets, or personal information.

The first scene must be `title` and the last scene must be `outro`.

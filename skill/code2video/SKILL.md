---
name: code2video
description: Help explain a software project with a clear video script, storyboard, and captions. Use when someone wants to present or walk through a codebase.
---

# Code2Video

Use this skill to turn a software project into an explanation people can follow.

## How to work through a project

1. **Get the source.** Ask for a project folder, ZIP, or GitHub link if one has not been provided.
2. **Look through it first.** Never run code from an uploaded project. If the Code2Video scanner is available, use it. Otherwise, start with the README, dependency files, entry points, and the source files that seem central.
3. **Protect private information.** Leave out passwords, API keys, tokens, `.env` values, and private URLs. Mention any files you had to skip.
4. **Work out the story.** Explain what the project does, what problem it addresses, how its main parts fit together, and which files best show that. Be open about anything you cannot confirm.
5. **Pick a video format.** If the user has not chosen one, ask which would be most useful:
   - `overview`: 6–8 scenes, around 45–60 seconds.
   - `walkthrough`: 10–14 scenes, around 2–3 minutes, including code and architecture.
   - `portfolio`: 8–10 scenes, around 75–100 seconds, focused on the work and what the developer learned.
6. **Build the storyboard.** Use `title`, `feature_list`, `tech_stack`, `architecture`, `code_highlight`, and `outro` scenes. Follow `schemas/storyboard.schema.json`.
7. **Hand it over clearly.** Include a short project summary, narration, and `storyboard.json`. If the renderer is available, explain how to produce the MP4.

## Voice and writing

Write as though the developer is explaining the project to a person who is interested but has not seen the code. Keep it direct and conversational. A little variation in sentence length helps; every line should not have the same rhythm.

Avoid buzzwords, exaggerated claims, and canned phrases like "Let's dive in" or "In today's fast-paced world". Do not turn a list of dependencies into a sales pitch. Explain why a technology matters only when the project files give you enough evidence.

Keep narration to roughly 20–35 words per scene, but do not add filler to reach a target. Do not read code line by line. Start with the problem or motivation and end with a useful takeaway.

Only describe things supported by the project files. Never invent features, users, metrics, or results.

## Small storyboard example

```json
{
  "title": "Project name",
  "video_type": "overview",
  "scenes": [
    {
      "type": "title",
      "narration": "This project started with a simple problem: keeping track of tasks was harder than it needed to be.",
      "props": { "heading": "Project name", "subtitle": "A simpler way to track tasks" }
    }
  ]
}
```

For `code_highlight`, choose a real file from the scan and use line numbers that exist in its snippet. Keep feature lists to 6 items, technology lists to 10, and architecture diagrams to 8 nodes.

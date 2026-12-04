# Code2Video

A small tool for turning a code project into a video that explains it.

Give it a project folder, a ZIP file, or a GitHub repository. It looks through the files, works out how the pieces fit together, and puts together a script and storyboard. Remotion is used to turn that plan into an MP4.

## What it does

- Scans the project without running its code.
- Picks out languages, frameworks, dependencies, and likely entry points.
- Skips common secret files and redacts values it recognises.
- Drafts a project summary and a scene-by-scene storyboard.
- Can add captions and generate voiceover when an API key is configured.
- Uses the Remotion templates in this repo to render the video.

The AI and video-rendering flow is still being tested. There is no web interface in this version.

## Set up

You’ll need Python and, if you want to render a video, Node.js and npm.

**Windows (PowerShell)**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Make a project plan

You can try the scanner and create a plan without an API key:

```bash
python -m code2video.cli plan ./my-project --offline
```

Files created by the command are saved in `out/`.

## Create a video

For the AI-assisted steps, install the optional dependency and set an OpenAI API key:

```bash
pip install -e ".[ai]"
```

In PowerShell:

```powershell
$env:OPENAI_API_KEY="your-api-key"
```

On macOS or Linux:

```bash
export OPENAI_API_KEY="your-api-key"
```

Install the Remotion packages, then run the project:

```bash
cd remotion
npm install
cd ..
python -m code2video.cli run ./my-project --type overview --tts
```

To preview the scenes while working on them, run `npm run studio` from `remotion/`.

## Video formats

- `overview` — a quick introduction to the project.
- `walkthrough` — a closer look at how the code is put together.
- `portfolio` — a presentation of the work, with room to talk about what you learned.

## Repository layout

```text
code2video/   Python package and command-line interface
prompts/      Instructions used to draft summaries and storyboards
schemas/      JSON formats for project profiles and storyboards
remotion/     Video scenes and templates
skill/        Claude skill instructions
tests/        Automated tests
examples/     Example storyboard
```

## Before sharing a video

Code2Video treats an uploaded project as files; it does not execute the project. Code shown in the video is taken from scanned files, not written from scratch by the AI. The scanner filters common secrets, but no automatic check catches everything, so review the script and video before sharing them.

This is an early version. Try it with a few different projects and check the results rather than assuming every project will produce a perfect video on the first run.

<div align="center">

# 🎬 prompt-to-cartoon (`cartoon-audio-short`)

**Turn a single prompt into a finished 1080×1920 30fps animated cartoon short — 2D bean-head characters inside an inked 3D Three.js world, synced to ElevenLabs voiceovers & procedural SFX.**

*No After Effects. No Blender. No Remotion. Just an AI coding agent + ElevenLabs + Playwright Chromium.*

[![Vertical 1080x1920](https://img.shields.io/badge/Output-1080×1920_30fps_MP4-ff4b4b?style=for-the-badge)](SKILL.md)
[![GPU Render](https://img.shields.io/badge/NVIDIA_GPU-0.08_s%2Fframe_(125×_Faster)-76b900?style=for-the-badge)](#-optional-125-faster-rendering-with-nvidia-gpu)
[![ElevenLabs](https://img.shields.io/badge/Voiceover-ElevenLabs_CLI_%2F_MCP-000000?style=for-the-badge)](#step-3-connect-elevenlabs-cli--mcp)
[![Agents](https://img.shields.io/badge/Works_With-Claude_Code_%7C_Antigravity_(AGY)_%7C_Cursor-5865F2?style=for-the-badge)](#step-1-pick-your-ai-coding-agent)

<br/>

<img src="examples/showcase-hero.jpg" alt="AI Cartoon Shorts Showcase Spread" width="100%" />

*Every frame above was generated 100% programmatically from code by an AI coding agent using this repo — built for YouTube Shorts channel **Pikiran Main (`@pikiranmain`)**.*

</div>

---

## ✨ What This Repo Does

Feed [`SKILL.md`](SKILL.md) and [`kit/`](kit/cartoon-short-kit) to your AI coding agent (**Claude Code**, **Google Antigravity / AGY**, **Cursor**, **Codex CLI**, etc.), and it autonomously runs the full animation pipeline:

```text
💡 Idea & Hook  ──▶  📝 Script  ──▶  🎙️ ElevenLabs Voiceover (+ exact word timestamps)
                                                  │
🎬 Final MP4 + QA ◀── 🔊 Procedural SFX & Mix ◀── 🎨 3D Inked World + 2D Cartoon Cast (Three.js + Playwright)
```

- **2D-in-3D Cartoon Look:** Flat canvas-drawn bean-head characters (thick plum outlines) inside a painted, black-ink-outlined 3D Three.js world with depth-of-field, dynamic lighting (`day` / `golden` / `night`), and gliding Catmull-Rom cameras.
- **Frame-Accurate Sync:** Uses ElevenLabs `convert_with_timestamps` (or `timing.py`) so every reaction, jump, explosion, and twist lands **0–3 frames before its spoken word**.
- **Works in 90+ Languages:** English, Indonesian, Spanish, Japanese, etc. via ElevenLabs Multilingual / v4 models.
- **Broadcast-Ready Audio & QA:** Gated-RMS audio lock (`mix.py`, optional no-music pure SFX mode), single linear loudness gain to **−14 LUFS** + peak limiter, plus automatic `freezedetect` & `blackdetect` QA (`finish.sh`).
- **Blazing Fast on GPU:** Renders 1080×1920 WebGL frames at **0.08–0.15 s/frame on an entry-level NVIDIA GPU** (~90 seconds for a full 34-second short!).

---

## 🚀 Quickstart Tutorial (From Zero to Finished MP4)

### Prerequisites
- **Node.js 22.6+** (required for built-in TypeScript stripping)
- **Python 3.10+**
- **FFmpeg** (`ffmpeg` & `ffprobe`)
- **An ElevenLabs account** (free tier works with pre-made voices!)
- **An AI Coding Agent** (see Step 1)

---

### Step 1: Pick Your AI Coding Agent

This workflow is powered by [`SKILL.md`](SKILL.md) — drop it into any modern agentic coding environment:

- **[Claude Code](https://docs.anthropic.com/en/docs/claude-code)** (`claude`)
- **[Google Antigravity (AGY)](https://antigravity.google/)** (`agy` / Antigravity IDE)
- **[Cursor](https://cursor.com/)**, **Windsurf**, or **OpenAI Codex CLI**

---

### Step 2: Clone & Install Dependencies

```bash
git clone https://github.com/Evosif/prompt-to-cartoon.git
cd prompt-to-cartoon

# 1. Create an isolated Python virtual environment (do NOT install pip globally)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Install Playwright & Chromium for headless WebGL frame rendering
npm install
npx playwright install chromium
```

> **Linux Tip:** If `python3 -m venv` complains about missing `ensurepip`, run:
> ```bash
> python3 -m venv --without-pip .venv
> curl -fsSL https://bootstrap.pypa.io/get-pip.py | .venv/bin/python
> .venv/bin/pip install -r requirements.txt
> ```

---

### Step 3: Connect ElevenLabs CLI / MCP

So your AI agent can generate voiceovers (and exact millisecond word timestamps!) directly from your terminal:

```bash
# 1. Install the ElevenLabs CLI
npm i -g @elevenlabs/cli

# 2. Sign in via browser OAuth
elevenlabs auth login

# 3. Install ElevenLabs companion agent skills
npx skills add elevenlabs/skills
```

Verify authentication anytime with:
```bash
elevenlabs auth status
```

*(Prefer using the **ElevenLabs MCP server** directly in Claude Code / Antigravity / Cursor? Connect it via your agent's MCP settings so your agent can call `text_to_speech` tools natively!)*

---

### Step 4: Paste ONE Prompt into Your Coding Agent

Open **Claude Code**, **Antigravity (AGY)**, or **Cursor** inside this folder and paste:

```text
Read SKILL.md and inspect the kit in kit/cartoon-short-kit/.
Use the local .venv for Python packages (never global pip) and ElevenLabs CLI for voiceover with exact word timestamps.

Make a 25–35 second vertical animated cartoon short (1080x1920, 30fps) about:
"[YOUR TOPIC — e.g. waking up at 2 AM to a scary shadow in your bedroom corner that turns out to be a pile of clothes on a chair]"

Style: fun, expressive, all-ages comedy with a strong 2-second hook and a twist ending.
Render a stills contact sheet first so I can check the framing, then render the full MP4 and run QA.
```

Your agent will automatically:
1. Write a punchy script & generate `voice.mp3` + exact word/phrase timestamps via ElevenLabs
2. Draft `work/PLAN.md` with frame-accurate beats
3. Build a custom 3D Three.js world (`web/main.js`, `web/paint.js`), custom 2D cartoon characters (`web/toon.js`), and camera motion (`web/story.js`)
4. Render a stills contact sheet for visual QA, synthesize SFX/music (`audio.py` + `mix.py`), render every frame, and encode the final MP4 with `finish.sh`!

---

## ⚡ Optional: 125× Faster Rendering with NVIDIA GPU

By default, headless Chromium uses CPU SwiftShader (~5–12 s/frame). If you have an **NVIDIA GPU** on Linux, [`kit/cartoon-short-kit/tools/render.mjs`](kit/cartoon-short-kit/tools/render.mjs) is already configured to use hardware WebGL (`--use-gl=angle --use-angle=gl-egl`):

```bash
__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia RESUME=1 node render.mjs frames "0-899"
```

| Renderer | Hardware | Speed | 900 Frames (30s Video) |
|---|---|---|---|
| CPU SwiftShader | 4-core CPU | ~10.0 s/frame | ~150 minutes |
| **NVIDIA `angle-gl-egl`** | **GeForce MX330 (2 GB)** | **0.08–0.15 s/frame** | **~1.5–2 minutes** |

*(Running on a machine without a GPU? Change Chromium args in `render.mjs` back to `--use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist`.)*

---

## 🎨 Showcase Gallery (Built With This Repo)

All three story strips below were generated end-to-end by an AI coding agent from prompts alone:

### 1. Everyday Horror-Comedy — *"The Shadow in the Corner at 2 AM"* (Pareidolia)
> **Style:** Midnight blue moonlight → swaying shadow "arm" → *CLICK!* warm bedroom light reveal (hoodie + cap on chair) · **Audio:** Pure atmospheric horror-comedy SFX (no music) · **34.1s (1,024 frames)**

<img src="examples/strip-sosok-pojok-kamar.jpg" alt="Shadow in the Corner at 2 AM story strip" width="100%" />

### 2. Cartoon Action Comedy — *"Soldiers vs. Giant Emus (Australia, 1932)"*
> **Style:** Looney Tunes Outback chase, 50 km/h speed-blur Emus, jamming truck, crowned Champion Emu podium · **Audio:** Voice + cartoon slapstick SFX · **28.6s (860 frames)**

<img src="examples/strip-emu-war-1932.jpg" alt="Great Emu War 1932 story strip" width="100%" />

### 3. Light Science Comedy — *"The Melted Chocolate Bar That Invented the Microwave (1945)"*
> **Style:** Retro 1945 radar lab, popcorn explosion, exploding egg yolk face-splat, night-blue vibrating H₂O cutaway, giant 340 kg microwave reveal · **Audio:** Voice + Music (−6 dB) + SFX · **33.8s (1,014 frames)**

<img src="examples/strip-microwave-1945.jpg" alt="Melted Chocolate Microwave 1945 story strip" width="100%" />

---

## 📁 Repository Layout

```text
.
├── SKILL.md                   # Core AI agent workflow instructions (cartoon-audio-short)
├── README.md                  # This tutorial & showcase
├── requirements.txt           # Python deps (numpy, pillow — install in .venv)
├── package.json               # Node deps (playwright)
├── examples/                  # Visual showcase spreads & story strips
│   ├── showcase-hero.jpg
│   ├── strip-sosok-pojok-kamar.jpg
│   ├── strip-emu-war-1932.jpg
│   └── strip-microwave-1945.jpg
├── kit/
│   └── cartoon-short-kit/     # 3D Three.js engine, 2D Pen cast tools, GPU render.mjs, mix.py, finish.sh
└── assets/                    # Original archive kits
    ├── cartoon-short-kit.zip
    └── 2D-Animation-20261201T140058Z-1-001.zip
```

---

## 🙌 Credits & Licenses

- **2D Pen & Bean-Head Character Library (`toon.ts`):** Built on [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) (MIT License)
- **3D Engine:** [Three.js](https://threejs.org/) r160 (MIT License)
- **Voice Synthesis:** [ElevenLabs](https://elevenlabs.io/) CLI & Skills
- **Showcase Episodes & GPU Pipeline Tuning:** Created for **Pikiran Main (`@pikiranmain`)**

---

<div align="center">
<b>If this helped you build your own AI animated shorts, drop a ⭐ star on the repo!</b>
</div>

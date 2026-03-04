# GIFraffe

A local macOS desktop app that converts video clips into high-quality GIFs. Built with Python and ffmpeg — no internet connection, no accounts, no data leaves your machine.

---

## What it does

- Import any video file (MP4, MOV, AVI, MKV, WebM)
- Select a clip range using a visual timeline scrubber
- Adjust output width, frame rate, sharpness, and denoise level
- Renders GIFs using ffmpeg's two-pass palette method for best colour quality
- Preview the animated GIF before saving
- Save to any location on your machine

---

## Requirements

| Dependency | Version | Install |
|---|---|---|
| macOS | 10.13+ | — |
| Python | 3.8+ | `brew install python` |
| ffmpeg | any recent | `brew install ffmpeg` |
| pip packages | — | see below |

If you don't have Homebrew: https://brew.sh

---

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd gifraffe
```

### 2. Install ffmpeg

```bash
brew install ffmpeg
```

### 3. Run setup to create the virtual environment

```bash
bash setup.sh
```

This creates `gif-env` inside `GIFraffe.app/Contents/Resources/` and installs all Python dependencies.

### 4. Run the app

**Option A — Double-click the app bundle**

Double-click `GIFraffe.app` (it's inside the repo folder).

**Option B — Run directly from terminal**

```bash
GIFraffe.app/Contents/Resources/gif-env/bin/python3 gif_maker_pro.py
```

---

## Folder structure

```
gifraffe/                         ← git repo root (this folder)
├── GIFraffe.app/                 ← macOS app bundle
│   └── Contents/
│       ├── Info.plist
│       ├── MacOS/launcher        ← shell script, resolves paths dynamically
│       └── Resources/
│           ├── AppIcon.icns
│           └── gif-env/          ← Python venv (created by setup.sh, not committed)
├── gif_maker_pro.py              ← main application source
├── setup.sh                      ← one-shot setup helper
├── .gitignore
└── README.md
```

The launcher resolves all paths at runtime — no usernames or machine-specific paths are hardcoded anywhere.

---

## How to use

1. Open the app and click **Choose Video File**
2. Drag the **Start** and **End** sliders to select your clip range (up to the full video length)
3. Choose an output width and frame rate from the dropdowns
4. Optionally adjust **Sharpen** and **Denoise** sliders
5. Click **Create GIF**
6. Preview the result, then click **Save GIF** to export

---

## Security notes

- No network requests are made at any point
- No API keys, tokens, or credentials are used
- All processing is done locally via ffmpeg subprocesses
- Temporary files are written to `/tmp/` and cleaned up after each render

---

## Troubleshooting

**App won't open / bounces in Dock**
- Run `setup.sh` first to create the venv inside the bundle
- Check that the launcher is executable: `chmod +x GIFraffe.app/Contents/MacOS/launcher`

**"FFmpeg not found" dialog on launch**
- Install ffmpeg: `brew install ffmpeg`
- Confirm it's on your PATH: `which ffmpeg`

**"Python 3 not found" dialog on launch**
- Either activate your venv first and run from terminal, or install Python 3 globally: `brew install python`

**GIF renders but colours look washed out**
- Increase the **Sharpen** slider slightly and reduce clip duration — shorter clips produce better palettes

---

## License

MIT

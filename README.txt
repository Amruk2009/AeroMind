# AeroMind 🖥️✦
> A USB-powered personal AI that knows you, runs anywhere, leaves no trace, and feels like home.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-Apache%202.0-orange)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-green)

---

NOT YET INTEGRATED (planned for future):
- Voice input (mic button visible but disabled — Whisper.cpp phase)
- Knowledge Packs (topic bundles for Medical, Coding, Law)
- Theme switching (setting exists, live reload coming)
- Export chat to file (button exists, wiring pending)
- USB unplug auto-clear detection

MODEL INCLUDED:
- Mistral 7B Instruct v0.3 Q4_K_M (mistral-7b-instruct-v0.3-q4_k_m.gguf)
- Users do NOT need to download the model separately
- Place model in the models/ folder next to AeroMind.exe

---
## What is AeroMind?

AeroMind is a fully offline, portable AI assistant that runs from a USB drive.
No internet. No cloud. No installation. No trace.

Plug it into any Windows PC, double-click, and talk to an AI that actually 
remembers who you are — then unplug, and it's like you were never there.

Built as a response to the real environmental cost of cloud AI:
every ChatGPT query uses ~500ml of water and 2.9Wh of electricity.
AeroMind runs entirely on your hardware. Zero data sent anywhere.

---

## Features

- **Persona Memory** — Create profiles with name, mode, and context. The AI remembers you across sessions.
- **Zero Trace Mode** — Ghost mode that leaves no files, no temp data, no registry entries on the host PC.
- **Drag & Drop File Q&A** — Drop a PDF or TXT onto the window and ask questions about it. Fully offline.
- **Chat History** — Per-profile chat storage with auto-titles, rename, and export.
- **Modes System** — Personal, Student, Researcher, Problem Solver, Creative. Each changes how the AI thinks.
- **Settings Window** — 6-tab settings panel with live save. Temperature, context, themes, privacy, and more.
- **Windows 95 GUI** — Retro warm aesthetic. Raised bevel buttons, classic gray, deep red and orange accents.
- **Single .exe** — Built with PyInstaller. No Python needed on the host machine.

---

## System Requirements

| Spec | Minimum | Recommended |
|------|---------|-------------|
| OS | Windows 10 | Windows 10/11 |
| RAM | 8GB total | 16GB total |
| Storage | 6GB on USB | 32GB USB drive |
| CPU | x64, SSE4.2 | x64, AVX2 |
| Internet | Not required | Not required |

---

## USB Structure
```
AeroMind USB/
├── AeroMind.exe          ← Double-click to launch
├── models/
│   └── mistral-7b-instruct-v0.3.Q4_K_M.gguf   ← Download separately (4GB)
└── data/                 ← Auto-created on first run
    ├── profiles/
    ├── chats/
    └── settings.json
```

---

## Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/AeroMind.git
cd AeroMind
```

### 2. Install dependencies
```bash
pip install llama-cpp-python --prefer-binary
pip install Pillow customtkinter
```

### 3. Download the model
Download `mistral-7b-instruct-v0.3.Q4_K_M.gguf` from HuggingFace:
```
https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3
```
Place it in: `src/models/`

### 4. Run
```bash
cd src/gui
python main_window.py
```

### 5. Build .exe (optional)
```bash
cd D:\AEROMIND
python build.py
```

---

## Project Structure
```
AeroMind/
├── build.py                    ← PyInstaller build script
├── src/
│   ├── engine/
│   │   └── llama_core.py       ← Mistral 7B engine wrapper
│   └── gui/
│       ├── main_window.py      ← Main chat interface
│       ├── splash_screen.py    ← Loading screen with async model load
│       ├── profile_selector.py ← User profile grid
│       └── settings_window.py  ← 6-tab settings panel
└── data/                       ← Auto-generated (not tracked by git)
    ├── profiles/
    ├── chats/
    └── settings.json
```

---

## Tech Stack

| Layer | Tool |
|-------|------|
| AI Engine | llama.cpp (CPU-only, no GPU needed) |
| AI Model | Mistral 7B Instruct v0.3 Q4_K_M |
| GUI | Python + Tkinter (classic, no ttk) |
| Storage | SQLite + JSON |
| Bundling | PyInstaller (single .exe) |

---

## Roadmap

- [x] Core engine with streaming
- [x] Win95 GUI shell
- [x] Splash screen with async loading
- [x] Real AI integration with stop button
- [x] Profile selector with memory
- [x] Chat history with per-profile storage
- [x] Settings window (6 tabs, live save)
- [x] PyInstaller .exe build
- [ ] Voice input via Whisper.cpp
- [ ] Knowledge Packs (Medical, Coding, Law topic bundles)
- [ ] AeroMind Lite (Phi-3 Mini for 4GB RAM devices)
- [ ] Community GGUF model support

---

## Why AeroMind?

This project started with a simple question:
**if we can run an OS from a USB drive, why not an AI?**

Existing local AI tools like Ollama and LM Studio are built for developers.
AeroMind is built for everyone else — students on shared school computers,
journalists who need zero data leakage, people in low-bandwidth areas,
anyone who wants AI without feeding data to Big Tech.

This isn't anti-AI. It's responsible AI.

---

## License

Apache 2.0 — free to use, modify, and distribute.
See [LICENSE](LICENSE) for details.

---

## Author

**Kurma Jnan**  
Built with zero budget, one USB drive, and a lot of patience.

---

## Contributing

Pull requests are welcome. If you find a bug or want to add a feature,
open an issue first so we can discuss it.

Please keep the Windows 95 aesthetic intact. It's not a bug. It's the soul of the project.
```

---
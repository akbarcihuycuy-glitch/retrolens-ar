# Contributing to RETROLENS AR

Thank you for your interest in contributing to **RETROLENS AR**! Whether you want to add new real-time filters, improve gesture accuracy, fix cross-platform camera issues, or write tests, your contributions are welcome.

## Getting Started

### 1. Fork and Clone the Repository
1. Click the **Fork** button at the top right of this repository.
2. Clone your fork locally:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/retrolens-ar.git](https://github.com/YOUR_USERNAME/retrolens-ar.git)
   cd retrolens-ar
   ```

### 2. Set Up Your Development Environment
RETROLENS AR currently supports **Python 3.8 – 3.11** (pinned to `mediapipe==0.10.21` for `mp.solutions.hands` compatibility).

**Windows (Command Prompt):**
```cmd
python -m venv venv
.\venv\Scripts\activate.bat
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the App
```bash
python portal_filter.py
```

## Making Changes

1. Create a new branch from `main` using a descriptive name:
   ```bash
   git checkout -b feat/add-cartoon-filter
   ```
2. Keep changes focused and modular.
3. Follow [Conventional Commits](https://www.conventionalcommits.org/) for commit messages:
   - `feat:` new filter, gesture, or feature
   - `fix:` bug fix or compatibility fix
   - `refactor:` code restructuring without changing behavior
   - `docs:` documentation updates
   - `test:` adding or updating tests
4. Avoid non-ASCII characters (such as emojis) inside `cv2.putText()` calls, as OpenCV's Hershey fonts cannot render them.

## Submitting a Pull Request

Before opening a Pull Request, please check the following:
- [ ] The application runs cleanly with `python portal_filter.py` without crashes.
- [ ] Existing gestures (Peace-Slingshot, 4-Corner Portal, and Open Palm Reset) still work as expected.
- [ ] `README.md` or comments are updated if you changed controls, filters, or CLI options.
- [ ] Your PR description clearly explains **what** changed and **why** (attach a short screenshot or GIF for visual changes).

## Reporting Bugs & Suggesting Features

- Check existing [Issues](https://github.com/akbarcihuycuy-glitch/retrolens-ar/issues) first to avoid duplicates.
- For bug reports, include your **OS**, **Python version**, **webcam setup**, and the full terminal traceback.
- Looking for somewhere to start? Check issues labeled `good first issue` or `help wanted`!
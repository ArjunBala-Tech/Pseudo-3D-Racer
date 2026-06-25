# Arjun is Late to School

A browser-playable racing game. Built in Python + pygame, compiled to
WebAssembly with [pygbag](https://pygame-web.github.io/) so it runs in any
modern web browser — no install required.

**▶ Play it: `https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/`**
*(this URL becomes live after you finish the steps below)*

---

## Controls

| Key | Action |
|-----|--------|
| `Space` | Start / begin game (from menu) |
| `E` | Start engine |
| `W` | Accelerate |
| `S` | Slow down / brake |
| `A` | Turn left |
| `D` | Turn right |
| `R` | Quick restart |

---

## How to publish this on GitHub Pages (one-time setup)

You do **not** need to build anything on your own computer. GitHub builds the
web version automatically every time you push.

### 1. Create the repository
1. Go to <https://github.com/new>.
2. Give it a name (this becomes part of your play URL).
3. Set it to **Public**.
4. Click **Create repository**.

### 2. Upload these files
Drag-and-drop **everything in this folder** into the repo using GitHub's
"uploading an existing file" link, OR push with git:

```bash
git init
git add .
git commit -m "Add game"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
git push -u origin main
```

> Make sure the `assets/` folder (with your car PNGs and sound files) and the
> hidden `.github/` folder are both included.

### 3. Turn on GitHub Pages
1. In your repo, go to **Settings → Pages**.
2. Under **Build and deployment → Source**, choose **GitHub Actions**.
   *(NOT "Deploy from a branch")*

### 4. Wait for the build
1. Go to the **Actions** tab in your repo.
2. You'll see a workflow named **"Build and Deploy Game"** running.
3. When it finishes (green check, ~1–2 minutes), your game is live at:
   `https://YOUR-USERNAME.github.io/YOUR-REPO-NAME/`

That's it. Anyone who opens that link plays the game instantly in their browser.

### Updating the game later
Just edit `main.py` (or swap assets) and push again — the site rebuilds and
redeploys automatically. No extra steps.

---

## Notes
- **First load takes ~10–20 seconds** while the browser downloads the Python
  runtime. After that it's cached and loads fast.
- Works best in Chrome, Edge, Brave, or Firefox. Mobile Safari needs iOS 15+.
- Sound files are converted to `.ogg` automatically during the build.

## Project structure
```
.
├── main.py                      # the game (pygbag-compatible, async loop)
├── assets/                      # car sprites + sound effects
└── .github/workflows/deploy.yml # auto-builds & publishes on every push
```

# 📄 Research Paper Summarizer

Upload a research paper (PDF) and get:
- Summary
- Key contributions
- Limitations
- Future work
- Quiz generation (multiple-choice questions)
- Free-form Q&A about the paper

**Tech stack:** LangChain, FAISS, Hugging Face (embeddings + local LLM), FastAPI (backend), HTML/CSS/JS (frontend)

---

## 1. Project structure

```
research-paper-summarizer/
├── backend/
│   ├── main.py            # FastAPI app (API endpoints)
│   ├── rag_pipeline.py     # PDF loading, chunking, FAISS, LangChain chains
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── .gitignore
└── README.md
```

## 2. Run it locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # optional, defaults already work
uvicorn main:app --reload --port 8000
```

The first run will download the embedding model and the local `flan-t5-base`
model from Hugging Face (a few hundred MB) — this can take a few minutes.

The backend also serves the frontend automatically, so once it's running you
can just open:

```
http://localhost:8000
```

### Frontend only (optional, alternative)

If you'd rather run the frontend separately (e.g. with VS Code's "Live
Server" extension), just open `frontend/index.html` in a browser while the
backend is running on port 8000. `script.js` already points at
`http://localhost:8000`.

### Notes on the LLM
By default the app runs `google/flan-t5-base` **locally on your CPU** — no
API key needed, but answers are fairly simple since it's a small model. To
get much better results, swap `_llm` in `backend/rag_pipeline.py` for the
Hugging Face Inference API (`langchain_huggingface.HuggingFaceEndpoint`)
using the `HUGGINGFACEHUB_API_TOKEN` in `.env`, or swap in an OpenAI/Anthropic
model if you have one available.

---

## 3. Pushing this project to GitHub (complete beginner walkthrough)

This assumes you have **never used Git or GitHub before**. Follow every step in order.

### Step 1 — Create a GitHub account
1. Go to [https://github.com](https://github.com)
2. Click **Sign up** and follow the instructions (email, username, password).

### Step 2 — Install Git on your computer
1. Go to [https://git-scm.com/downloads](https://git-scm.com/downloads)
2. Download the installer for your OS (Windows/Mac/Linux) and run it, keeping the default options.
3. Confirm it installed correctly by opening a terminal (Command Prompt / Terminal / PowerShell) and typing:
   ```bash
   git --version
   ```
   You should see something like `git version 2.44.0`.

### Step 3 — Tell Git who you are (one-time setup)
In your terminal:
```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```
Use the same email you used for your GitHub account.

### Step 4 — Create a new (empty) repository on GitHub
1. Log into GitHub.
2. Click the **+** icon (top right) → **New repository**.
3. Repository name: `research-paper-summarizer` (or anything you like).
4. Keep it **Public** or **Private** — your choice.
5. **Do NOT** check "Add a README file" (we already have one) — leave everything unchecked.
6. Click **Create repository**.
7. GitHub will show you a page with a URL like:
   ```
   https://github.com/your-username/research-paper-summarizer.git
   ```
   Keep this page open — you'll need that URL in Step 6.

### Step 5 — Unzip the project and open a terminal in it
1. Unzip the file you downloaded from this conversation.
2. Open a terminal and navigate into the folder, e.g.:
   ```bash
   cd path/to/research-paper-summarizer
   ```
   (On Windows, you can also just open the unzipped folder, type `cmd` in the address bar, and press Enter.)

### Step 6 — Turn the folder into a Git repository and push it
Run these commands one at a time, in order:

```bash
git init
git add .
git commit -m "Initial commit: research paper summarizer app"
git branch -M main
git remote add origin https://github.com/your-username/research-paper-summarizer.git
git push -u origin main
```

Replace `your-username/research-paper-summarizer.git` with the actual URL from Step 4.

**What each command does:**
| Command | What it means |
|---|---|
| `git init` | Turns this folder into a Git project |
| `git add .` | Stages all files, telling Git "include these in the next save" |
| `git commit -m "..."` | Saves a snapshot of your project with a message describing it |
| `git branch -M main` | Names your main branch `main` (GitHub's default) |
| `git remote add origin <url>` | Links your local folder to the GitHub repository online |
| `git push -u origin main` | Uploads (pushes) your commit to GitHub |

### Step 7 — Authenticate
The first time you push, GitHub will ask you to log in.
- If a browser window pops up, just log in and approve.
- If it asks for a username/password in the terminal: GitHub no longer accepts your account password directly. Instead:
  1. Go to GitHub → click your profile photo → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**.
  2. Click **Generate new token (classic)**, check the `repo` scope, generate it, and **copy the token** (you'll only see it once).
  3. When the terminal asks for a password, paste this token instead.

### Step 8 — Verify
Refresh your GitHub repository page in the browser — you should now see all your project files there. 🎉

### Making future changes
Whenever you edit files and want to save the new version to GitHub:
```bash
git add .
git commit -m "Describe what you changed"
git push
```

---

## 4. Important: don't commit secrets
The `.gitignore` file already excludes `.env` (where your API keys would go)
and the `uploaded_papers/` folder (uploaded PDFs), so they won't accidentally
get pushed to GitHub. Never paste real API keys directly into code you push publicly.

"""One-time local consent. Never commits credentials or uploads a video."""
import json
import logging
import os
from pathlib import Path
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

REPO = "nizomovakmal2525-cpu/Quvonch_projects"
NAME = "YOUTUBE_OAUTH_JSON"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"
TITLE = "Quvonch Studio"
logging.disable(logging.CRITICAL)


def config(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))["installed"]
    if (data["project_id"] != "quvonch-studio" or
            not data["client_id"].endswith(".apps.googleusercontent.com") or
            not data["client_secret"]):
        raise ValueError("Wrong project")
    return {"installed": {
        "client_id": data["client_id"], "client_secret": data["client_secret"],
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost"],
    }}


def authorize(client, scopes=(SCOPE,)):
    flow = InstalledAppFlow.from_client_config(
        client, list(scopes), autogenerate_code_verifier=True)
    credentials = flow.run_local_server(
        host="127.0.0.1", port=0, timeout_seconds=300,
        authorization_prompt_message=None, access_type="offline",
        prompt="select_account consent",
        success_message="Google javobi olindi. Quvonch Studio oynasiga qayting.")
    if not credentials.refresh_token:
        raise ValueError("No offline permission")
    credentials.refresh(Request())
    if credentials.granted_scopes and not set(scopes).issubset(credentials.granted_scopes):
        raise ValueError("Missing permission")
    return json.dumps(dict(client_id=credentials.client_id,
                           client_secret=credentials.client_secret,
                           refresh_token=credentials.refresh_token))


def gh(*args, payload=None):
    exe = Path(os.environ["ProgramFiles"]) / "GitHub CLI" / "gh.exe"
    if not exe.is_file():
        raise FileNotFoundError()
    env = {k:v for k,v in os.environ.items() if not k.startswith(("GH_", "GITHUB_"))}
    env["GH_HOST"] = "github.com"
    return subprocess.run([str(exe), *args], env=env, input=payload,
                          text=True, capture_output=True, timeout=90)


def main(analytics=False):
    name = "YOUTUBE_ANALYTICS_JSON" if analytics else NAME
    scopes = ["https://www.googleapis.com/auth/"+s for s in ("youtube.readonly","yt-analytics.readonly")] if analytics else [SCOPE]
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    problem = "GitHub CLI o‘rnating va gh auth login orqali github.com hisobiga kiring."
    try:
        if gh("auth", "status", "--hostname", "github.com").returncode:
            raise ValueError()
        problem = "GitHub hisobingizda loyiha sirlarini boshqarish huquqini tekshiring."
        listing = gh("secret", "list", "--repo", REPO, "--json", "name")
        if listing.returncode:
            raise ValueError()
        existing = any(s["name"] == name for s in json.loads(listing.stdout))
        path = filedialog.askopenfilename(parent=root, title="Yangi Desktop app JSON faylini tanlang",
                                          filetypes=[("Google OAuth", "*.json")])
        if not path:
            return
        problem = "Quvonch Studio loyihasining yangi Desktop app JSON faylini tanlang."
        client = config(path)
        problem = "Google ruxsatini tekshiring. Yangi JSON bilan qayta urinib ko‘ring."
        secret = authorize(client, scopes)
        action = "almashtirilsinmi" if existing else "saqlansinmi"
        if not messagebox.askyesno(TITLE, f"{REPO}\nGitHub Actions Secrets ichida {name} {action}?\n"
                                    + ("Kanal va statistika faqat o‘qiladi." if analytics else "Bu ruxsat kanalga video yuklash imkonini beradi."), parent=root):
            return
        problem = "GitHub sirni saqlamadi. GitHub ruxsatlarini tekshiring."
        if gh("secret", "set", name, "--repo", REPO, payload=secret).returncode:
            raise ValueError()
        if analytics:
            problem = "Ruxsat saqlandi. GitHub Actions ichida YouTube Analytics ni ishga tushiring."
            if gh("workflow","run","analytics.yml","--ref","main","--repo",REPO).returncode:
                raise ValueError()
            messagebox.showinfo(TITLE,"Ruxsat saqlandi. Hisobot so‘raldi. Bir necha daqiqadan keyin Statistikani oching.",parent=root)
        else:
            messagebox.showinfo(TITLE, "Ruxsat saqlandi. Video yuklanmadi.", parent=root)
    except Exception:
        messagebox.showerror(TITLE, problem, parent=root)
    finally:
        root.destroy()


if __name__ == "__main__":
    import sys
    main(analytics=sys.argv[1:] == ["--analytics"])

from uuid import UUID
import studio
from flask import Flask, abort, render_template, request, send_from_directory

from studio import PLATFORMS, generate, new_job

app = Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=1024**3, TRUSTED_HOSTS=["localhost", "127.0.0.1"])


def page(**kwargs):
    return render_template("studio.html", platforms=PLATFORMS, **kwargs)


@app.errorhandler(413)
def too_large(error):
    return page(error="Fayl 1 GB dan katta."), 413


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return page()
    if request.headers.get("X-Studio") != "1":
        abort(403)
    url = request.form.get("url", "").strip()
    video = request.files.get("video")
    if bool(url) == bool(video):
        return page(error="Bitta video yoki havola kiriting."), 400
    folder = new_job()
    if video:
        video.save(folder / f"{folder.name}.mp4")
    srt = request.files.get("srt")
    if srt:
        srt.save(folder / "input.srt")
    try:
        files = generate(folder, url, request.form.get("language"),
                         request.form.get("count", 0, int), request.form.get("seconds", 0, int),
                         request.form.get("platform"), "subtitles" in request.form)
    except Exception:
        app.logger.exception("Render failed")
        return page(error="Lavha yaratilmadi. Video, SRT va Whisper modeli mavjudligini tekshiring."), 422
    return page(job=str(UUID(folder.name)), files=files)


@app.get("/clips/<uuid:job>/<name>")
def clip(job, name):
    if not name.endswith(".mp4") or not name.startswith(("youtube-shorts-", "instagram-reels-", "tiktok-")):
        abort(404)
    return send_from_directory(studio.ROOT / job.hex, name)


if __name__ == "__main__":
    app.run(port=5050)

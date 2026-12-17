import io
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch, Mock

import studio
from app import app
from bot import handle


class StudioTest(unittest.TestCase):
    def test_rank(self):
        segments = [dict(start=i, end=i+15, text=text)
                    for i, text in [(0, "Salom"), (15, "Nega?"), (30, "Xayr")]]
        self.assertEqual(studio.select(segments, 2, 15), [(15, 30), (0, 15)])

    def test_private(self):
        with app.test_client() as client:
            self.assertEqual(client.post("/").status_code, 403)
        with self.assertRaises(ValueError):
            studio.generate(Path("."), "file:///etc/passwd")

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(studio, "ROOT", Path(tmp)):
            video = Path(tmp) / "input.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=black:s=640x360", "-f", "lavfi", "-i", "sine",
                            "-t", "2", str(video)], check=True)
            srt = b"1\n00:00:00,000 --> 00:00:02,000\nSalom dunyo!\n"
            client = app.test_client()
            data = dict(video=(io.BytesIO(video.read_bytes()), "video.mp4"),
                        srt=(io.BytesIO(srt), "a.srt"), language="uz", platform="TikTok",
                        count="1", seconds="15", subtitles="on")
            response = client.post("/", data=data, headers={"X-Studio": "1"})
            self.assertEqual(response.status_code, 200)
            link = re.search('src="(/clips/[^"]+)"', response.text)[1]
            output = next(Path(tmp).glob("*/tiktok-1.mp4"))
            with client.get(link) as download:
                self.assertEqual(download.data, output.read_bytes())
            streams = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                "stream=codec_name,width,height", "-of", "csv=p=0", str(output)])
            self.assertIn(b"h264,720,1280", streams)
            self.assertIn(b"aac", streams)
            frame = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", "1",
                "-i", str(output), "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "-"])
            self.assertGreater(max(frame), 150)


class BotTest(unittest.IsolatedAsyncioTestCase):
    @patch.dict(os.environ, TELEGRAM_CHAT_ID="42")
    async def test_access(self):
        msg = Mock(text="/start", reply_text=AsyncMock())
        msg.chat.type = "private"
        msg.chat.id = 1
        await handle(Mock(effective_message=msg), None)
        msg.reply_text.assert_not_called()
        msg.chat.id = 42
        await handle(Mock(effective_message=msg), None)
        msg.reply_text.assert_awaited_once()

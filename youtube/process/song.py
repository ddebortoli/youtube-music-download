import logging
import os

import requests
import yt_dlp

logger = logging.getLogger(__name__)


class YoutubeHandler:

    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.downloads_path = os.path.join(BASE_DIR, "../../downloads")
        os.makedirs(self.downloads_path, exist_ok=True)

    def download_song(self, url: str) -> dict:

        # Youtube added reproduction list on music, if it is present then ydl will try to download every one of them.
        if "&list" in url:
            url = url.split("&list")[0]

        downloaded_file, message = "", ""
        response = requests.request("GET", url=url)
        if response.status_code == 200 and "youtube.com" in url:
            try:
                ydl_opts = {
                    "format": "bestaudio/best",
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "192",
                        }
                    ],
                    "outtmpl": os.path.join(self.downloads_path, "%(title)s.%(ext)s"),
                    "ffmpeg_location": "/usr/bin",  # solo si querés ser explícito
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    # extract_info devuelve metadata y realiza la descarga si download=True
                    info = ydl.extract_info(url, download=True)
                    # Obtener nombre del archivo final
                    downloaded_file = ydl.prepare_filename(info).replace(".webm", ".mp3")  # postprocesado a mp3
                # Guardar en el modelo para poder usarlo después

            except Exception as e:
                logger.error(f"Error downloading audio: {e}")
                message = f"Audio download failed: {str(e)}"

        return downloaded_file, message

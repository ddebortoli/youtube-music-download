import os
from urllib.parse import urlparse

from django.http import FileResponse, Http404
from ninja import Router

from youtube.process.song import YoutubeHandler

router = Router()


@router.get("/music/download/")
def get_song(request, url: str):
    # Validar que la URL sea de YouTube
    parsed = urlparse(url)
    if "youtube.com" not in parsed.netloc and "youtu.be" not in parsed.netloc:
        raise Http404("Invalid YouTube URL")

    # Descargar el audio (tu función sincrónica)
    download_path, message = YoutubeHandler().download_song(url=url)

    if not download_path or not os.path.exists(download_path):
        raise Http404(f"Download failed: {message}")

    # Nombre del archivo que verá el usuario
    filename = os.path.basename(download_path)

    # Devolver el archivo como descarga
    return FileResponse(open(download_path, "rb"), filename=filename, content_type="audio/mpeg")

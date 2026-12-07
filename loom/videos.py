"""Vidéos YouTube : recherche et lecture dans Loom, sans rien enregistrer.

La recherche utilise yt-dlp (déjà présent pour les téléchargements) en mode « plat » : rapide,
sans résoudre chaque vidéo. La lecture renvoie au navigateur une URL de flux vidéo progressif
(MP4 lu nativement par <video>) : le serveur la résout à la demande et la garde en mémoire un
moment. Pour garder une vidéo en audio dans la bibliothèque, on passe par le téléchargement
habituel (bouton « Télécharger l'audio », qui réutilise l'import par lien).
"""
from __future__ import annotations

import logging
import re
import threading
import time

log = logging.getLogger("loom.videos")

_TTL = 900.0
_cache: dict[str, tuple[float, dict]] = {}
_lock = threading.Lock()

_FMT = "best[ext=mp4][acodec!=none][vcodec!=none][height<=720]/best[ext=mp4][acodec!=none][vcodec!=none]/best[ext=mp4]/best"


def _clean_video_id(vid: str) -> str:
    vid = (vid or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", vid):
        raise ValueError("Identifiant de vidéo invalide")
    return vid


def search(query: str, n: int = 16) -> list[dict]:
    """Résultats de recherche YouTube : [{id, title, channel, dur, thumb}] (sans résoudre les flux)."""
    query = (query or "").strip()
    if not query:
        raise ValueError("Recherche vide")
    import yt_dlp

    opts = {
        "quiet": True, "no_warnings": True, "noplaylist": True, "skip_download": True,
        "extract_flat": "in_playlist", "playlistend": max(4, min(int(n), 30)),
        "socket_timeout": 15,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch{max(4, min(int(n), 30))}:{query}", download=False)
    out = []
    for e in (info or {}).get("entries") or []:
        if not e or not e.get("id"):
            continue
        out.append({
            "id": e["id"],
            "title": (e.get("title") or "Vidéo")[:200],
            "channel": (e.get("channel") or e.get("uploader") or "")[:120],
            "dur": int(e.get("duration") or 0),
            "thumb": e.get("thumbnail") or f"https://i.ytimg.com/vi/{e['id']}/mqdefault.jpg",
        })
    return out


def resolve(vid: str) -> dict:
    """Flux vidéo progressif lisible par <video> : {url, title, dur}. RuntimeError si introuvable."""
    vid = _clean_video_id(vid)
    now = time.monotonic()
    with _lock:
        hit = _cache.get(vid)
        if hit and now - hit[0] < _TTL:
            return hit[1]
    import yt_dlp

    opts = {
        "quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": True,
        "format": _FMT, "socket_timeout": 15,
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
    if not info or not info.get("url"):
        raise RuntimeError("Flux vidéo introuvable pour cette vidéo")
    data = {"url": info["url"], "title": (info.get("title") or vid)[:200],
            "dur": int(info.get("duration") or 0), "channel": (info.get("channel") or "")[:120]}
    with _lock:
        if len(_cache) > 64:
            _cache.clear()
        _cache[vid] = (now, data)
    return data


def watch_url(vid: str) -> str:
    return f"https://www.youtube.com/watch?v={_clean_video_id(vid)}"

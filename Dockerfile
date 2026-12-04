# Onde — image Docker pour NAS (TrueNAS Scale, Synology, etc.)
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg ca-certificates git \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY onde ./onde
COPY onde_app.py .

# Le conteneur n'a ni écran ni enceinte : mode « enceinte Pi » désactivé.
ENV ONDE_HOST=0.0.0.0 \
    ONDE_PORT=30800 \
    ONDE_PI_PLAYER=0 \
    ONDE_MUSIC_DIR=/music \
    ONDE_DATA_DIR=/data \
    PYTHONUNBUFFERED=1

EXPOSE 30800
VOLUME ["/music", "/data"]

CMD ["python", "-m", "onde"]

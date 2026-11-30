"""Offline text-to-speech with an OpenAI-compatible endpoint.

POST /v1/audio/speech {"input": "...", "voice": "alloy"} -> WAV audio.
Backed by Piper, runs on the CPU, and listens on 127.0.0.1 only.
The chat interface calls it with a shared token so other local
programs cannot use it.

Environment:
  GALLEON_VOICE_DIR    folder of Piper .onnx voices
  GALLEON_TOOL_TOKEN   shared secret expected in the Authorization header
"""
import asyncio
import io
import os
import wave

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import Response
from piper import PiperVoice
from pydantic import BaseModel

VOICE_DIR = os.environ.get("GALLEON_VOICE_DIR", "/opt/galleon/voices")
TOKEN = os.environ["GALLEON_TOOL_TOKEN"]
DEFAULT_VOICE = "en_US-lessac-medium"
ALIASES = {"alloy": "en_US-lessac-medium", "echo": "en_US-ryan-high", "fable": "en_GB-alba-medium",
           "nova": "en_US-amy-medium", "onyx": "en_US-ryan-high", "shimmer": "en_US-amy-medium"}

voices, lock = {}, asyncio.Lock()
app = FastAPI(title="Galleon speech")


def get_voice(name):
    name = ALIASES.get(name, name)
    path = os.path.join(VOICE_DIR, name + ".onnx")
    if not os.path.exists(path):
        name, path = DEFAULT_VOICE, os.path.join(VOICE_DIR, DEFAULT_VOICE + ".onnx")
    if name not in voices:
        voices[name] = PiperVoice.load(path)
    return voices[name]


class Speech(BaseModel):
    input: str
    voice: str = "alloy"
    model: str = "piper"


@app.get("/v1/audio/voices")
def list_voices():
    return {"voices": sorted(f[:-5] for f in os.listdir(VOICE_DIR) if f.endswith(".onnx"))}


@app.post("/v1/audio/speech")
async def speech(req: Speech, authorization: str = Header("")):
    if authorization.removeprefix("Bearer ").strip() != TOKEN:
        raise HTTPException(401, "bad token")
    text = req.input.strip()[:5000]
    if not text:
        raise HTTPException(400, "empty text")

    def synth():
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            get_voice(req.voice).synthesize_wav(text, w)
        return buf.getvalue()

    async with lock:  # one synthesis at a time keeps CPU use predictable
        audio = await asyncio.to_thread(synth)
    return Response(audio, media_type="audio/wav")

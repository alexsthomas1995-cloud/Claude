"""ElevenLabs helper. The key is read from .env / the environment and never printed."""
import os, json, base64, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

def _key():
    k = os.environ.get("ELEVENLABS_API_KEY")
    env = ROOT / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ELEVENLABS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip("\"'")
    return k or "injected-by-proxy"   # cloud sessions: the proxy adds the real key

def post(path, body):
    r = urllib.request.Request("https://api.elevenlabs.io" + path, json.dumps(body).encode(),
        {"xi-api-key": _key(), "Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(r, timeout=120).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read()[:400]}")

def tts(voice, text, out, model="eleven_v4", seed=None, **settings):
    """Saves out.mp3 + out.json (character timestamps)."""
    b = {"text": text, "model_id": model, "voice_settings": settings}
    if seed is not None: b["seed"] = seed
    d = json.loads(post(f"/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", b))
    out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    out.with_suffix(".json").write_text(json.dumps({"text": text, "voice": voice, "model": model,
        "seed": seed, "settings": settings, "alignment": d.get("alignment")}))

def sfx(text, out, duration, influence=0.5):
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(out).write_bytes(post("/v1/sound-generation?output_format=mp3_44100_128",
        {"text": text, "duration_seconds": duration, "prompt_influence": influence}))

"""3D illustrations for cards and reels: Microsoft Fluent Emoji 3D (MIT license).

Pass the emoji character itself in posts.json (e.g. "🍺"). The full 3D set (~3,400 PNG/WebP,
256x256) is downloaded once from the npm registry (@lobehub/fluent-emoji-3d) into
~/.cache/bny-emoji and embedded into the HTML as data URIs. If it can't be fetched,
pictures are skipped with a warning and rendering continues as text-only.

Also: photo(path) embeds a local photo (jpg/png/webp) for a full-bleed background.
"""
import base64, io, pathlib, sys, tarfile, urllib.request

PKG = "https://registry.npmjs.org/@lobehub/fluent-emoji-3d/-/fluent-emoji-3d-1.1.0.tgz"
CACHE = pathlib.Path.home() / ".cache" / "bny-emoji"
_warned = set()


def _assets():
    d = CACHE / "package" / "assets"
    if d.is_dir() and any(d.iterdir()):
        return d
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(PKG, timeout=120) as r:
            data = r.read()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            tf.extractall(CACHE, filter="data")
        return d if d.is_dir() else None
    except Exception as ex:  # network blocked etc.
        if "dl" not in _warned:
            print(f"[emoji] 3D 이모지 세트를 받지 못해 그림 없이 진행: {ex}", file=sys.stderr)
            _warned.add("dl")
        return None


def _codes(ch):
    full = "-".join(f"{ord(c):x}" for c in ch)
    bare = "-".join(f"{ord(c):x}" for c in ch if ord(c) != 0xFE0F)
    return [full, bare, bare + "-fe0f"]


def uri(ch):
    """data: URI of the 3D picture for an emoji character, or None."""
    if not ch:
        return None
    d = _assets()
    if not d:
        return None
    for c in _codes(ch):
        p = d / f"{c}.webp"
        if p.exists():
            return "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
    if ch not in _warned:
        print(f"[emoji] 3D 그림이 없는 이모지: {ch!r} ({_codes(ch)[0]}) — 다른 이모지로 바꾸세요", file=sys.stderr)
        _warned.add(ch)
    return None


def img(ch, cls):
    u = uri(ch)
    return f'<img class="{cls}" src="{u}">' if u else ""


def photo(path):
    """data: URI for a local photo file, or None."""
    p = pathlib.Path(path)
    if not p.exists():
        print(f"[photo] 파일 없음: {p}", file=sys.stderr)
        return None
    mime = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}.get(p.suffix.lower(), "jpeg")
    return f"data:image/{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def check(ch):
    """True if a 3D picture exists for this emoji (for validating posts.json)."""
    return uri(ch) is not None


if __name__ == "__main__":
    # python3 tools/emoji.py 🍺 💧 ...  -> shows which emojis have a 3D picture
    for ch in sys.argv[1:]:
        print(ch, "OK" if check(ch) else "없음")

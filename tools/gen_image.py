"""AI-generated photos for covers (OpenAI image API).

Usage: python3 tools/gen_image.py posts/<date>/posts.json
For every slide with "photo_prompt" (cover / cta) and no existing "photo" file, generates a
vertical photo, saves it to posts/<date>/assets/<post_id>_<n>.jpg and writes "photo" back into
posts.json. render.py / make_reel.py then use it as a full-bleed background.

Needs env OPENAI_API_KEY and network access to api.openai.com. Without them it prints a notice
and exits 0, so the posts fall back to 3D illustrations (emoji). The key is never printed.
Env: OPENAI_IMAGE_MODEL (default gpt-image-1), OPENAI_IMAGE_QUALITY (default medium).
"""
import base64, io, json, os, pathlib, sys, urllib.error, urllib.request

MODEL = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1")
QUALITY = os.environ.get("OPENAI_IMAGE_QUALITY", "medium")
STYLE = ("Photorealistic editorial photo for a Korean men's grooming magazine, vertical 2:3, "
         "cinematic moody lighting, shallow depth of field, rich but natural colors, dark tones "
         "toward the bottom of the frame (text will be placed there). No text, no letters, no logos, "
         "no brand names, no watermark. Any person must be a fictional, ordinary-looking Korean man "
         "in his 20s-30s, not resembling any real celebrity. Scene: ")


def generate(prompt, out_jpg):
    key = os.environ["OPENAI_API_KEY"]
    body = json.dumps({"model": MODEL, "prompt": STYLE + prompt, "size": "1024x1536",
                       "quality": QUALITY, "n": 1}).encode()
    req = urllib.request.Request("https://api.openai.com/v1/images/generations", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    raw = base64.b64decode(data["data"][0]["b64_json"])
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_jpg, "JPEG", quality=88)


def main(src):
    src = pathlib.Path(src)
    posts = json.loads(src.read_text())
    todo = [(p, i, s) for p in posts for i, s in enumerate(p["slides"], 1)
            if s.get("photo_prompt") and not (s.get("photo") and (src.parent / s["photo"]).exists())]
    if not todo:
        print("[photo] 생성할 photo_prompt 없음")
        return 0
    if not os.environ.get("OPENAI_API_KEY"):
        print("[photo] OPENAI_API_KEY 없음 → AI 사진 없이 3D 그림으로 진행")
        return 0
    made, failed = 0, []
    for p, i, s in todo:
        rel = f"assets/{p['id']}_{i:02d}.jpg"
        try:
            generate(s["photo_prompt"], src.parent / rel)
            s["photo"] = rel
            made += 1
            print(f"[photo] 생성: {rel}")
        except urllib.error.HTTPError as ex:
            msg = ex.read().decode("utf-8", "replace")[:300]
            failed.append(f"{p['id']} 슬라이드{i}: HTTP {ex.code} {msg}")
        except Exception as ex:
            failed.append(f"{p['id']} 슬라이드{i}: {type(ex).__name__}: {str(ex)[:200]}")
    src.write_text(json.dumps(posts, ensure_ascii=False, indent=1))
    for f in failed:
        print("[photo] 실패:", f)
    print(f"[photo] 완료 {made}장, 실패 {len(failed)}장")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

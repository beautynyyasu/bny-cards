"""YouTube Shorts metadata for reel items in queue.json.

python3 tools/youtube_meta.py <YYYY-MM-DD>            # add/refresh `youtube` on that date's reel items
python3 tools/youtube_meta.py <YYYY-MM-DD> --print    # preview only, queue.json untouched

Each reel item in queue.json gets:
  "youtube": {"title", "description", "tags", "category_id", "made_for_kids", "synthetic_media"}
Make (YouTube > Upload a Video) maps these fields directly; tools/upload_youtube.py uses them too.

Title: posts.json item `yt_title` if the daily task wrote one, else cover headline + sub.
Description: the Instagram caption with Instagram-only lines swapped for YouTube ones
(friend tag / save / comment-for-DM -> subscribe + channel-profile link), hashtags led by #Shorts.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TITLE_MAX = 100          # YouTube limit (characters)
DESC_MAX_BYTES = 4900    # YouTube limit is 5000 bytes
TAGS_MAX_CHARS = 450     # YouTube limit is 500 characters for all tags together
CATEGORY_HOWTO_STYLE = "26"
FIXED_FRONT_TAGS = ["#Shorts", "#뷰티와야수", "#남자피부관리"]   # first 3 show above the title
HASHTAG_LIMIT = 10

SUBSCRIBE_LINE = "👍 도움이 됐다면 구독해 두고 다음 편도 받아보세요"
PDF_LINE = "📄 '남자 피부 30일 루틴' PDF는 채널 프로필 링크에서 무료로 받을 수 있어요"

# Instagram-only lines (matched per line) -> dropped
IG_ONLY = [
    re.compile(r"태그"),                       # "친구 태그 🫵"
    re.compile(r"^저장"),                      # "저장해두고 …"
    re.compile(r"댓글에\s*'루틴'"),             # ManyChat comment -> DM
    re.compile(r"댓글로\s*💬"),                 # "너는 A? B? 댓글로 💬"
    re.compile(r"공유"),
]
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]")


def _clean(s):
    s = s.replace("“", "").replace("”", "").replace('"', "").replace("\n", " ")
    s = s.replace("<", "").replace(">", "")      # YouTube rejects < and > in title/description
    s = EMOJI.sub("", s)
    return re.sub(r"\s+", " ", s).strip()


def make_title(post):
    if post.get("yt_title"):
        t = _clean(post["yt_title"])
    else:
        cover = next((s for s in post.get("slides", []) if s.get("type") == "cover"), {})
        head, sub = _clean(cover.get("headline", "")), _clean(cover.get("sub", ""))
        t = f"{head} | {sub}" if head and sub else (head or sub or _clean(post.get("id", "")))
    return t if len(t) <= TITLE_MAX else t[: TITLE_MAX - 1].rstrip() + "…"


def _hashtags(caption):
    tags = re.findall(r"#[^\s#]+", caption)
    out = []
    for t in FIXED_FRONT_TAGS + tags:
        if t not in out:
            out.append(t)
    return out[:HASHTAG_LIMIT]


def make_description(caption):
    body = []
    for line in caption.splitlines():
        s = line.strip()
        if s.startswith("#"):
            continue                                # hashtag block rebuilt below
        if any(p.search(s) for p in IG_ONLY):
            continue
        body.append(line.replace("<", "").replace(">", ""))
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(body)).strip()
    tail = f"\n\n{SUBSCRIBE_LINE}\n{PDF_LINE}\n\n" + " ".join(_hashtags(caption))
    while len((text + tail).encode("utf-8")) > DESC_MAX_BYTES:
        text = text[: int(len(text) * 0.95)].rstrip() + "…"
    return text + tail


def make_tags(caption):
    tags, total = [], 0
    for t in [h.lstrip("#") for h in _hashtags(caption)] + ["뷰티와야수", "남자 피부", "꾸며라좀"]:
        if t.lower() == "shorts" or t in tags:
            continue
        if total + len(t) + 1 > TAGS_MAX_CHARS:
            break
        tags.append(t)
        total += len(t) + 1
    return tags


def build(item, post):
    cap = item.get("caption") or post.get("caption", "")
    return {
        "title": make_title(post),
        "description": make_description(cap),
        "tags": make_tags(cap),
        "category_id": CATEGORY_HOWTO_STYLE,
        "made_for_kids": False,
        # AI-made realistic photo on the cover -> disclose as altered/synthetic
        "synthetic_media": "AI로 생성" in cap,
    }


def load_posts(date):
    p = json.loads((ROOT / "posts" / date / "posts.json").read_text())
    p = p if isinstance(p, list) else p.get("posts", p)
    return {x["id"]: x for x in p}


def main():
    date, preview = sys.argv[1], "--print" in sys.argv
    qpath = ROOT / "queue.json"
    queue = json.loads(qpath.read_text())
    posts = load_posts(date)
    n = 0
    for item in queue:
        if item.get("date") != date or item.get("type") != "reel":
            continue
        post = posts.get(item["post_id"])
        if not post:
            print(f"[youtube] {item['post_id']}: posts.json에 없음, 건너뜀")
            continue
        yt = build(item, post)
        n += 1
        if preview:
            print(json.dumps(yt, ensure_ascii=False, indent=1))
        else:
            item["youtube"] = yt
    if not preview:
        qpath.write_text(json.dumps(queue, ensure_ascii=False, indent=1))
    print(f"[youtube] {date}: 릴스 {n}개 처리{' (미리보기)' if preview else ''}")


if __name__ == "__main__":
    main()

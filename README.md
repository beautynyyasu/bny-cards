# bny-cards

@beauty_n_yyasu(뷰티와야수) 인스타그램 카드 이미지 저장소 + 게시 대기열.

- `CONTENT_GUIDE.md` — 콘텐츠 기준
- `tools/render.py` — `python3 tools/render.py posts/<날짜>/posts.json posts/<날짜>` 로 카드 렌더링 (Noto Sans CJK KR, /usr/bin/google-chrome, playwright)
- `posts/<YYYY-MM-DD>/` — 날짜별 posts.json, 게시물 폴더(01.jpg~, caption.txt)
- `tools/make_reel.py` — `python3 tools/make_reel.py posts/<날짜>/posts.json <post_id>` 로 슬라이드 내용을 여러 컷(큰 글씨·숫자 강조·빠른 전환)으로 쪼갠 9:16 릴스(reel.mp4) 생성
- `tools/emoji.py` — 카드·릴스용 3D 일러스트(Fluent Emoji 3D, MIT). posts.json에 이모지 문자를 넣으면 자동 삽입. `python3 tools/emoji.py 🍺`로 그림 유무 확인
- `tools/gen_image.py` — `python3 tools/gen_image.py posts/<날짜>/posts.json`: slides의 `photo_prompt`로 AI 사진 생성(OpenAI, `OPENAI_API_KEY` 필요) → assets/에 저장하고 `photo` 채움
- `queue.json` — Make가 읽는 게시 대기열. 항목: date, slot(HH:MM, KST), post_id, status(ready/posted), type(carousel/reel), caption, images(raw URL 배열), video(reel일 때 mp4 raw URL)

이미지 공개 주소: `https://raw.githubusercontent.com/beautynyyasu/bny-cards/main/posts/<날짜>/<post_id>/NN.jpg`
- `tools/youtube_meta.py` — `python3 tools/youtube_meta.py <날짜>`: 그날 릴스 queue 항목에 유튜브 쇼츠용 `youtube`(title, description, tags, category_id, made_for_kids, synthetic_media) 추가. Make 유튜브 업로드가 사용. `--print`는 미리보기

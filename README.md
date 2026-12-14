# 사주 도장 (saju-dojang.pages.dev)

무료 사주풀이·만세력 사이트. 한 페이지(HTML 하나)로 동작한다.

- 원본 페이지: `C:\Users\psjlj\ai\saju\saju.html` → 고친 뒤 `src/index.html`로 복사
- 빌드: `python tools/build.py` → `dist/`(검색·공유 태그, 공유 이미지, robots, sitemap, 404)와 `dist.zip`
- 배포: `npx wrangler pages deploy dist --project-name=saju-dojang --branch=main`
- 설정: `site.json` (GoatCounter 코드, 구글·네이버 확인 태그)

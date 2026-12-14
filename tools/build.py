"""사주 도장 빌드: src/index.html에 검색·공유 태그와 통계를 넣어 dist/와 dist.zip을 만든다.

사용: python tools/build.py
원본 페이지는 C:\\Users\\psjlj\\ai\\saju\\saju.html 이며, 고친 뒤 src/index.html로 복사해서 빌드한다.
"""
import datetime, html, json, pathlib, re, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DIST = ROOT / 'src', ROOT / 'dist'
cfg = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))
URL = cfg['url'].rstrip('/')
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(s, quote=True)

FAVICON = ("data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect x='4' y='4' width='56' height='56' rx='10' fill='%23c8312b' transform='rotate(-4 32 32)'/%3E"
           "%3Ctext x='32' y='45' font-size='38' font-weight='900' text-anchor='middle' fill='white' font-family='serif'%3E命%3C/text%3E%3C/svg%3E")


def head_tags():
    t = [
        f'<meta name="description" content="{E(cfg["description"])}">',
        f'<meta name="theme-color" content="{cfg["theme_color"]}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:title" content="{E(cfg["title"])}">',
        f'<meta property="og:description" content="{E(cfg["description"])}">',
        f'<meta property="og:url" content="{URL}/">',
        f'<meta property="og:image" content="{URL}/og.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:locale" content="ko_KR">',
        '<meta property="og:site_name" content="사주 도장">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<link rel="canonical" href="{URL}/">',
        f'<link rel="icon" href="{FAVICON}">',
    ]
    if cfg.get('google_verification'):
        t.append(f'<meta name="google-site-verification" content="{E(cfg["google_verification"])}">')
    if cfg.get('naver_verification'):
        t.append(f'<meta name="naver-site-verification" content="{E(cfg["naver_verification"])}">')
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "사주 도장", "url": URL + "/",
          "description": cfg['description'], "applicationCategory": "LifestyleApplication", "inLanguage": "ko",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}
    t.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>')
    return '\n'.join(t)


def goat():
    c = cfg.get('goatcounter')
    return f'<script data-goatcounter="https://{c}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>' if c else ''


def build_index():
    s = (SRC / 'index.html').read_text(encoding='utf-8')
    s = re.sub(r'<title>.*?</title>', f'<title>{E(cfg["title"])}</title>', s, count=1)
    s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
    s = s.replace('</title>', '</title>\n' + head_tags(), 1)
    if goat():
        s = s.replace('</body>', goat() + '\n</body>', 1)
    assert s.count('property="og:image"') == 1
    return s


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def og_image():
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), '#16151a')
    d = ImageDraw.Draw(im)
    serif = 'C:/Windows/Fonts/NotoSerifKR-VF.ttf'
    sans = 'C:/Windows/Fonts/NotoSansKR-VF.ttf'
    # 도장
    seal = Image.new('RGBA', (150, 150), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.rounded_rectangle((10, 10, 140, 140), 16, fill='#c8312b')
    f = font(serif, 92, 900)
    sd.text((75, 78), '命', font=f, fill='white', anchor='mm')
    seal = seal.rotate(4, resample=Image.BICUBIC, expand=False)
    im.paste(seal, (70, 70), seal)
    d.text((250, 112), '사주 도장', font=font(serif, 56, 900), fill='#f1eff3', anchor='lm')
    d.text((250, 170), '무료 사주풀이 · 만세력', font=font(sans, 30, 500), fill='#a7a2ad', anchor='lm')
    d.text((80, 300), '타고난 여덟 글자로 보는', font=font(serif, 60, 900), fill='#f1eff3', anchor='lm')
    d.text((80, 385), '성격 · 재물 · 연애 · 신년운세', font=font(serif, 60, 900), fill='#ff8a7a', anchor='lm')
    # 칩
    x = 80
    fc = font(sans, 28, 600)
    for chip in ['오늘의 운세', '2027 신년운세', '궁합', '신살·대운', '좋은 날 고르기']:
        w = d.textlength(chip, font=fc) + 44
        d.rounded_rectangle((x, 480, x + w, 534), 27, outline='#4a4750', width=2)
        d.text((x + w / 2, 507), chip, font=fc, fill='#f1eff3', anchor='mm')
        x += w + 14
    # 오방색 띠
    for i, c in enumerate(['#1f6fb2', '#d23a2c', '#d9a21b', '#a9a397', '#2a2730']):
        d.rectangle((i * W / 5, H - 14, (i + 1) * W / 5, H), fill=c)
    return im


NOT_FOUND = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>페이지를 찾을 수 없어요 - 사주 도장</title><meta name="robots" content="noindex"><link rel="icon" href="{FAVICON}">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#16151a;color:#f1eff3;font:17px/1.6 "Apple SD Gothic Neo","Malgun Gothic",sans-serif;text-align:center;padding:24px}}
.s{{width:72px;height:72px;margin:0 auto 18px;background:#c8312b;color:#fff;border-radius:10px;display:grid;place-items:center;font:900 42px serif;transform:rotate(-4deg)}}
a{{display:inline-block;margin-top:16px;background:#c8312b;color:#fff;text-decoration:none;padding:12px 22px;border-radius:10px;font-weight:600}}</style></head>
<body><div><div class="s">命</div><h1 style="margin:0 0 6px;font-size:26px">페이지를 찾을 수 없어요</h1><p style="margin:0;color:#a7a2ad">주소가 바뀌었거나 없는 페이지예요.</p><a href="/">사주 보러 가기</a></div>{goat()}</body></html>
'''


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    (DIST / 'index.html').write_text(build_index(), encoding='utf-8')
    (DIST / '404.html').write_text(NOT_FOUND, encoding='utf-8')
    (DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n', encoding='utf-8')
    (DIST / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{URL}/</loc><lastmod>{TODAY}</lastmod><priority>1.0</priority></url>\n</urlset>\n', encoding='utf-8')
    og_image().save(DIST / 'og.png', optimize=True)
    with zipfile.ZipFile(ROOT / 'dist.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(DIST.rglob('*')):
            if p.is_file():
                z.write(p, p.relative_to(DIST).as_posix())
    print('built', [p.name for p in DIST.iterdir()])


if __name__ == '__main__':
    main()

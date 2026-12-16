from pathlib import Path
import html, json, re

root = Path(__file__).parent
films = json.loads((root / 'data.json').read_text(encoding='utf-8'))
specs = root.parent / '島嶼時光'
out = root / 'docs'
out.mkdir(exist_ok=True)
for film in films:
    paths = list(specs.glob(film['id'] + '_*_製作規格.md'))
    assert len(paths) == 1, paths
    lines = paths[0].read_text(encoding='utf-8').splitlines()
    parts = []
    for line in lines:
        line = line.strip()
        if not line or line == '---':
            continue
        match = re.match(r'^(#{1,4})\s+(.+)$', line)
        if match:
            level = len(match.group(1))
            title = match.group(2)
            parts.append(f'<h{level}>{html.escape(title)}</h{level}>')
            shot = re.match(r'^(\d{2})\s', title) if level == 3 else None
            if shot and 1 <= int(shot.group(1)) <= 10:
                image = film['shots'][int(shot.group(1)) - 1]['image']
                parts.append(f'<img class="doc-shot" src="../{html.escape(image)}" alt="{html.escape(film["zh"])} 分鏡 {shot.group(1)}" loading="lazy">')
        else:
            line = html.escape(line)
            line = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
            parts.append('<p>' + line + '</p>')
    title = html.escape(film['zh'])
    page = f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}｜製作資料</title><link rel="stylesheet" href="../style.css"><link rel="stylesheet" href="../doc.css"></head><body><header class="docnav"><a href="../film.html?id={film['id']}">← 返回作品</a><a href="../">島嶼時光</a></header><main class="doc-content"><p class="overline">BEHIND THE SCENES · {film['id']}</p>{''.join(parts)}<a class="button primary" href="../film.html?id={film['id']}">← 返回作品介紹</a></main></body></html>'''
    (out / (film['id'] + '.html')).write_text(page, encoding='utf-8')

film_js = root / 'film.js'
code = film_js.read_text(encoding='utf-8')
marker = '<nav class="neighbors shell" aria-label="作品導覽">'
insert = '''<section class="craft shell"><div><p class="overline">BEHIND THE SCENES</p><h2>故事之外，<br>還有創作的軌跡。</h2><p>閱讀中英文劇情、分鏡字幕與圖像，還有圖像與影片生成提示詞，走進作品的製作過程。</p><a class="button primary" href="docs/'+safe(f.id)+'.html">閱讀製作資料 ↗</a></div><img src="'+safe(f.shots[5].image)+'" alt="'+safe(f.zh)+'分鏡畫面" loading="lazy"></section>'''
if 'class="craft shell"' not in code:
    assert marker in code
    film_js.write_text(code.replace(marker, insert + marker), encoding='utf-8')
film_html = root / 'film.html'
page = film_html.read_text(encoding='utf-8')
if 'doc.css' not in page:
    film_html.write_text(page.replace('<link rel="stylesheet" href="style.css">', '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="doc.css">'), encoding='utf-8')

#!/usr/bin/env python3
"""Idempotent: add a 'related posts' block (3 internal links) before the author card.
Targets are authored (non-linkedin-archive) posts, the pages meant to rank.
Never touches titles. Re-run safe: the block is replaced between markers."""
from pathlib import Path
import re, html
R = Path(__file__).resolve().parent
S, E = '<!-- related:start -->', '<!-- related:end -->'
STOP = set('a an the and or of to in for with on at by from is are was how what why when who do does you your my i we it this that את של על עם או גם כי זה זו הוא היא'.split())

def info(f):
    s = f.read_text(encoding='utf-8')
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = html.unescape(re.sub(r'\s*\|.*$', '', t[1])).strip() if t else f.parent.name
    return s, title

def toks(txt):
    return {w for w in re.findall(r'[\w\u05d0-\u05ea]+', txt.lower()) if w not in STOP and len(w) > 2}

def lang_of(s):
    m = re.search(r'<html[^>]*lang="([a-zA-Z-]+)"', s)
    return m[1].lower()[:2] if m else 'en'

def pool(prefix):
    out = []
    for f in sorted((R / prefix).glob('*/index.html')):
        s, title = info(f)
        auth = 0 if f.parent.name.startswith('linkedin-') else 1
        out.append((f.parent.name, title, toks(title + ' ' + f.parent.name.replace('-', ' ')), lang_of(s), auth))
    return out

def block(items, en):
    head = 'Related guides' if en else 'פוסטים קשורים'
    lis = ''.join(f'<li><a href="{u}">{html.escape(t)}</a></li>' for u, t in items)
    return f'{S}<section class="related-posts"><h2>{head}</h2><ul>{lis}</ul></section>{E}'

def run(prefix, urlbase, en):
    P = pool(prefix)
    done = 0
    for f in sorted((R / prefix).glob('*/index.html')):
        slug = f.parent.name
        s, title = info(f)
        mine = toks(title + ' ' + slug.replace('-', ' '))
        pl = lang_of(s)
        scored = sorted(((len(mine & tk), au, n, t) for n, t, tk, lg, au in P if n != slug and lg == pl), key=lambda x: (-x[0], -x[1], x[2]))
        pick = [(f'{urlbase}{n}/', t) for sc, au, n, t in scored[:3] if sc >= 1]
        page_en = pl == 'en'
        if len(pick) < 2:
            if S in s:
                s2 = re.sub(re.escape(S) + '.*?' + re.escape(E), '', s, flags=re.S)
                f.write_text(s2, encoding='utf-8'); done += 1
            continue
        b = block(pick, page_en)
        if S in s:
            s2 = re.sub(re.escape(S) + '.*?' + re.escape(E), lambda m: b, s, flags=re.S)
        elif '<aside class="author-card"' in s:
            s2 = s.replace('<aside class="author-card"', b + '<aside class="author-card"', 1)
        elif '</main>' in s:
            s2 = s.replace('</main>', b + '</main>', 1)
        else:
            continue
        if s2 != s:
            f.write_text(s2, encoding='utf-8'); done += 1
    return done

if __name__ == '__main__':
    print('related blocks written: he/archive', run('posts', '/posts/', False), 'en', run('en/posts', '/en/posts/', True))

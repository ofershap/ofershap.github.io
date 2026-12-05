import re, sys
from pathlib import Path
R = Path(__file__).resolve().parent
bad = 0; n = 0
for f in list(R.glob('posts/*/index.html')) + list(R.glob('en/posts/*/index.html')):
    s = f.read_text(encoding='utf-8')
    if '<!-- related:start -->' not in s: continue
    n += 1
    blk = re.search(r'<!-- related:start -->(.*?)<!-- related:end -->', s, re.S)[1]
    links = re.findall(r'href="([^"]+)"', blk)
    assert 2 <= len(links) <= 3, f.name
    for l in links:
        assert (R / l.strip('/') / 'index.html').exists(), (f.name, l)
        assert f.parent.name not in l, f.name
print('related ok', n)

#!/usr/bin/env python3
"""Rule 7: split <p> blocks over 90 words at a sentence boundary near the middle. Idempotent, text unchanged."""
import re, sys
from pathlib import Path
R = Path(__file__).parent
LIM = 90
def words(t): return len(re.findall(r'\S+', re.sub(r'<[^>]+>', ' ', t)))
def split_p(m):
    attrs, inner = m.group(1), m.group(2)
    if words(inner) <= LIM or '<p' in inner: return m.group(0)
    # sentence boundaries outside tags
    cuts = [x.end() for x in re.finditer(r'[.!?](?:</\w+>)*\s+(?=[A-Z\u0590-\u05FF"“(])', inner)]
    if not cuts: return m.group(0)
    parts, start = [], 0
    while True:
        rest = inner[start:]
        if words(rest) <= LIM: parts.append(rest); break
        # choose last cut keeping the chunk <= LIM words, else first cut
        best = None
        for c in cuts:
            if c <= start: continue
            if words(inner[start:c]) <= LIM: best = c
            else:
                if best is None: best = c
                break
        if best is None or best >= len(inner): parts.append(rest); break
        parts.append(inner[start:best].strip()); start = best
    if len(parts) < 2: return m.group(0)
    return ''.join(f'<p{attrs}>{p.strip()}</p>' for p in parts)
n = 0
for f in list(R.glob('posts/*/index.html')) + list(R.glob('en/posts/*/index.html')):
    if f.parent.name.startswith('linkedin-'): continue  # archived posts stay verbatim
    s = f.read_text(encoding='utf-8')
    body_i = s.find('<h1')
    if body_i < 0: continue
    head, body = s[:body_i], s[body_i:]
    b2 = re.sub(r'<p((?:\s[^>]*)?)>(.*?)</p>', split_p, body, flags=re.S)
    if b2 != body:
        f.write_text(head + b2, encoding='utf-8'); n += 1
print('split paragraphs in', n, 'files')

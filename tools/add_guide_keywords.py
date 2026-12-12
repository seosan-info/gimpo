#!/usr/bin/env python3
"""guide/ 정적 페이지에 검색 키워드(meta keywords)를 넣는다.

tools/gen_guide.py 를 다시 돌리면 keywords 가 빠지므로, 생성 뒤에 한 번 실행한다.
    python3 tools/add_guide_keywords.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = [
    '김포', '김포시', '김포 생활정보', '김포한강신도시', '김포골드라인',
    '구래동', '장기동', '운양동', '사우동', '풍무동', '걸포동', '통진', '양촌', '고촌',
    '김포 야간병원', '김포 소아과', '김포 약국', '김포 마트 휴무일', '김포 시내버스',
    '김포 버스 시간표', '김포 축제', '김포 키즈카페', '김포 나들이',
]
STOP = {'생활정보', '전체', '목록', '총정리', '한눈에', '김포시', '김포', '—', '|', '·', '(', ')', '곳', '건', '개',
        '여는', '하는', '보기', '정리', '찾기', '모음', '정보', '안내', '이번', '주말', '무료', '실내'}


def page_tokens(html: str) -> list[str]:
    m = re.search(r'<title>(.*?)</title>', html, re.S)
    h = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    toks: list[str] = []
    for src in (m.group(1) if m else '', h.group(1) if h else ''):
        src = re.sub(r'<[^>]+>', ' ', src)
        src = re.sub(r'[0-9,]+', ' ', src)
        for t in re.split(r'[^가-힣A-Za-z0-9]+', src):
            t = t.strip()
            if len(t) < 2 or t in STOP or t in toks:
                continue
            if t.endswith(('는', '한', '된', '인', '할')):
                continue
            toks.append(t)
    return toks[:10]


def main() -> None:
    n = 0
    for p in sorted(ROOT.glob('guide/**/index.html')) + [ROOT / 'guide/index.html']:
        if not p.is_file():
            continue
        html = p.read_text(encoding='utf-8')
        if 'name="keywords"' in html:
            continue
        kws = []
        for t in page_tokens(html) + BASE:
            if t not in kws:
                kws.append(t)
        meta = f'<meta name="keywords" content="{", ".join(kws[:26])}">'
        m = re.search(r'<meta name="description"[^>]*>', html)
        if m:
            html = html[:m.end()] + '\n' + meta + html[m.end():]
        elif '<head>' in html:
            html = html.replace('<head>', '<head>\n' + meta, 1)
        else:
            continue
        p.write_text(html, encoding='utf-8')
        n += 1
    print('keywords added', n)


if __name__ == '__main__':
    main()

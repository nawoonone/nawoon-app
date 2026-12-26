# -*- coding: utf-8 -*-
"""나운명리 무료 PWA(nawoon-app) 자동 검수 — GitHub Actions `pwa-guard` 에서 실행.

1) 보존 가드: v3 엔진(nawoon-v3-engine)·탭바·하단 CTA·입력폼·결과 영역 존재, 파일 크기 비정상 축소 방지.
2) sw.js 캐시 해시: CACHE_NAME == 'nawoon-pwa-' + sha256(index.html + manifest.webmanifest)[:10].
3) 개인정보 0건: 전화번호·계좌번호·실명(대표명 포함) 패턴.
로컬에서도 `python tools/pwa_guard.py` 로 그대로 실행한다.
"""
import hashlib
import pathlib as P
import re
import sys

e = []
idx = P.Path('index.html')
sw = P.Path('sw.js')
if not idx.exists():
    e.append('index.html 없음')
if not sw.exists():
    e.append('sw.js 없음')
if not P.Path('manifest.webmanifest').exists():
    e.append('manifest.webmanifest 없음')

html = idx.read_text(encoding='utf-8') if idx.exists() else ''

for k in ['id="nawoon-v3-engine"', 'id="sajuResult"', 'id="birthForm"', 'class="tabpanel"', 'tabbtn',
          'nawoon-sticky-cta', 'nawoon-cta-on', 'nawoon-cta-hidden', 'data-tab="saju"', 'data-tab="today"',
          'data-tab="zodiac"', 'data-tab="consult"', 'manifest.webmanifest']:
    if k not in html:
        e.append('index.html 필수 요소 누락: ' + k)
if idx.exists() and idx.stat().st_size < 250000:
    e.append('index.html 크기 비정상 축소: %d bytes — 섹션 삭제 의심' % idx.stat().st_size)

if sw.exists() and P.Path('manifest.webmanifest').exists() and idx.exists():
    want = 'nawoon-pwa-' + hashlib.sha256(idx.read_bytes() + P.Path('manifest.webmanifest').read_bytes()).hexdigest()[:10]
    m = re.search(r"const CACHE_NAME = '([^']*)';", sw.read_text(encoding='utf-8'))
    if not m:
        e.append('sw.js 에서 CACHE_NAME 을 찾지 못했습니다')
    elif m.group(1) != want:
        e.append('sw.js CACHE_NAME 불일치: 현재 %s / 기대 %s (index.html 변경 시 해시 갱신 필수)' % (m.group(1), want))

PH = re.compile(r'(?<![\w@])01[016789][-.\s]\d{3,4}[-.\s]\d{4}(?!\w)')
AC = re.compile(r'\b\d{4}-\d{2}-\d{6}\b')
NM = re.compile(r'김순자|김종섭|대표\s*김\s?[가-힣]{1,2}')
for rx, w in ((PH, '전화번호'), (AC, '계좌번호'), (NM, '실명')):
    for hit in rx.finditer(html):
        ln = html.count('\n', 0, hit.start()) + 1
        e.append('index.html %d행: %s 패턴 %r' % (ln, w, hit.group(0)))

if e:
    print('FAIL')
    print('\n'.join(' - ' + x for x in e))
    sys.exit(1)
print('OK: PWA 보존 + sw 해시 + 개인정보 가드 통과 (index.html %d bytes)' % idx.stat().st_size)

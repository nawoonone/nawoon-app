# 나운명리 무료 PWA(nawoon-app) — 작업 공통 규칙 (Claude · 똑똑이 Muse · 피클)

- 저장소: `nawoonone/nawoon-app` · 배포: https://nawoonone.github.io/nawoon-app/ (GitHub Pages)
- 파일: `index.html`(전체 앱 1장), `sw.js`(서비스워커), `manifest.webmanifest`, 아이콘 PNG

## 0. 작업 전 필수

```bash
git pull origin main    # 반드시! 낡은 사본 덮어쓰기 금지
git log --oneline -5
```

- 수정은 **최소 diff**로. 전체 재작성·다른 사본 복사 금지.
- **`index.html`을 바꾸면 `sw.js`의 `CACHE_NAME` 해시를 반드시 갱신**한다.
  `CACHE_NAME = 'nawoon-pwa-' + sha256(index.html 바이트 + manifest.webmanifest 바이트).hexdigest()[:10]`
  (예: `nawoon-pwa-5d6f23ad7f`). 해시가 그대로면 폰에 옛 화면이 캐시로 남는다.

## 1. 보존 필수

- `id="nawoon-v3-engine"` 스크립트(엔진 v3: 60갑자 물상·신살 47종·4주 12운성·개운/비방/풍수 처방전)
- 하단 탭바(`.fx .tabbtn`: 내 사주 풀이 · 오늘의 운세 · 2027 12띠 · 상담·안내), 사주 입력 폼(`#birthForm`), 결과(`#sajuResult`)
- 하단 CTA(`#nawoon-sticky-cta`, `.nawoon-sticky-cta`) — 슬림 46px · 본문 열람 중 자동 숨김(`body.nawoon-cta-hidden`) · `main` padding-bottom 176px
- 바이럴 공유 카드·❤️ 복 받아가기, 크몽 배지/링크, 오늘의 운세·바이오리듬·띠별 2027

## 2. 개인정보 비노출

- `index.html`에 **전화번호·계좌번호·실명(대표명 포함)** 0건. (입력값은 기기 localStorage에만 저장, 서버 전송 없음)
- 공개 URL만 사용: `https://nawoonone.github.io/nawoon-app/`, 카카오 채널 `nawoon`, 크몽 링크.

## 3. 시각 QA 기준

- 55세 이상 모바일 우선 — 큰 글씨(본문 17~18px 이상), 큰 터치 영역(≥ 44px).
- **모든 탭·카드 텍스트 대비 ≥ 4.5:1** (큰 글씨 3:1). 옅은 회색 글씨(`#9fb0cf` 등)를 밝은 카드 위에 쓰지 않는다(예: `.dw .de li`, `.dz`/`.dx` 안의 `.bd`, `.dx .ez.fa`).
- **실화면 2해상도**: 폰 `390×844` · Galaxy Z Fold5 펼침 `768×900`(또는 `884×1104`).
- 하단 CTA·탭바가 본문을 가리지 않을 것(가림 0건): 본문 열람 중 자동 숨김 유지, 페이지 끝 padding-bottom 확보.

## 4. 공통 고지 문구 (개인정보 0건)

> 나운명리 · 사주 풀이와 오늘의 운세는 29년 실전 사례와 AI가 정리한 참고·재미 콘텐츠이며, 확정된 미래나 결과를 보장하지 않습니다. 중요한 결정은 본인의 판단과 전문가 상담을 함께 하세요.

## 5. 자동 검수

- `.github/workflows/pwa-guard.yml`이 push/PR(main)마다 v3 엔진·`sw.js` 해시·개인정보 패턴을 검사한다. 실패하면 배포하지 않는다.

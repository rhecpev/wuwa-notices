# WuwaGoods 사용 가이드 · 변경점

명조(Wuthering Waves) 굿즈 수집 앱 **WuwaGoods**의 사용 가이드와 버전별 변경점이에요.

- 사이트: https://wuwa-notices.vercel.app (한국어 · English · 日本語 · 简体中文)
- 변경점: [CHANGELOG.md](CHANGELOG.md)

앱의 마이페이지 → 앱 정보 → **사용 가이드**를 누르면 앱에서 고른 언어의 가이드가 열려요.

> 팬이 만든 비영리 비공식 앱이에요. 게임 이름·캐릭터·이미지 등 게임 관련 권리는 Kuro Games에 있어요.

## 고치는 법

| 바꿀 것 | 고칠 파일 |
|---|---|
| 가이드 글 | `guide/{ko,en,ja,zh}.md` |
| 스크린샷 | `img/{ko,en,ja,zh}/이름.webp` (가이드에는 `![설명](이름)` 으로) |
| 변경점 | 앱 저장소에서 `python scripts/export_changelog.py` → `changelog.json` |
| 모양 | `style.css` |

고친 뒤 `python build.py`(파이썬만 있으면 됨)로 HTML·CHANGELOG.md 를 다시 만들고 커밋·푸시하면 Vercel 이 다시 배포해요.

만들어지는 파일: `index.html`(언어 자동 이동), `{lang}/index.html`(가이드), `{lang}/changelog.html`(변경점), `CHANGELOG.md`.

방문 통계는 Vercel Web Analytics 로 모아요(쿠키 없음, 프로젝트 설정의 Analytics 에서 확인).

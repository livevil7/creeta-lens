# /cs 가 묶음 폴더 안 레포까지 동기화하게 하기 — 완료

**완료일**: 2026-12-04
**판**: v3.57.1 (master `4198180`, 태그 `v3.57.1`, [GitHub 릴리스](https://github.com/livevil7/creeta-lens/releases/tag/v3.57.1))

## 요약

Git 폴더를 묶음(snapholo · Game · Returns …)으로 정리한 뒤 `/cs` 가 루트 바로 아래 1단계만 봐서 ROG 작업 폴더 레포 46개 중 3개만 동기화하고 있었다. 작업 루트는 묶음 폴더 안 최대 3단계까지 찾고, 레포 안 · 홈 깊은 곳 · 링크 밖은 건드리지 않게 고쳐 배포했다.

## 주요 결정 사항

- 작업 루트(기본 루트 · `GIT_ROOTS` 각 항목)는 깊이 3, 레포를 만나면 멈춤 — 레포 안에 받아 둔 남의 레포(Tools 안 5개 등)는 대상 아님
- 홈 · 플러그인 마켓 폴더 · 워크트리 루트는 1단계 유지, 상위 폴더를 루트로 줘도 홈에 닿으면 1단계
- 홈 판정은 경로 글자가 아니라 device:inode — ROG 실측에서 `GIT_ROOTS` 의 `C:/Users/user` 와 `$HOME` 의 `/c/Users/user` 가 달라 홈을 3단계까지 훑던 결함(백업 폴더 레포 12개가 대상에 들어감)을 배포 전에 잡음
- node_modules · 숨김 · 묶음 안 링크 · `.git` 파일 폴더(워크트리 · 서브모듈)는 담지도 따라가지도 않음 · 중복 제거는 `stat -L`
- Codex 교차 리뷰 5회 모두 FAIL — 지적 대부분 반영, 「루트 바로 아래 링크를 따라간다」는 코드 · Windows 연결점 실측으로 반박, 「다른 이름의 레포 링크에 정책이 링크 이름으로 적용」은 원래 코드에도 있던 경우라 알려진 한계로 둠
- 5회 소진 후 대표 결정: 「2번 고치고 배포 (추천)」 · 배포 지시 원문 「ㅇㅇ 리뷰 끝나면 배포까지 해」

## 변경 파일

- `scripts/git-sync-all.sh` — 레포 찾기(`_scan_repos` · `_dir_id`) · 중복 제거 `stat -L`
- `tests/test_git_sync.sh` — S15(묶음 폴더) · S16(다른 표기의 홈 루트) · S17(워크트리 루트) · S18(링크, 링크를 못 만드는 환경은 SKIP) · S19(상위 폴더 루트)
- `skills/cs/SKILL.md` — Workspace roots 절에 묶음 폴더 규칙
- 판 올리기 3.57.1 (`scripts/bump-version.sh` 대상 13곳 · `CHANGELOG.md` · `CLAUDE.md`)
- 합계: 17 files changed, 341 insertions(+), 36 deletions(-) (`5d72bef..4198180`)

## 테스트 & 검증

- `bash tests/test_git_sync.sh` — 122/122 PASS (S18 은 Windows 권한상 SKIP)
- ROG 받기 전용 실측(`git-sync-all.sh pull --json`) — 대상 71개(작업 폴더 46 + 마켓 25) · 71/71 성공 · 홈 깊은 경로 0건
- 완료 조건 원장 met 2/2 (G1 시험 · G2 ROG 71)

## 추가 사항

- OMEN · 맥북에어는 실측하지 않음 — 각 PC 가 Lens 3.57.1 을 받은 뒤 `/cs` 의 「대상: N repos」로 확인
- S18(링크) 시험은 링크를 만들 수 있는 환경(macOS · Linux)에서만 돈다
- 알려진 한계: 루트 바로 아래 다른 이름의 레포 링크는 그 링크 이름으로 정책 조회
- 실측 중 hellomarket 두 레포(Hellomarket-doc · hellomarket-web-react)가 fast-forward 로 1커밋씩 받아짐(올린 것 없음)

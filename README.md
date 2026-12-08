# canvas-sync

로컬 파일과 AI Canvas 노드(파이썬 스크립트, 샌드박스 탭, 프롬프트)의 텍스트를 맞추는 Claude Code 스킬.
파일 내용은 로컬 파이썬 스크립트(`canvas_sync.py`)가 캔버스와 직접 주고받고, Claude 는 결과 몇 줄만 본다.

## 왜 쓰나

- **토큰 절약**: MCP 도구로 직접 동기화하면 Claude 가 파일을 읽고, 같은 내용을 도구 인자에 다시 써서 비용이 많이 든다. 이 스킬을 쓰면 파일 크기와 상관없이 동기화할 수 있다.
- **정확함**: Claude 가 긴 코드를 옮겨 쓰면 틀릴 수 있다. 이 스킬은 파일을 그대로 올리거나 받고, 끝나면 캔버스와 다시 비교해 확인한다.
- **언제 이득인가**: 세션마다 처음 한 번 스킬을 불러오는 데 약 2k 토큰이 든다. 따라서, 주고받을 내용이 총 약 3~4KB(코드 약 100줄)를 넘으면 스킬이 싸다(추정치).
- **직접 사용**: 사용자가 터미널에서 스크립트를 직접 실행해 현황을 보거나 반영할 수도 있다. 이때는 토큰이 하나도 안 든다.

## 설치·설정

0. 사용할 프로젝트 루트 폴더를 정한다. 새로 만들어도 되고, 이미 사용 중인 프로젝트 폴더를 선택해도 된다. 이하 이를 `<프로젝트 루트>`라고 한다.
1. 3개 파일(`SKILL.md`, `README.md`, `canvas_sync.py`)을 다음 경로에 넣는다:
   - 특정 프로젝트에서 사용: `<프로젝트 루트>/.claude/skills/canvas-sync/`
   - 모든 프로젝트에서 사용: `~/.claude/skills/canvas-sync/`
2. Claude Code 에 `/canvas-sync` 가 인식되는지 본다.
3. Claude Code 에 canvas MCP 를 연결한다.
4. `/canvas-sync`를 입력하거나 "캔버스 동기화 설정해줘"라고 한다.
   - 클로드가 캔버스와 노드 등을 자동으로 찾아 매핑한다. 애매한 부분이 있으면 질문하니, 질문에 잘 답변한다.
5. (선택사항) 설정 파일을 직접 만들거나 고치려면 `canvas_sync.py` 맨 위 주석의 "설정 파일" 부분(형식, 노드별 속성)을 본다.

## 사용 예시

- "캔버스에 반영해줘": 다른 항목을 보여 주고, 바뀐 것만 반영한 뒤 검증한다.
- "로컬이랑 캔버스 다른 거 있어?": 비교만 한다.
- "캔버스에서 바뀐 거 가져와줘": 차이를 보여 주고, 확인을 받은 뒤 로컬 파일을 캔버스 내용으로 덮어쓴다.
- "파일 정리해줘": 캔버스 구조와 노드마다 첫 줄을 보고 폴더 구성을 제안한다. 승인하면 파일을 옮기고, 필요하면 노드 제목도 바꾼다.
- "캔버스에 노드 추가했어, 동기화 설정에 넣어줘": 설정에 추가하고 파일로 받는다.

## 주의

- `push` 하면 캔버스 내용이 로컬 내용으로 바뀐다. 누가 캔버스에서 직접 고쳤을 수 있으면 `diff` 를 먼저 본다.
- 캔버스 화면을 연 채 반영했거나 제목을 바꿨으면 새로고침한다. 안 그러면 옛 내용이 다시 저장될 수도 있다.
- `canvas_sync.py` 를 실행하려면 **파이썬 3.8 이상**이 필요하다.

## (선택사항) 직접 실행

```bash
# 캔버스 찾기·처음 설정
py <canvas_sync.py 경로>                            # 명령 없이: 설정이 있으면 diff, 없으면 폴더 이름으로 프로젝트 검색
py <canvas_sync.py 경로> projects [검색어]          # 프로젝트 목록 (검색 결과가 5개 이하면 캔버스 id 도. 0개면 "01.skill-test" ≈ "skill test" 처럼 비슷한 이름)
py <canvas_sync.py 경로> canvases <프로젝트 id>     # 프로젝트의 캔버스 id 목록
py <canvas_sync.py 경로> init <캔버스 id>           # 로컬 파일이 있을 때: 노드와 파일을 짝지어 설정 초안을 만든다
py <canvas_sync.py 경로> init <캔버스 id> --pull --dry-run   # 빈 폴더: 만들 파일과 바뀔 캔버스 제목만 미리 본다
py <canvas_sync.py 경로> init <캔버스 id> --pull    # 빈 폴더: 캔버스 텍스트를 파일로 받고 설정까지 만든다 (--keep-names: 캔버스 제목 유지)
py <canvas_sync.py 경로> doctor                     # 연결·설정·파일 점검

# 평소
py <canvas_sync.py 경로> diff                       # 다른 것만 보기 (같은 것은 개수만, --all 이면 전부)
py <canvas_sync.py 경로> push                       # 로컬 -> 캔버스: 다른 것만 반영
py <canvas_sync.py 경로> pull                       # 캔버스 -> 로컬: 로컬에 없는 파일만 만든다
py <canvas_sync.py 경로> pull --force               # 내용이 다른 로컬 파일도 덮어쓴다 (diff 먼저 확인)

# 노드 보기·정리
py <canvas_sync.py 경로> nodes [--tree] [--preview] # 노드 목록 (--tree: Page/Tabs 구조와 엣지, --preview: 텍스트 첫 줄 40자. 설정 칸 n/a = 동기화 대상 아님)
py <canvas_sync.py 경로> move <노드 id|제목> <새 위치> [<노드 id|제목> <새 위치> ...]   # 로컬 파일을 옮기고 설정 경로를 고친다 (캔버스는 그대로)
py <canvas_sync.py 경로> rename <노드 id|제목> <새 제목>  # 캔버스 노드 제목과 설정을 함께 바꾼다 (로컬 파일은 그대로)
```

- **<프로젝트 루트>**에서 터미널을 열어 실행한다.
- `py` 명령어가 안 되는 맥·리눅스에서는 `python3` (또는 `python`)을 쓴다.
- `<canvas_sync.py 경로>` 는 설치 위치에 따라 다르다.
  - 특정 프로젝트: `.claude/skills/canvas-sync/canvas_sync.py`
  - 모든 프로젝트: `"$HOME/.claude/skills/canvas-sync/canvas_sync.py"` (PowerShell 에서는 `~` 가 펼쳐지지 않아 `$HOME` 을 쓴다)
- `init --pull` 이 만드는 파일: `<이름>.py`, `<이름>/body.html·style.css·script.js·head.html`, `<이름>.prompt.md`.

"""canvas_sync — 로컬 파일과 AI Canvas 노드 텍스트를 맞춘다.

명령 (프로젝트 루트에서 실행):
  (명령 없음)                설정이 있으면 diff. 없으면 폴더 이름으로 projects 검색 (첫 설정의 1단계)
  doctor                    연결·설정·노드·파일을 점검한다
  diff [--all]               로컬과 캔버스가 다른 항목을 보여 준다 (변경 안 함). same 은 개수만, --all 이면 줄마다
  push                       로컬 -> 캔버스: 다른 항목만 캔버스에 반영하고 다시 읽어 확인한다
  pull [--force]             캔버스 -> 로컬: 로컬 파일이 없는 항목(nofile)을 캔버스 내용으로 만든다.
                             --force 면 내용이 다른 항목(update)도 덮어쓴다. 캔버스는 읽기만 한다.
  nodes [캔버스 id] [--tree] [--preview]
                             텍스트 속성이 있는 노드 목록 (id 를 생략하면 설정의 캔버스).
                             --tree 면 모든 노드를 Page/Tabs 소속대로 들여 쓰고 엣지도 보여 준다 (값은 출력 안 함).
                             --preview 면 텍스트 속성마다 비어 있지 않은 첫 줄을 40자까지 덧붙인다
  projects [검색어]          프로젝트 목록 (id, 권한, 캔버스 수, 이름). 검색어로 찾은 프로젝트가 5개 이하면
                             각 프로젝트의 캔버스 id 도 함께 보여 준다 (설정 파일 없이도 된다).
                             검색 결과가 0개면 공백·-·_·. 와 앞 번호("01.")를 무시하고 비슷한 이름을 찾는다
  canvases <프로젝트 id>     프로젝트의 캔버스 목록 (id, 이름)
  init <캔버스 id> [서버]    노드 제목과 파일 이름을 맞춰 설정 초안을 만든다
  init <캔버스 id> [서버] --pull [--keep-names] [--dry-run]
                             빈 프로젝트용: 노드 텍스트를 아래 규칙의 파일로 받고, 그 짝으로 설정을 만든다.
                             제목을 파일 이름으로 못 쓴 노드는 캔버스 제목을 새 파일 이름으로 바꾼다
                             (--keep-names 면 캔버스 제목은 그대로 둔다).
                             --dry-run 이면 만들 파일(plan)과 바꿀 캔버스 제목(rename)만 보여 주고 아무것도 안 바꾼다
  move <노드 id> <새 위치> [<노드 id> <새 위치> ...]
                             노드의 로컬 파일을 옮기고 설정 경로를 고친다 (캔버스에 연결 안 함). 여러 쌍을 한 번에
                             받으면 모두 검사한 뒤 함께 옮기고, 하나라도 실패하면 전부 되돌린다.
                             새 위치는 프로젝트 루트 기준. sandbox·파일 여럿인 노드·"/" 로 끝나면 폴더(파일 이름 유지),
                             그 밖에는 새 파일 경로. 이미 있는 파일은 덮어쓰지 않는다.
  rename <노드 id> <새 제목>  캔버스 노드 제목(customName)과 설정의 customName 을 함께 바꾼다 (캔버스를 고친다).
                             로컬 파일은 그대로. 파일 이름에 맞출 때 쓴다.
  move·rename 의 <노드 id> 자리에는 설정의 customName 도 쓸 수 있다 (대소문자 무시, 한 노드와만 맞을 때).

init --pull 파일 이름 (프로젝트 루트 아래):
  파이썬 스크립트 -> <이름>.py
  샌드박스        -> <이름>/body.html, style.css, script.js, head.html (텍스트가 있는 탭만)
  (에이전트) 프롬프트 -> <이름>.prompt.md
  <이름> 은 customName. 못 쓰면 새 이름을 만들고 캔버스 제목도 그 이름으로 바꾼다:
    제목 없음 -> 노드 종류 이름 (python, sandbox, prompt, agent_prompt)
    다른 노드와 겹침(대소문자 무시) -> 노드 id 순으로 첫 노드만 그대로, 나머지는 <제목>_2, _3 ...
    Windows 예약어 -> <제목>_<종류 이름> (예: CON -> CON_prompt), 못 쓰는 문자 -> _
    그래도 겹치면 뒤에 _2, _3 ... 을 붙인다.
  줄바꿈은 LF 로 쓴다. 캔버스 값이 전부 CRLF 면 pull 출력에 "CRLF->LF" 가 붙지만 diff 는 같게 본다
  (LF·CRLF 둘 다 비교). CRLF 와 LF 가 섞여 있으면 eol 줄이 나오고, 한 번 push 할 때까지 diff 에서 update 다.

설정 파일: 프로젝트 루트의 canvas_sync.config.json. 보통 init 이나 Claude 가 만들지만 직접 써도 된다.
  - init 초안에는 확실한 짝만 들어간다. unsure·nofile 로 나온 노드는 map 에 직접 넣거나 ignore 에 넣는다.
  - 다 쓰면 doctor → diff 순서로 확인한다.
  형식:
    {
      "canvas": "<캔버스 id>",
      "server": "canvas",
      "map": {
        "<노드 id>": {
          "customName": "<캔버스 노드 제목>",
          "sources": {
            "<노드 속성>": "<로컬 파일 경로>",
            ...
          }
        }
      },
      "ignore": ["<동기화하지 않을 노드 id>", ...]
    }

  예시:
    {
      "canvas": "6b...",
      "map": {
        "node-pythonScript-abc": {
          "customName": "py_load",
          "sources": {"pythonScript": "backend/load.py"}
        },
        "node-sandbox-def": {
          "customName": "portal",
          "sources": {
            "html": "web/body.html",
            "css": "web/style.css",
            "js": "web/script.js",
            "head": "web/head.html"
          }
        },
        "node-prompt-ghi": {
          "customName": "summary",
          "sources": {"questionPrompt": "prompts/summary.md"}
        },
        "node-agenticPrompt-jkl": {
          "customName": "agent_qa",
          "sources": {"questionPrompt": "prompts/qa.md"}
        }
      }
    }

  - canvas: 캔버스 id. 캔버스 주소 https://ai-canvas.io/project/<프로젝트 id>/canvas/<캔버스 id>?... 의 <캔버스 id>.
  - server: Claude Code 에 등록된 canvas MCP 서버 이름 (`claude mcp list`). 생략하면 canvas.
  - map 의 키: 노드 id. 값의 customName 은 캔버스에 보이는 노드 제목 그대로 (제목이 없으면 "").
  - sources: {"<노드 속성>": "<로컬 파일 경로>"}.
    - 많이 쓰는 노드의 노드 속성 (SYNC_ATTRIBUTES):
      파이썬 스크립트 -> pythonScript
      샌드박스 -> html, css, js, head
      프롬프트 -> questionPrompt
      에이전트 프롬프트 -> questionPrompt
    - 그 밖의 노드는 `nodes` 명령이 보여 주는 속성 이름을 쓴다.
    - 한 노드에 <노드 속성>이 여럿이면 짝도 여럿 적는다.
    - <로컬 파일 경로>는 **설정 파일이 있는** 프로젝트 루트 기준.
  - ignore (생략 가능): 위 표의 종류지만 동기화하지 않을 노드 id. diff 가 알리지 않는다.
  - 이 밖의 키는 오타로 보고 거부한다.
"""
import hashlib
import json
import os
import posixpath
import re
import sys
import types
import urllib.error
import urllib.parse
import urllib.request

CONFIG_NAME = "canvas_sync.config.json"
NAME_KEY = "customName"  # map 항목의 노드 제목 키
SOURCES_KEY = "sources"  # map 항목의 {<노드 속성>: <로컬 파일 경로>}
IGNORE_KEY = "ignore"    # 동기화하지 않을 노드 id 목록
CONFIG_KEYS = ("canvas", "server", "map", IGNORE_KEY)  # 설정 맨 위에 쓸 수 있는 키 (그 밖은 오타로 본다)
ENTRY_KEYS = (NAME_KEY, SOURCES_KEY)                   # map 항목에 쓸 수 있는 키
DEFAULT_SERVER = "canvas"
SANDBOX_TABS = ("html", "css", "js", "head")
# 동기화 대상인 노드 종류와 그 속성. init 은 이 속성에 파일을 짝짓고, diff 는 이 종류의 노드가 설정에 없으면 알린다.
SYNC_ATTRIBUTES = {
    "pythonScript": ("pythonScript",),
    "sandbox": SANDBOX_TABS,
    "prompt": ("questionPrompt",),
    "agenticPrompt": ("questionPrompt",),
}
USAGE = ("사용법: py <canvas_sync.py 경로> [diff [--all]] | push | pull [--force] | doctor"
         " | nodes [캔버스 id] [--tree] [--preview] | projects [검색어] | canvases <프로젝트 id>"
         " | init <캔버스 id> [서버 이름] [--pull [--keep-names] [--dry-run]]"
         " | move <노드 id|제목> <새 위치> [...] | rename <노드 id|제목> <새 제목>")
HTTP_TIMEOUT = 300  # 초. 노드가 많은 캔버스의 응답도 기다릴 수 있게 넉넉히
MAX_ERROR_CHARS = 500  # 오류 메시지 출력 상한 (Claude 가 읽는 출력을 짧게 유지)
MAX_UNMAPPED_LINES = 20  # diff·push 가 보여 줄 unmapped 줄 수 (나머지는 개수만, diff --all 이면 전부)
PREVIEW_CHARS = 40      # nodes --preview 가 보여 줄 첫 줄 글자 수
PREVIEW_BYTES = 512     # nodes --preview 가 긴 값에서 앞부분만 읽을 바이트 수
MAX_PROJECTS = 50       # projects 가 한 번에 보여 줄 프로젝트 수 (서버 페이지 상한)
PROJECT_CANVAS_LIMIT = 5  # projects 검색 결과가 이 수 이하면 캔버스도 함께 보여 준다
STATE_LEGEND = "설정 칸: map=동기화 중, ignore=제외, -=텍스트 있는데 설정에 없음, n/a=텍스트 속성 없음(동기화 대상 아님)"
MAX_PROJECT_PAGES = 20   # 비슷한 이름을 찾을 때 훑을 프로젝트 목록 페이지 수 상한

# pull 이 캔버스 텍스트를 받을 때
READ_BYTES = 16384     # param_text_read 한 번에 받을 최대 UTF-8 바이트 (서버 상한)
MAX_READS = 10000      # 한 값을 이어 읽는 요청 수 상한 (무한 반복 방지)
PULL_FILES = {"html": "body.html", "css": "style.css", "js": "script.js", "head": "head.html"}  # sandbox 탭 -> 파일
PULL_SUFFIXES = {"questionPrompt": "prompt"}  # 그 밖의 속성 -> <이름>.<접미>.md (없으면 속성 이름)
MAX_NAME = 100         # 파일 이름으로 쓸 customName 길이 상한
BAD_NAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')  # Windows 파일 이름에 못 쓰는 문자
RESERVED_NAMES = ({"CON", "PRN", "AUX", "NUL"} | {"COM%d" % i for i in range(1, 10)}
                  | {"LPT%d" % i for i in range(1, 10)})  # Windows 예약어 (확장자가 붙어도 안 된다)
KIND_NAMES = {"pythonScript": "python", "sandbox": "sandbox", "prompt": "prompt",
              "agenticPrompt": "agent_prompt"}  # 제목 없는 노드에 init --pull 이 붙일 이름

# init 이 파일을 찾을 때
SKIP_DIRS = {"node_modules", "__pycache__", "venv", "dist", "build"}  # 점(.)으로 시작하는 폴더도 건너뛴다
PROMPT_EXTS = (".md", ".txt")
TAB_HINTS = {  # sandbox 탭마다 파일 이름에 흔히 들어가는 단어
    "html": ("body", "index"),
    "head": ("head",),
    "css": ("style", "styles"),
    "js": ("script", "main", "app"),
}

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ---------- 공통 ----------
def die(msg):
    sys.exit("오류: " + msg)


def read_json(path):
    # utf-8-sig: Windows 메모장·PowerShell 이 붙이는 BOM 이 있어도 읽는다
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def read_text(path):
    """파일 내용을 줄바꿈 LF 로 맞춰 읽는다."""
    with open(path, encoding="utf-8", newline="") as f:
        return f.read().replace("\r\n", "\n")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def same_text(canvas_hash, text):
    """캔버스 값의 해시가 로컬 내용과 같은가. 캔버스에 CRLF 로 저장된 값도 있어서 LF·CRLF 둘 다 비교한다."""
    return canvas_hash in (sha(text), sha(text.replace("\n", "\r\n")))


def show(status, *rest):
    """diff 결과 한 줄: 상태 칸을 맞춰 출력한다."""
    print("%-8s" % status, *rest)


# ---------- 설정 ----------
def parents(start):
    """start 와 그 상위 폴더들 (가까운 것부터)."""
    folder = os.path.abspath(start)
    while True:
        yield folder
        parent = os.path.dirname(folder)
        if parent == folder:
            return
        folder = parent


def is_inside(path, folder):
    """path 가 folder 자신이거나 그 아래에 있는가."""
    path, folder = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(folder))
    return path == folder or path.startswith(folder.rstrip("\\/") + os.sep)


def find_config():
    """현재 폴더에서 위로 올라가며 설정 파일을 찾는다 → 경로 (없으면 None)"""
    return next((os.path.join(d, CONFIG_NAME) for d in parents(os.getcwd())
                 if os.path.isfile(os.path.join(d, CONFIG_NAME))), None)


def load_config():
    """설정 파일을 읽고 형식을 검사한다 → (설정 파일이 있는 폴더 = 프로젝트 루트, 설정 dict)"""
    path = find_config()
    if not path:
        die("%s 을 찾지 못했다 (프로젝트 안에서 실행한다). 처음이면 프로젝트 루트에서 "
            "로컬 파일이 있으면 `init <캔버스 id>` 로 설정 초안을 만들고, "
            "빈 폴더에서 캔버스 내용으로 시작하려면 `init <캔버스 id> --pull` 을 쓴다." % CONFIG_NAME)
    root = os.path.dirname(path)
    try:
        cfg = read_json(path)
    except ValueError as e:
        die("설정 파일 JSON 을 읽지 못했다 (%s): %s" % (path, e))
    if not cfg.get("canvas") or not isinstance(cfg.get("map"), dict):
        die("설정에 canvas 와 map 이 있어야 한다 (%s)" % path)
    problems = ["모르는 키 %r (쓸 수 있는 키: %s)" % (key, ", ".join(CONFIG_KEYS))
                for key in cfg if key not in CONFIG_KEYS]
    for node_id, value in cfg["map"].items():
        if not isinstance(value, dict):
            problems.append("%s: 값이 객체가 아니다" % node_id)
            continue
        problems += ["%s: 모르는 키 %r (쓸 수 있는 키: %s)" % (node_id, key, ", ".join(ENTRY_KEYS))
                     for key in value if key not in ENTRY_KEYS]
        if not isinstance(value.get(NAME_KEY), str):
            problems.append("%s: %s 이 없다 (노드 제목 문자열, 제목이 없으면 \"\")" % (node_id, NAME_KEY))
        if not isinstance(value.get(SOURCES_KEY), dict) or not value[SOURCES_KEY]:
            problems.append('%s: %s 가 없거나 비었다 ({"<노드 속성>": "<파일>"})' % (node_id, SOURCES_KEY))
    ignore = cfg.get(IGNORE_KEY, [])
    if not isinstance(ignore, list) or not all(isinstance(node_id, str) for node_id in ignore):
        problems.append("%s: 노드 id 문자열의 목록이어야 한다" % IGNORE_KEY)
    if problems:
        die("설정 형식이 잘못됐다 (형식은 canvas_sync.py 맨 위 주석)\n  " + "\n  ".join(problems))
    return root, cfg


def targets(cfg, nodes):
    """map → [(node_id, param, key, 파일)]. key 는 sandbox 탭 이름, 그 밖에는 None.

    노드 속성이 sandbox 탭인지 param 이름인지는 캔버스의 노드 종류로 정한다 (캔버스에 없는 노드는 id 접두로 본다).
    """
    out = []
    for node_id, value in cfg["map"].items():
        kind = nodes.get(node_id, {}).get("name") or ("sandbox" if node_id.startswith("node-sandbox-") else "")
        for key, file in value[SOURCES_KEY].items():
            out.append((node_id, "sandbox", key, file) if kind == "sandbox" else (node_id, key, None, file))
    return out


def canvas_name(node):
    return node.get(NAME_KEY) or ""


def name_mismatches(cfg, nodes):
    """캔버스에 있는 노드 중 설정의 customName 과 캔버스 제목이 다른 것 → [(node_id, 설정값, 캔버스값)]"""
    return [(node_id, value[NAME_KEY], canvas_name(nodes[node_id])) for node_id, value in cfg["map"].items()
            if node_id in nodes and value[NAME_KEY] != canvas_name(nodes[node_id])]


def unmapped_nodes(cfg, nodes):
    """동기화 대상 종류(SYNC_ATTRIBUTES)인데 설정의 map 에도 ignore 에도 없는 노드 id 목록."""
    known = set(cfg["map"]) | set(cfg.get(IGNORE_KEY, []))
    return [node_id for node_id, node in nodes.items()
            if node.get("name") in SYNC_ATTRIBUTES and node_id not in known]


# ---------- 연결 ----------
def expand(s):
    """${VAR} / ${VAR:-default} 치환 (Claude Code .mcp.json 문법)"""
    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}",
                  lambda m: os.environ.get(m.group(1), m.group(2) or ""), s or "")


def discover_mcp(name, root, start_dirs):
    """Claude Code 에 등록된 MCP 서버 설정에서 (url, Authorization, 설정 파일) 을 찾는다. 없으면 None.

    관계없는 다른 프로젝트에 등록된 서버는 보지 않는다 (남의 토큰을 쓰지 않게).
    """
    def load(path):
        if not os.path.isfile(path):
            return {}
        try:
            return read_json(path)
        except Exception:
            return {}

    project_file = os.path.join(root, ".mcp.json")
    user_file = os.path.join(os.path.expanduser("~"), ".claude.json")
    project_data, user_data = load(project_file), load(user_file)
    owning = [(d, p) for d, p in (user_data.get("projects") or {}).items()
              if any(is_inside(s, d) for s in start_dirs)]
    owning.sort(key=lambda item: len(item[0]), reverse=True)
    tables = [(user_file, p.get("mcpServers") or {}) for _, p in owning]   # local
    tables.append((project_file, project_data.get("mcpServers") or {}))   # project
    tables.append((user_file, user_data.get("mcpServers") or {}))         # user
    for settings_file, table in tables:
        server = table.get(name)
        if server and server.get("url"):
            headers = {k.lower(): expand(v) for k, v in (server.get("headers") or {}).items()}
            return expand(server["url"]), headers.get("authorization", ""), settings_file
    return None


def connect(server_name, root):
    found = discover_mcp(server_name, root, [os.getcwd(), root])
    if not found:
        die("Claude Code 에 등록된 canvas MCP 서버 '%s' 를 찾지 못했다. "
            "`claude mcp list` 로 확인하고, 이름이 다르면 설정에 \"server\" 를 적는다." % server_name)
    url, auth, settings_file = found
    if not auth:
        die("canvas MCP 서버 '%s' 는 등록돼 있지만 Authorization 헤더가 없다 (%s). "
            "이 스크립트는 헤더의 PAT 로 접속하므로, PAT 를 Authorization 헤더에 넣어 다시 등록한다."
            % (server_name, os.path.basename(settings_file)))
    if not auth.lower().startswith("bearer "):
        auth = "Bearer " + auth
    return Mcp(url, auth, os.path.basename(settings_file))


class Mcp:
    """canvas MCP 서버 HTTP(JSON-RPC) 클라이언트."""

    def __init__(self, url, auth, source):
        self.url, self.auth, self.source = url, auth, source
        self.session_id = None
        self.last_id = 0
        self.ready = False

    def _post(self, payload):
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                   "Authorization": self.auth}
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(self.url, data=json.dumps(payload).encode("utf-8"), headers=headers,
                                     method="POST")
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
            self.session_id = resp.headers.get("Mcp-Session-Id") or self.session_id  # 이후 요청에 계속 붙인다
            body = resp.read().decode("utf-8")
            content_type = resp.headers.get("Content-Type", "")
        if not body.strip():
            return None
        if "event-stream" in content_type:  # SSE: `data: {...}` 줄 중 이 요청의 응답
            msgs = [json.loads(line[5:]) for line in body.splitlines() if line.startswith("data:") and line[5:].strip()]
            mine = [m for m in msgs if m.get("id") == payload.get("id")] or msgs
            return mine[-1] if mine else None
        return json.loads(body)

    def rpc(self, method, params=None):
        self.last_id += 1
        msg = {"jsonrpc": "2.0", "id": self.last_id, "method": method}
        if params is not None:
            msg["params"] = params
        res = self._post(msg)
        if not res:
            raise RuntimeError("%s: 서버 응답이 비었다" % method)
        if "error" in res:
            raise RuntimeError(json.dumps(res["error"], ensure_ascii=False))
        return res["result"]

    def _tool(self, tool, args):
        """도구 실행 → text content 목록 (서버가 보낸 순서대로)."""
        if not self.ready:
            self.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                    "clientInfo": {"name": "canvas_sync", "version": "3"}})
            try:  # 응답이 없는 알림이라 실패해도 진행에 지장 없다
                self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
            except Exception:
                pass
            self.ready = True
        res = self.rpc("tools/call", {"name": tool, "arguments": args})
        texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
        if res.get("isError"):
            raise RuntimeError("".join(texts))
        return texts

    def call(self, tool, args):
        """도구 실행 → 결과(JSON 이면 읽은 값)."""
        text = "".join(self._tool(tool, args))
        try:
            return json.loads(text)
        except ValueError:
            return text

    def call_raw(self, tool, args):
        """메타 JSON + 원문을 따로 보내는 도구 (param_text_read 범위 읽기) → (메타 dict, 원문)."""
        texts = self._tool(tool, args)
        if not texts:
            raise RuntimeError("%s: 응답에 내용이 없다" % tool)
        return json.loads(texts[0]), "".join(texts[1:])


# ---------- 비교·반영 ----------
def read_graph(mcp, canvas_id):
    """canvas_graph (긴 값 생략) → (graph, nodes {id: 노드}). 노드 종류는 노드의 name 에 있다."""
    graph = mcp.call("canvas_graph", {"canvas_id": canvas_id, "omit_large_values": True})
    graph = graph.get("data", graph)
    return graph, {node["id"]: node for node in graph["nodes"]}


def read_canvas(mcp, cfg, graph_read=None):
    """→ (nodes {id: 노드}, current {(node_id, param, key): sha256}, param_hash {(node_id, param): param 전체 sha256})

    파이썬 코드 해시는 canvas_graph 한 번으로 모든 노드를, 그 밖의 param 은 (노드, param) 마다 param_text_read 로 읽는다.
    문자열이 아닌 param(객체 등)은 current 에 들어가지 않아 diff 에서 notext 로 나온다.
    graph_read: 이미 읽은 read_graph 결과 (있으면 캔버스를 다시 읽지 않는다).
    """
    graph, nodes = graph_read or read_graph(mcp, cfg["canvas"])
    current, param_hash = {}, {}
    for node_id, param, _, _ in targets(cfg, nodes):
        if node_id not in nodes or (node_id, param) in param_hash:
            continue
        param_hash[(node_id, param)] = graph["param_hashes"].get(node_id, {}).get(param, "")
        if param == "pythonScript":
            current[(node_id, param, None)] = param_hash[(node_id, param)]
            continue
        meta = mcp.call("param_text_read", {"canvas": cfg["canvas"], "node_id": node_id, "param": param})
        for s in meta.get("strings", []):
            if param == "sandbox":
                current[(node_id, param, s["path"].lstrip("/"))] = s["sha256"]
            elif s["path"] == "":
                current[(node_id, param, None)] = s["sha256"]
    return nodes, current, param_hash


def label(cfg, nodes, node_id, param=None, key=None):
    node = nodes.get(node_id, {})
    title = canvas_name(node) or cfg["map"].get(node_id, {}).get(NAME_KEY) or node.get("name", "?")
    sub = key or (param if param not in (None, "pythonScript", "sandbox") else None)
    return "%s(%s)%s" % (title, node_id, "/" + sub if sub else "")


def compare(mcp, cfg, root, quiet=False, show_same=False):
    """로컬과 캔버스를 비교한다. quiet 가 아니면 항목마다 한 줄씩 출력한다.

    same 줄은 show_same 일 때만 출력한다 (노드가 많은 캔버스에서 출력을 짧게, 개수는 요약에 나온다).

    → 결과 (속성으로 읽는다)
      nodes       {id: 노드}
      param_hash  {(node_id, param): 캔버스 param 전체 sha256}  (push 의 base)
      changes     {(node_id, param): [(key, 로컬 내용)]}        (반영할 것)
      mismatches  [(node_id, 설정 제목, 캔버스 제목)]           (있으면 push 를 막음)
      bad_tabs    [label]  잘못된 sandbox 탭 이름                (있으면 push 를 막음)
      bad_encoding [label] UTF-8 로 못 읽은 로컬 파일             (있으면 push 를 막음)
      same        같은 항목 수
      unmapped    [node_id]  설정에 없는 동기화 대상 노드        (알리기만 함)
      current     {(node_id, param, key): 캔버스 sha256}        (pull 이 받은 내용을 검증)
      items       [(상태, node_id, param, key, 파일)]  항목마다 diff 상태 (pull 이 고른다)
    """
    nodes, current, param_hash = read_canvas(mcp, cfg)
    result = types.SimpleNamespace(nodes=nodes, param_hash=param_hash, changes={}, bad_tabs=[], bad_encoding=[],
                                   same=0, current=current, items=[], mismatches=name_mismatches(cfg, nodes),
                                   unmapped=unmapped_nodes(cfg, nodes))
    say = (lambda *a: None) if quiet else show

    for node_id, want, have in result.mismatches:
        say("name", node_id, "설정 %r ≠ 캔버스 %r" % (want, have))
    for node_id, param, key, file in targets(cfg, nodes):
        path = os.path.join(root, file)
        name = label(cfg, nodes, node_id, param, key)

        def report(status, *rest):
            result.items.append((status, node_id, param, key, file))
            say(status, *rest)

        if node_id not in nodes:
            report("missing", node_id, "(캔버스에 없는 노드)", file)
        elif param == "sandbox" and key not in SANDBOX_TABS:
            report("badtab", name, "(sandbox 탭은 %s 중 하나, push 를 막음)" % "/".join(SANDBOX_TABS))
            result.bad_tabs.append(name)
        elif not os.path.isfile(path):
            report("nofile", name, "<-", file, "(로컬 파일 없음)")
        elif param != "sandbox" and (node_id, param, None) not in current:
            report("notext", name, "(캔버스에 없거나 문자열이 아닌 param, 반영 안 함)")
        else:
            try:
                text = read_text(path)
            except UnicodeDecodeError:
                report("badenc", name, "<-", file, "(UTF-8 이 아니라 읽지 못함. push 를 막음, pull --force 면 캔버스 내용으로 덮어씀)")
                result.bad_encoding.append(name)
                continue
            if same_text(current.get((node_id, param, key), ""), text):
                result.same += 1
                if show_same:
                    report("same", name)
                else:
                    result.items.append(("same", node_id, param, key, file))
            else:
                report("update", name, "<-", file, len(text), "chars")
                result.changes.setdefault((node_id, param), []).append((key, text))
    shown = result.unmapped if show_same else result.unmapped[:MAX_UNMAPPED_LINES]
    for node_id in shown:
        say("unmapped", label(cfg, nodes, node_id),
            "(설정에 없는 %s 노드: 반영하려면 map, 아니면 ignore 에 넣는다)" % nodes[node_id]["name"])
    if len(result.unmapped) > len(shown):
        say("unmapped", "외 %d개 (전부 보려면 diff --all 또는 nodes)" % (len(result.unmapped) - len(shown)))
    return result


def summary(result):
    parts = ["다른 항목 %d개" % sum(len(items) for items in result.changes.values()),
             "같은 항목 %d개" % result.same,
             "%s 불일치 %d개" % (NAME_KEY, len(result.mismatches))]
    if result.bad_tabs:
        parts.append("잘못된 sandbox 탭 %d개" % len(result.bad_tabs))
    if result.bad_encoding:
        parts.append("UTF-8 이 아닌 파일 %d개" % len(result.bad_encoding))
    if result.unmapped:
        parts.append("설정에 없는 노드 %d개" % len(result.unmapped))
    return ", ".join(parts)


def cmd_diff(mcp, cfg, root, show_same=False):
    result = compare(mcp, cfg, root, show_same=show_same)
    print("요약: %s (diff 만, 변경 안 함%s)" % (summary(result), "" if show_same else ", same 줄은 --all 로 본다"))


def cmd_push(mcp, cfg, root):
    result = compare(mcp, cfg, root)
    print("요약:", summary(result))
    if result.mismatches:
        die("%s 불일치 %d개라 아무것도 반영하지 않았다. 노드 id 가 맞는지 확인하고 설정의 %s 를 캔버스 제목과 맞춘다."
            % (NAME_KEY, len(result.mismatches), NAME_KEY))
    if result.bad_tabs:
        die("잘못된 sandbox 탭 %d개라 아무것도 반영하지 않았다. 설정의 탭 이름을 %s 중 하나로 고친다."
            % (len(result.bad_tabs), "/".join(SANDBOX_TABS)))
    if result.bad_encoding:
        die("UTF-8 이 아닌 로컬 파일 %d개라 아무것도 반영하지 않았다. 파일을 UTF-8 로 다시 저장하거나, "
            "캔버스 내용으로 되돌리려면 pull --force 를 쓴다." % len(result.bad_encoding))
    if not result.changes:
        return
    done = []
    for (node_id, param), items in result.changes.items():
        edits = [dict({"op": "set", "value": text}, **({"key": key} if key else {})) for key, text in items]
        name = label(cfg, result.nodes, node_id, param)
        try:
            # base_sha256 = 방금 읽은 해시. 그사이 누가 캔버스를 고쳤으면 서버가 거부하므로 모르고 덮어쓰지 않는다.
            mcp.call("param_text_patch", {"canvas": cfg["canvas"], "node_id": node_id, "param": param,
                                          "base_sha256": result.param_hash[(node_id, param)],
                                          "edits": edits, "note": "canvas_sync push"})
        except Exception:
            print("중단: %s 반영 실패. 이미 반영된 항목 %d개: %s" % (name, len(done), done or "없음"))
            raise
        done.append(name)
        print("patched", name, len(edits), "edit(s)")
    after = compare(mcp, cfg, root, quiet=True)  # 다시 읽어 확인
    bad = [label(cfg, after.nodes, node_id, param, key)
           for (node_id, param), items in after.changes.items() for key, _ in items]
    print("검증: 불일치 %d개" % len(bad), bad if bad else "")


def cmd_doctor(mcp, cfg, root):
    print("연결  :", urllib.parse.urlparse(mcp.url).netloc, "/ Claude Code 등록 정보 (%s)" % mcp.source)
    nodes, current, _ = read_canvas(mcp, cfg)
    print("캔버스:", cfg["canvas"], "노드 %d개" % len(nodes))
    print("설정  :", os.path.join(root, CONFIG_NAME))
    ok = True
    for node_id, want, have in name_mismatches(cfg, nodes):
        ok = False
        print("  X", node_id, "%s 설정 %r ≠ 캔버스 %r" % (NAME_KEY, want, have))
    for node_id, param, key, file in targets(cfg, nodes):
        problems = []
        if node_id not in nodes:
            problems.append("캔버스에 노드 없음")
        elif param == "pythonScript" and nodes[node_id]["name"] != param:
            problems.append("노드 종류가 %s (pythonScript 키는 파이썬 스크립트 노드용)" % nodes[node_id]["name"])
        elif param == "sandbox" and key not in SANDBOX_TABS:
            problems.append("sandbox 탭은 %s 중 하나" % "/".join(SANDBOX_TABS))
        elif param not in ("pythonScript", "sandbox") and (node_id, param, None) not in current:
            problems.append("param %s 가 없거나 문자열이 아님" % param)
        if not os.path.isfile(os.path.join(root, file)):
            problems.append("로컬 파일 없음")
        if problems:
            ok = False
            print("  X", label(cfg, nodes, node_id, param, key), file, "—", ", ".join(problems))
    print("결과  :", "OK" if ok else "문제 있음")


# ---------- 노드 목록 ----------
def is_omitted(value):
    """canvas_graph(omit_large_values) 가 긴 값 대신 넣는 {"$omitted": true, "chars": ...} 인가."""
    return isinstance(value, dict) and bool(value.get("$omitted"))


def text_length(value):
    if is_omitted(value):
        return value.get("chars", 0)
    return len(value) if isinstance(value, str) else 0


def text_attributes(node):
    """노드에서 sources 에 쓸 수 있는 속성 → [(속성, 글자 수)].

    sandbox 노드는 탭 4개. 그 밖에는 문자열 param 중
      - SYNC_ATTRIBUTES 의 속성 (새 노드라 비어 있어도 보이게),
      - 코드·프롬프트처럼 긴 글이 들어가는 것 (값이 길어 생략됐거나, 여러 줄이거나, 입력 칸이 textarea/none).
    숫자·선택지·객체 같은 param 은 파일 내용을 넣을 수 없어 뺀다.
    """
    kind = node.get("name")
    out = []
    for param in (node.get("data") or {}).get("params") or []:
        name, value = param.get("name"), param.get("value")
        if kind == "sandbox" and name == "sandbox":
            out.extend((tab, text_length((value or {}).get(tab))) for tab in SANDBOX_TABS)
        elif param.get("valueType") == "string":
            long_text = is_omitted(value) or (isinstance(value, str) and (
                "\n" in value or param.get("formType") in ("textarea", "none")))
            if long_text or name in SYNC_ATTRIBUTES.get(kind, ()):
                out.append((name, text_length(value)))
    return out


def param_value(node, name):
    for param in node.get("data", {}).get("params") or []:
        if param.get("name") == name:
            return param.get("value")
    return None


def first_line(text):
    """비어 있지 않은 첫 줄을 PREVIEW_CHARS 자까지 (넘으면 … 를 붙인다)."""
    for line in (text or "").splitlines():
        line = line.strip()
        if line:
            return line[:PREVIEW_CHARS] + ("…" if len(line) > PREVIEW_CHARS else "")
    return ""


def previews(mcp, canvas_id, node):
    """노드의 텍스트 속성마다 첫 줄 → [(속성, 첫 줄)]. 빈 속성은 뺀다.

    짧은 값은 canvas_graph 결과에서 바로, 생략된 긴 값은 param_text_read 로 앞부분 PREVIEW_BYTES 만 읽는다.
    """
    kind, out = node.get("name"), []
    for attribute, chars in text_attributes(node):
        if not chars:
            continue
        param = "sandbox" if kind == "sandbox" else attribute
        value = param_value(node, param)
        if kind == "sandbox":
            value = (value or {}).get(attribute)
        if not isinstance(value, str):
            args = {"canvas": canvas_id, "node_id": node["id"], "param": param, "start": 0,
                    "max_bytes": PREVIEW_BYTES}
            if kind == "sandbox":
                args["path"] = "/" + attribute
            try:
                value = mcp.call_raw("param_text_read", args)[1]
            except (RuntimeError, ValueError) as e:
                value = "(미리보기 실패: %s)" % str(e)[:80]
        out.append((attribute, first_line(value)))
    return out


def print_previews(lines, indent):
    for attribute, text in lines:
        print("%s↳ %s: %s" % (indent, attribute, text))


def print_tree(graph, nodes, state_of, preview_of=None):
    """컨테이너(Page/Tabs) 소속과 엣지만 보여 준다. 파라미터 값은 출력하지 않는다 (preview_of 가 있으면 첫 줄만)."""
    children = {}
    for node_id, node in nodes.items():
        parent = node.get("parentNode")
        children.setdefault(parent if parent in nodes else None, []).append(node_id)
    order = lambda ids: sorted(ids, key=lambda i: (nodes[i].get("name") or "", canvas_name(nodes[i]), i))

    def line(node_id, depth):
        node = nodes[node_id]
        attrs = ", ".join("%s(%d)" % item for item in text_attributes(node))
        print("%s%-14s %-24s %-44s %-6s %s" % ("  " * depth, node.get("name", "?"), canvas_name(node) or '""',
                                             node_id, state_of(node_id), attrs))
        if preview_of:
            print_previews(preview_of(node_id), "  " * (depth + 2))

    def walk(node_id, depth):
        line(node_id, depth)
        kids = children.get(node_id, [])
        tabs = param_value(nodes[node_id], "tabsData") if nodes[node_id].get("name") == "tabs" else None
        placed = set()
        for tab in tabs if isinstance(tabs, list) else []:
            members = [k for k in tab.get("nodeList") or [] if k in kids]
            print("%s[탭 %s]" % ("  " * (depth + 1), tab.get("name") or tab.get("id")))
            for kid in members:
                walk(kid, depth + 2)
            placed.update(members)
        for kid in order([k for k in kids if k not in placed]):
            walk(kid, depth + 1)

    for node_id in order(children.get(None, [])):
        walk(node_id, 0)

    def label(node_id):
        node = nodes.get(node_id)
        if node is None:
            return node_id
        return canvas_name(node) or "%s(%s)" % (node.get("name", "?"), node_id)

    edges = [(e["source"], e["target"]) for e in graph.get("edges") or [] if isinstance(e, dict)]
    print("엣지 %d개%s" % (len(edges), ":" if edges else ""))
    for source, target in sorted(edges):
        print("  %s -> %s" % (label(source), label(target)))


def connect_any():
    """설정 파일이 있으면 그 서버로, 없으면 기본 서버로 연결한다 → (mcp, 설정 dict 또는 {})"""
    root, cfg = load_config() if find_config() else (os.getcwd(), {})
    return connect(cfg.get("server", DEFAULT_SERVER), root), cfg


def loose(text):
    """느슨한 비교용 이름: 소문자, 앞의 번호("01." "2-") 제거, 공백·-·_·. 제거. "01.skill-test" → "skilltest" """
    text = re.sub(r"^\s*\d+[\s._-]*", "", (text or "").lower())
    return re.sub(r"[\s._\-]+", "", text)


def list_projects(mcp, search=None, page=1):
    args = {"limit": MAX_PROJECTS, "page": page}
    if search:
        args["search"] = search
    data = mcp.call("project_list", args)
    data = data.get("data", data)
    return data.get("projects") or [], data.get("totalCount")


def similar_projects(mcp, search):
    """서버 검색이 0개일 때: 전체 프로젝트에서 느슨한 이름이 서로 포함되는 것을 찾는다."""
    key = loose(search)
    if not key:
        return []
    found, page = [], 1
    while page <= MAX_PROJECT_PAGES:
        projects, total = list_projects(mcp, page=page)
        found += [p for p in projects if loose(p.get("name")) and
                  (key in loose(p.get("name")) or loose(p.get("name")) in key)]
        if not projects or len(projects) < MAX_PROJECTS or (total is not None and page * MAX_PROJECTS >= total):
            break
        page += 1
    return found


def cmd_projects(search, mcp=None):
    mcp = mcp or connect_any()[0]
    projects, total = list_projects(mcp, search)
    fuzzy = False
    if search and not projects:
        projects, fuzzy = similar_projects(mcp, search), True
        total = len(projects)
        if not projects:
            print("검색어 %r 와 맞거나 비슷한 이름의 프로젝트가 없다. 검색어 없이 projects 로 전체를 보거나 "
                  "캔버스 주소를 받는다." % search)
            return
    with_canvases = bool(search) and bool(projects) and len(projects) <= PROJECT_CANVAS_LIMIT
    if fuzzy:
        print("검색어 %r 와 이름이 그대로 맞는 프로젝트는 없다. 공백·-·_·. 와 앞 번호를 무시하고 비슷한 이름:" % search)
    print("%-26s %-6s %-6s %s" % ("프로젝트 id", "권한", "캔버스", "이름"))
    for p in projects:
        print("%-26s %-6s %-6s %s" % (p.get("projectId"), p.get("authority") or "-", p.get("canvasCount", "?"),
                                      p.get("name", "")))
        if with_canvases:
            print_canvases(mcp, p.get("projectId"), "  ")
    total = len(projects) if total is None else total
    more = " (더 있으면 검색어로 좁힌다)" if total > len(projects) else ""
    print("프로젝트 %d개 / 전체 %s개%s%s" % (len(projects), total, more,
                                       "" if with_canvases or not projects else
                                       ". 캔버스 id: canvases <프로젝트 id> 또는 projects <검색어>"))
    if fuzzy:
        print("주의: 비슷한 이름일 뿐이다. 이 캔버스를 쓸지 사용자에게 확인한다.")


def print_canvases(mcp, project_id, indent=""):
    data = mcp.call("canvas_list", {"project": project_id})
    data = data.get("data", data)
    canvases = data.get("canvases") or []
    for c in canvases:
        print("%s캔버스 %-26s %s" % (indent, c.get("id"), c.get("name", "")))
    return canvases


def cmd_canvases(project_id):
    mcp, _ = connect_any()
    canvases = print_canvases(mcp, project_id)
    print("캔버스 %d개. 다음: init <캔버스 id> (로컬 파일이 있을 때) 또는 init <캔버스 id> --pull --dry-run (빈 폴더)"
          % len(canvases))


def cmd_nodes(canvas_id, tree=False, preview=False):
    mcp, cfg = connect_any()
    canvas_id = canvas_id or cfg.get("canvas")
    if not canvas_id:
        die("설정 파일이 없으면 캔버스 id 를 적는다: nodes <캔버스 id>")
    graph, nodes = read_graph(mcp, canvas_id)
    preview_of = (lambda i: previews(mcp, canvas_id, nodes[i])) if preview else None

    same_canvas = cfg.get("canvas") == canvas_id  # 설정의 캔버스일 때만 '설정' 칸을 채운다
    mapped = cfg.get("map", {}) if same_canvas else {}
    ignored = cfg.get(IGNORE_KEY, []) if same_canvas else []
    if tree:
        state_of = lambda i: ("" if not same_canvas else "map" if i in mapped else "ignore" if i in ignored
                              else "-" if text_attributes(nodes[i]) else "n/a")
        print("%-14s %-24s %-44s %-6s %s" % ("종류", "customName", "노드 id", "설정", "속성(글자 수)"))
        print_tree(graph, nodes, state_of, preview_of)
        print("노드 %d개" % len(nodes))
        if same_canvas:
            print(STATE_LEGEND)
        return
    rows = sorted((node["name"], canvas_name(node), node_id, text_attributes(node))
                  for node_id, node in nodes.items())
    rows = [row for row in rows if row[3]]  # 텍스트 속성이 있는 노드만

    print("%-14s %-24s %-44s %-6s %s" % ("종류", "customName", "노드 id", "설정", "속성(글자 수)"))
    for kind, title, node_id, attributes in rows:
        state = "map" if node_id in mapped else "ignore" if node_id in ignored else "-"
        attribute_text = ", ".join("%s(%d)" % item for item in attributes)
        print("%-14s %-24s %-44s %-6s %s" % (kind, title or '""', node_id, state if same_canvas else "", attribute_text))
        if preview_of:
            print_previews(preview_of(node_id), "    ")
    print("텍스트 속성이 있는 노드 %d개 / 전체 %d개" % (len(rows), len(nodes)))
    if same_canvas:
        print(STATE_LEGEND)


# ---------- 설정 초안 (init) ----------
def words(text):
    """이름을 소문자 단어 집합으로 나눈다: "py_crm-read.v2" → {"py", "crm", "read", "v2"}"""
    return {w for w in re.split(r"[^0-9a-z가-힣]+", text.lower()) if w}


def local_files(root):
    """root 아래 파일 → [상대 경로 ("/" 구분)]. 점(.)으로 시작하는 폴더와 SKIP_DIRS 는 건너뛴다."""
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
        for f in sorted(files):
            found.append(os.path.relpath(os.path.join(folder, f), root).replace(os.sep, "/"))
    return found


def wanted_extensions(kind, attribute):
    if attribute == "pythonScript":
        return (".py",)
    if kind == "sandbox":
        return (".html",) if attribute == "head" else ("." + attribute,)  # html/css/js 탭 이름 = 확장자
    return PROMPT_EXTS


def best_files(node, attribute, files):
    """노드 속성에 맞을 만한 파일 → 점수가 가장 높은 파일들 (동점이면 여럿, 없으면 []).

    점수 = 노드 제목 단어(sandbox 는 탭 힌트 단어 포함)와 파일 이름 단어가 겹치는 비율.
    예: 제목 py_load_data ↔ load_data.py 는 {load, data} / {py, load, data} = 0.67
    """
    want = words(canvas_name(node))
    if node["name"] == "sandbox":
        want |= set(TAB_HINTS[attribute])
    extensions = wanted_extensions(node["name"], attribute)
    scored = []
    for path in files:
        stem, extension = os.path.splitext(path.rsplit("/", 1)[-1])
        have = words(stem)
        if extension.lower() in extensions and want & have:
            scored.append((len(want & have) / len(want | have), path))
    if not scored:
        return []
    top = max(score for score, _ in scored)
    return [path for score, path in scored if score == top]


def guess_pairs(nodes, files):
    """동기화 대상 노드의 속성마다 파일 후보를 찾는다 → {(node_id, 속성): [후보 파일]}

    후보가 여럿이면, 다른 속성의 유일한 후보로 정해진 파일을 빼 본다 (더 줄지 않을 때까지).
    예: py_save 후보 {user_save, order_save} 에서 py_order_save 가 가져간 order_save 를 뺀다.
    """
    candidates = {}
    for node_id, node in nodes.items():
        for attribute in SYNC_ATTRIBUTES.get(node.get("name"), ()):
            candidates[(node_id, attribute)] = best_files(node, attribute, files)
    narrowed = True
    while narrowed:
        narrowed = False
        taken = {found[0] for found in candidates.values() if len(found) == 1}
        for key, found in candidates.items():
            rest = [path for path in found if path not in taken]
            if len(found) > 1 and rest and len(rest) < len(found):
                candidates[key] = rest
                narrowed = True
    return candidates


def new_config(canvas_id, server_name):
    cfg = {"canvas": canvas_id}
    if server_name != DEFAULT_SERVER:
        cfg["server"] = server_name
    cfg["map"] = {}
    return cfg


def write_config(root, cfg):
    """설정을 쓴다. 임시 파일에 쓰고 바꿔서, 중간에 실패해도 기존 설정이 반쯤 덮이지 않는다."""
    path = os.path.join(root, CONFIG_NAME)
    tmp = path + ".canvas_sync.tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)
    return path


def empty_config(path, root):
    """이 폴더의 설정이 짝을 하나도 담지 않았는가 (init --pull 이 덮어써도 잃을 것이 없다)."""
    if os.path.dirname(path) != root:
        return False
    try:
        cfg = read_json(path)
    except (OSError, ValueError):
        return False
    return isinstance(cfg, dict) and not cfg.get("map") and not cfg.get("ignore")


def cmd_init(canvas_id, server_name, pull=False, keep_names=False, dry_run=False):
    existing = find_config()
    root = os.getcwd()
    if existing and not (pull and empty_config(existing, root)):
        die("설정 파일이 이미 있다 (%s). 노드를 더하려면 그 파일을 고친다 (`nodes` 로 노드 목록 확인)." % existing)
    mcp = connect(server_name, root)
    if pull:
        return init_pull(mcp, canvas_id, server_name, root, keep_names, dry_run)
    _, nodes = read_graph(mcp, canvas_id)
    candidates = guess_pairs(nodes, local_files(root))

    cfg = new_config(canvas_id, server_name)
    unique = [found[0] for found in candidates.values() if len(found) == 1]
    counts = {"pair": 0, "unsure": 0, "nofile": 0}
    for (node_id, attribute), found in candidates.items():
        node = nodes[node_id]
        where = "%s(%s)/%s" % (canvas_name(node) or node["name"], node_id, attribute)
        if len(found) == 1 and unique.count(found[0]) == 1:  # 후보가 하나이고 다른 속성과 겹치지 않을 때만 짝짓는다
            entry = cfg["map"].setdefault(node_id, {NAME_KEY: canvas_name(node), SOURCES_KEY: {}})
            entry[SOURCES_KEY][attribute] = found[0]
            counts["pair"] += 1
            show("pair", where, "<-", found[0])
        elif found:
            counts["unsure"] += 1
            show("unsure", where, "후보:", ", ".join(found))
        else:
            counts["nofile"] += 1
            show("nofile", where, "(맞는 파일을 못 찾음)")

    if not counts["pair"] and not counts["unsure"]:  # 빈 설정을 남기면 나중에 init --pull 을 막는다
        die("짝지을 로컬 파일이 없어 설정을 만들지 않았다. 빈 폴더에서 캔버스 내용으로 시작하려면 "
            "`init %s --pull` 을 쓴다." % canvas_id)
    path = write_config(root, cfg)
    print("설정 초안을 만들었다: %s (짝 %d개, 후보 여럿 %d개, 못 찾음 %d개)"
          % (path, counts["pair"], counts["unsure"], counts["nofile"]))
    print("pair 만 넣었다. unsure·nofile 은 설정의 map 에 직접 넣거나 ignore 에 노드 id 를 넣는다. 다음: doctor → diff")


# ---------- 캔버스 -> 로컬 (pull, init --pull) ----------
# 노드 텍스트는 fetch → write_local 로만 흐른다. 출력에는 경로·상태·글자 수만 찍고 내용은 찍지 않는다.
class PullError(RuntimeError):
    pass


def read_value(mcp, canvas_id, node_id, param, path):
    """param_text_read 로 문자열 하나를 끝까지 이어 읽는다 → 원문 (정규화하지 않음).

    서버는 한 번에 READ_BYTES 까지만, 전송이 크면 더 적게 보내고 next_start 를 준다.
    offset 은 직접 계산하지 않고 서버가 준 next_start 만 쓴다 (문자 세는 방식 차이를 피한다).
    덜 받았거나 겹쳤으면 호출한 쪽의 해시 검증에서 걸린다.
    """
    parts, start = [], 0
    for _ in range(MAX_READS):
        args = {"canvas": canvas_id, "node_id": node_id, "param": param, "start": start, "max_bytes": READ_BYTES}
        if path:
            args["path"] = path
        meta, chunk = mcp.call_raw("param_text_read", args)
        parts.append(chunk)
        next_start = meta.get("next_start")
        if next_start is None:
            return "".join(parts)
        if not isinstance(next_start, int) or next_start <= start or not chunk:
            raise PullError("이어 읽기가 진전되지 않는다 (start %d, next_start %r)" % (start, next_start))
        start = next_start
    raise PullError("이어 읽기 요청이 %d번을 넘었다" % MAX_READS)


def fetch(mcp, canvas_id, item):
    """캔버스 텍스트를 받아 해시로 검증한다 → (파일에 쓸 LF 텍스트, 줄바꿈이 섞여 diff 가 update 로 볼지, 캔버스 글자 수)"""
    raw = read_value(mcp, canvas_id, item.node_id, item.param, "/" + item.key if item.key else "")
    if sha(raw) != item.expected:  # expected = 서버가 잘리지 않은 전체 값으로 계산한 해시
        raise PullError("받은 내용이 캔버스 해시와 다르다 (읽는 사이 바뀌었거나 덜 받았다)")
    text = raw.replace("\r\n", "\n")
    # 두 번째 = read_text 가 다시 읽을 내용, 세 번째 = nodes 가 보여 주는 캔버스 글자 수 (CRLF 는 2자)
    return text, not same_text(item.expected, text.replace("\r\n", "\n")), len(raw)


def name_problem(name):
    """파일 이름으로 못 쓰는 이유 (쓸 수 있으면 None)."""
    if not name:
        return "제목 없음"
    if BAD_NAME_CHARS.search(name):
        return "파일 이름에 못 쓰는 문자"
    if name != name.strip() or name.endswith("."):
        return "앞뒤 공백이나 끝의 점"
    if name.split(".")[0].upper() in RESERVED_NAMES:
        return "Windows 예약어"
    if len(name) > MAX_NAME:
        return "%d자 넘음" % MAX_NAME
    return None


def usable_name(title, kind):
    """제목을 파일 이름으로 쓸 수 있게 고친 이름 (제목이 없거나 다 지워지면 노드 종류 이름)."""
    base = KIND_NAMES.get(kind, kind)
    name = BAD_NAME_CHARS.sub("_", title)[:MAX_NAME - 4].strip(" .")  # 4 = 뒤에 붙일 _2 같은 번호 자리
    if not name:
        return base
    first, dot, rest = name.partition(".")
    if first.upper() in RESERVED_NAMES:  # CON → CON_prompt, CON.txt → CON_prompt.txt
        name = "%s_%s%s%s" % (first, base, dot, rest)
    return name


def file_names(nodes):
    """동기화 대상 노드 → {node_id: (파일 이름, customName 을 못 쓴 이유 또는 None)}

    이유가 있는 노드는 파일 이름을 새로 만들고, init --pull 이 캔버스 제목도 그 이름으로 바꾼다.
    - 제목을 그대로 쓸 수 있고 겹치지 않으면 그대로 쓴다.
    - 겹치는 제목(대소문자 무시, 종류 무관)은 노드 id 순으로 첫 노드만 그대로 쓰고 나머지는 뒤에 _2, _3 을 붙인다.
    - 제목이 없으면 노드 종류 이름(python, sandbox, prompt, agent_prompt), 못 쓰는 문자는 _ 로 바꾼다.
    결과는 노드 id 순서로만 정해져 캔버스가 노드를 돌려주는 순서에 따라 바뀌지 않는다.
    """
    ids = sorted(node_id for node_id, node in nodes.items() if node.get("name") in SYNC_ATTRIBUTES)
    folded_ids = {node_id.casefold() for node_id in ids}
    titles = {node_id: canvas_name(nodes[node_id]) for node_id in ids}
    out, taken, later = {}, set(), []
    for node_id in ids:  # 1차: 쓸 수 있는 제목은 먼저 자리를 잡는다
        title = titles[node_id]
        problem = name_problem(title)
        folded = title.casefold()
        if not problem and (folded in taken or (folded in folded_ids and folded != node_id.casefold())):
            problem = "다른 노드와 이름이 겹침"
        if problem:
            later.append((node_id, problem))
        else:
            out[node_id] = (title, None)
            taken.add(folded)
    for node_id, problem in later:  # 2차: 나머지는 비어 있는 이름을 받는다
        base = usable_name(titles[node_id], nodes[node_id]["name"])
        name, n = base, 2
        while name.casefold() in taken or name.casefold() in folded_ids:
            name, n = "%s_%d" % (base, n), n + 1
        out[node_id] = (name, problem)
        taken.add(name.casefold())
    return out


def set_title(mcp, canvas_id, node_id, title):
    """캔버스 노드 제목(customName)을 바꾼다. 확인은 호출한 쪽이 캔버스를 다시 읽어서 한다."""
    mcp.call("node_update", {"canvas": canvas_id, "node_id": node_id, "custom_name": title})


def pull_file(name, kind, attribute):
    """init --pull 이 만들 파일의 상대 경로 ("/" 구분)."""
    if kind == "sandbox":
        return name + "/" + PULL_FILES[attribute]
    if attribute == "pythonScript":
        return name + ".py"
    return "%s.%s.md" % (name, PULL_SUFFIXES.get(attribute, attribute))


def pull_item(node_id, param, key, file, expected, name):
    return types.SimpleNamespace(node_id=node_id, param=param, key=key, file=file, expected=expected, name=name)


def skip_reason(item):
    """받을 수 없는 항목이면 그 상태와 이유 (받을 수 있으면 None)."""
    if not item.expected:
        return ("empty", "(캔버스에 이 탭이 없다, 파일 안 씀)") if item.param == "sandbox" else \
               ("notext", "(캔버스에 없거나 문자열이 아닌 param, 파일 안 씀)")
    if item.expected == sha(""):
        return "empty", "(캔버스 텍스트 비어 있음, 파일 안 씀)"
    return None


def fetch_all(mcp, canvas_id, items):
    """모두 받고 검증한다. 하나라도 실패하면 아무것도 쓰지 않고 멈춘다 → [(텍스트, 줄바꿈 섞임)]"""
    out = []
    for item in items:
        try:
            out.append(fetch(mcp, canvas_id, item))
        except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
            die("%s 를 받지 못해 로컬에 아무것도 쓰지 않았다: %s" % (item.name, str(e)[:MAX_ERROR_CHARS]))
    return out


def write_local(path, text, overwrite):
    """text 를 UTF-8(BOM 없음)·줄바꿈 그대로 쓴다.

    overwrite=False: 'x' 모드라 파일이 이미 있으면 OS 가 거부한다 (FileExistsError). 쓰다 실패하면 지운다.
    overwrite=True : 임시 파일에 쓰고 os.replace 로 바꾼다. 실패해도 기존 파일이 반쯤 덮이지 않는다.
    """
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    target = path + ".canvas_sync.tmp" if overwrite else path
    f = open(target, "w" if overwrite else "x", encoding="utf-8", newline="")
    try:
        with f:
            f.write(text)
        if overwrite:
            os.replace(target, path)
    except BaseException:
        try:
            os.remove(target)
        except OSError:
            pass
        raise


def write_all(root, items, fetched, overwrite):
    """받은 내용을 파일로 쓴다. 하나가 실패해도 나머지는 계속 쓴다 → (쓴 항목, 실패 항목, 줄바꿈 섞인 항목)"""
    written, failed, mixed = [], [], []
    for item, (text, eol, canvas_chars) in zip(items, fetched):
        replace = overwrite(item)
        try:
            write_local(os.path.join(root, item.file), text, replace)
        except (OSError, ValueError) as e:  # ValueError: 인코딩할 수 없는 문자 등
            failed.append(item)
            show("failed", item.name, "->", item.file, "(%s, 로컬에 쓰지 못함)" % type(e).__name__)
            continue
        written.append(item)
        size = "%d chars" % len(text)
        if canvas_chars != len(text):  # CRLF 를 LF 로 바꿔 썼다. nodes 의 글자 수와 맞춰 볼 수 있게 함께 적는다
            size += ", 캔버스 %d chars, CRLF->LF%s" % (canvas_chars, "" if eol else ", diff 는 같게 본다")
        show("pulled", item.name, "->", item.file, "(로컬에 %s, %s)" % ("덮어씀, --force" if replace else "씀", size))
        if eol:
            mixed.append(item)
            show("eol", item.name, "(캔버스 줄바꿈이 섞여 있어 diff 에서 update 로 나온다)")
    return written, failed, mixed


def init_pull(mcp, canvas_id, server_name, root, keep_names=False, dry_run=False):
    graph_read = read_graph(mcp, canvas_id)
    nodes = graph_read[1]
    names = file_names(nodes)
    # read_canvas 가 해시를 읽도록, 대상 노드의 모든 속성을 담은 임시 설정을 만든다
    draft = {"canvas": canvas_id, "map": {
        node_id: {NAME_KEY: canvas_name(nodes[node_id]),
                  SOURCES_KEY: {a: pull_file(names[node_id][0], nodes[node_id]["name"], a)
                                for a in SYNC_ATTRIBUTES[nodes[node_id]["name"]]}}
        for node_id in names}}
    _, current, _ = read_canvas(mcp, draft, graph_read)

    items, skipped = [], 0
    for node_id, param, key, file in sorted(targets(draft, nodes),
                                            key=lambda t: (nodes[t[0]]["name"], t[3])):
        item = pull_item(node_id, param, key, file, current.get((node_id, param, key)),
                         label(draft, nodes, node_id, param, key))
        reason = skip_reason(item)
        if reason:
            skipped += 1
            show(reason[0], item.name, reason[1])
        else:
            items.append(item)

    # 쓰기 전 검사: 이미 있는 경로, 규칙끼리 겹치는 경로 (예: sandbox 폴더 a.py/ 와 파이썬 a.py)
    folded = [item.file.casefold() for item in items]
    folders = {f.split("/")[0] for f in folded if "/" in f}
    clash = sorted({item.file for item, f in zip(items, folded)
                    if folded.count(f) > 1 or f in folders or os.path.lexists(os.path.join(root, item.file))})
    if dry_run:
        return show_pull_plan(draft, nodes, names, items, skipped, clash, keep_names)
    if clash:
        die("이미 있거나 서로 겹치는 경로가 있어 아무것도 쓰지 않았다: %s\n"
            "  로컬 파일이 이미 있으면 --pull 없이 `init` 으로 짝짓는다." % ", ".join(clash))
    if not items:
        die("받을 텍스트가 있는 노드가 없어 아무것도 쓰지 않았다 (`nodes` 로 확인).")
    fetched = fetch_all(mcp, canvas_id, items)
    written, failed, mixed = write_all(root, items, fetched, lambda item: False)

    # 파일 이름을 새로 만든 노드는 캔버스 제목도 그 이름으로 바꿔, 캔버스에서 파일의 노드를 찾을 수 있게 한다
    retitle = sorted({item.node_id for item in items if names[item.node_id][1]})
    title_failed = []
    for node_id in retitle:
        name, problem = names[node_id]
        if keep_names:
            show("kept", label(draft, nodes, node_id), "-> 파일 이름은 %s (%s), 캔버스 제목 그대로" % (name, problem))
            continue
        try:
            set_title(mcp, canvas_id, node_id, name)
        except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
            title_failed.append(node_id)
            show("failed", label(draft, nodes, node_id), "-> 캔버스 제목을 %r 로 못 바꿈 (%s)"
                 % (name, str(e)[:MAX_ERROR_CHARS]))
    if retitle and not keep_names:  # 설정의 customName 은 다시 읽은 캔버스 값으로 쓴다 (실패해도 어긋나지 않게)
        nodes = read_graph(mcp, canvas_id)[1]
        for node_id in retitle:
            now, (name, problem) = canvas_name(nodes.get(node_id, {})), names[node_id]
            if now == name:
                show("renamed", "%s(%s)" % (draft["map"][node_id][NAME_KEY] or "(제목 없음)", node_id),
                     "-> 캔버스 제목·파일 이름 %s (%s)" % (name, problem))
            elif node_id not in title_failed:
                title_failed.append(node_id)
                show("failed", "%s(%s)" % (now or "(제목 없음)", node_id), "-> 캔버스 제목 확인 실패 (지금 %r)" % now)

    cfg = new_config(canvas_id, server_name)
    for item in items:  # 쓰지 못한 항목도 넣는다 → diff 에서 nofile, pull 로 다시 받는다
        entry = cfg["map"].setdefault(item.node_id, {NAME_KEY: canvas_name(nodes.get(item.node_id, {})),
                                                     SOURCES_KEY: {}})
        entry[SOURCES_KEY][item.key or item.param] = item.file
    path = write_config(root, cfg)
    changed = len(retitle) - len(title_failed) if not keep_names else 0
    print("설정을 만들었다: %s (로컬에 쓴 파일 %d개, 비었거나 텍스트 없어 건너뜀 %d개, 실패 %d개). "
          "캔버스 제목 %d개를 파일 이름에 맞췄다%s. 다음: diff"
          % (path, len(written), skipped, len(failed), changed,
             " (열린 캔버스 화면은 새로고침한다)" if changed else ""))
    if title_failed:
        print("제목을 못 바꾼 %d개는 캔버스 제목 그대로 설정에 넣었다. 필요하면 `rename` 으로 다시 한다."
              % len(title_failed))
    if mixed:
        print("줄바꿈이 섞인 항목 %d개는 diff 에서 update 로 나온다 (한 번 push 하면 맞춰진다)." % len(mixed))
    if failed:
        print("실패한 %d개는 설정에 들어 있다. 원인을 고치고 `pull` 로 다시 받는다." % len(failed))
        sys.exit(1)


def show_pull_plan(draft, nodes, names, items, skipped, clash, keep_names):
    """init --pull --dry-run: 만들 파일과 바꿀 캔버스 제목만 보여 준다. 로컬·캔버스 모두 그대로 둔다."""
    for item in items:
        show("plan", item.name, "->", item.file)
    retitle = sorted({item.node_id for item in items if names[item.node_id][1]})
    for node_id in retitle:
        name, problem = names[node_id]
        show("kept" if keep_names else "rename", label(draft, nodes, node_id),
             "-> %s (%s)%s" % (name, problem, ", 캔버스 제목 그대로" if keep_names else ""))
    for file in clash:
        show("clash", file, "(이미 있거나 서로 겹치는 경로, 실제 실행은 거부된다)")
    print("미리보기: 만들 파일 %d개, 건너뜀 %d개, 바꿀 캔버스 제목 %d개, 겹치는 경로 %d개 (아무것도 안 바꿈)"
          % (len(items), skipped, 0 if keep_names else len(retitle), len(clash)))
    print("다음: %s" % ("겹치는 경로를 정리한 뒤 다시 --dry-run" if clash else
                       "rename 줄이 있으면 사용자에게 묻고 --pull (거절하면 --keep-names)" if retitle and not keep_names
                       else "--dry-run 없이 --pull"))


def cmd_pull(mcp, cfg, root, force):
    result = compare(mcp, cfg, root, quiet=True)
    for node_id, want, have in result.mismatches:
        show("name", node_id, "설정 %r ≠ 캔버스 %r" % (want, have))
    if result.mismatches:
        die("%s 불일치 %d개라 로컬에 아무것도 쓰지 않았다. 노드 id 가 맞는지 확인하고 설정의 %s 를 캔버스 제목과 맞춘다."
            % (NAME_KEY, len(result.mismatches), NAME_KEY))

    items, skipped = [], 0
    for status, node_id, param, key, file in result.items:
        name = label(cfg, result.nodes, node_id, param, key)
        item = pull_item(node_id, param, key, file, result.current.get((node_id, param, key)), name)
        reason = None
        if status == "missing":
            reason = ("skip", "(캔버스에 노드 없음, 받을 내용 없음)")
        elif status == "update" and not force:
            reason = ("skip", "-> %s (로컬과 다름, 덮어쓰려면 --force)" % file)
        elif status == "badenc" and not force:
            reason = ("skip", "-> %s (로컬 파일이 UTF-8 이 아님, 캔버스 내용으로 덮어쓰려면 --force)" % file)
        elif status in ("nofile", "update", "badenc"):
            if not is_inside(os.path.join(root, file), root):
                reason = ("skip", "-> %s (프로젝트 밖 경로, 쓰지 않음)" % file)
            else:
                reason = skip_reason(item)
        else:  # same, notext, badtab: diff 가 알린다
            continue
        if reason:
            skipped += 1
            show(reason[0], name if status != "missing" else node_id, reason[1])
        else:
            items.append((item, status != "nofile"))  # 이미 있는 파일 (update, badenc) 만 덮어쓴다

    tail = "(pull: 캔버스 -> 로컬, 캔버스는 변경 안 함)"
    if not items:
        print("요약: 받을 항목 없음, 건너뜀 %d개 %s" % (skipped, tail))
        if result.unmapped:
            print("설정에 없는 노드 %d개는 받지 않는다. 받으려면 설정의 map 에 원하는 파일 경로로 넣고 다시 pull 한다%s."
                  % (len(result.unmapped), "" if cfg["map"] else
                     " (설정이 비어 있으면 `init %s --pull` 로 한 번에 받을 수 있다)" % cfg["canvas"]))
        return
    fetched = fetch_all(mcp, cfg["canvas"], [item for item, _ in items])
    overwrite = {id(item): replace for item, replace in items}
    written, failed, mixed = write_all(root, [item for item, _ in items], fetched, lambda item: overwrite[id(item)])
    print("요약: 로컬에 쓴 파일 %d개, 건너뜀 %d개, 실패 %d개 %s" % (len(written), skipped, len(failed), tail))

    after = compare(mcp, cfg, root, quiet=True)  # 다시 읽어 확인
    status_of = {(n, p, k): s for s, n, p, k, _ in after.items}
    mixed_ids = {id(item) for item in mixed}
    bad = [item.name for item in written
           if id(item) not in mixed_ids and status_of.get((item.node_id, item.param, item.key)) != "same"]
    print("검증: 불일치 %d개" % len(bad), bad if bad else "")
    if mixed:
        print("줄바꿈이 섞인 항목 %d개는 diff 에서 update 로 나온다 (한 번 push 하면 맞춰진다)." % len(mixed))
    if failed or bad:
        sys.exit(1)


# ---------- 로컬 정리 (move) ----------
def resolve_node(cfg, ref):
    """노드 id 또는 설정의 customName(대소문자 무시) → 노드 id. 못 찾거나 제목이 여러 노드와 맞으면 die."""
    if ref in cfg["map"]:
        return ref
    hits = [node_id for node_id, value in cfg["map"].items() if value[NAME_KEY] and value[NAME_KEY].casefold() == ref.casefold()]
    if len(hits) == 1:
        return hits[0]
    if hits:
        die("제목 %r 인 노드가 여럿이다: %s. 노드 id 로 적는다." % (ref, ", ".join(hits)))
    die("설정 map 에 노드 id 나 제목 %r 이 없다 (`nodes` 로 확인. 새 노드는 map 에 먼저 넣는다)." % ref)


def remove_empty_dirs(folder, root):
    """folder 부터 위로, 비어 있는 폴더를 root 직전까지 지운다."""
    while is_inside(folder, root) and os.path.normcase(os.path.abspath(folder)) != os.path.normcase(root):
        try:
            os.rmdir(folder)  # 비어 있지 않으면 OSError
        except OSError:
            return
        folder = os.path.dirname(folder)


def move_target(sources, dest):
    """노드 하나의 새 경로 → {속성: 새 경로} (잘못된 위치면 die)."""
    dest = dest.replace("\\", "/").strip()
    if not dest.strip("/.") or os.path.isabs(dest) or re.match(r"^[A-Za-z]:", dest):
        die("새 위치는 프로젝트 루트 기준 상대 경로로 적는다: %r" % dest)
    as_folder = all(attr in SANDBOX_TABS for attr in sources) or len(sources) > 1 or dest.endswith("/")
    return {attr: posixpath.normpath(dest.rstrip("/") + "/" + posixpath.basename(old.replace("\\", "/")))
            if as_folder else posixpath.normpath(dest) for attr, old in sources.items()}


def cmd_move(cfg, root, pairs):
    """노드들의 로컬 파일을 옮기고 설정 경로를 고친다. 캔버스에는 연결하지 않는다.

    pairs = [(노드 id, 새 위치)]. 새 위치 (프로젝트 루트 기준): sandbox 나 파일이 여럿인 노드 또는 "/" 로 끝나면
    폴더 (파일 이름 유지), 그 밖에는 새 파일 경로. 모든 쌍을 먼저 검사하고 (하나라도 걸리면 아무것도 안 옮김),
    이미 있는 파일은 덮어쓰지 않으며, 옮기다 하나라도 실패하면 옮긴 것을 모두 되돌린다. 설정은 한 번만 쓴다.
    """
    ids = [node_id for node_id, _ in pairs]
    repeated = sorted({node_id for node_id in ids if ids.count(node_id) > 1})
    if repeated:
        die("같은 노드를 두 번 적었다: %s" % ", ".join(repeated))
    missing = [node_id for node_id in ids if node_id not in cfg["map"]]
    if missing:
        die("설정 map 에 없는 노드: %s (`nodes` 로 id 확인. 새 노드는 map 에 먼저 넣는다)." % ", ".join(missing))
    plan = {node_id: move_target(cfg["map"][node_id][SOURCES_KEY], dest) for node_id, dest in pairs}

    # 검사: 옮긴 뒤 모든 노드의 경로가 서로 겹치지 않고, 새 자리에 다른 파일이 없어야 한다
    final = [(node_id, attr, path.replace("\\", "/"))
             for node_id, value in cfg["map"].items()
             for attr, path in plan.get(node_id, value[SOURCES_KEY]).items()]
    owners = {}
    for node_id, _, path in final:
        owners.setdefault(posixpath.normpath(path).casefold(), []).append(node_id)
    problems = []
    for node_id, new in plan.items():
        sources = cfg["map"][node_id][SOURCES_KEY]
        for attr, path in new.items():
            old = posixpath.normpath(sources[attr].replace("\\", "/"))
            users = owners[path.casefold()]
            if not is_inside(os.path.join(root, path), root) or path in (".", ".."):
                problems.append("%s: 프로젝트 밖 경로" % path)
            elif len(users) > 1:
                others = sorted(set(u for u in users if u != node_id))
                problems.append("%s: %s" % (path, "노드 %s 와 경로가 겹친다" % ", ".join(others) if others
                                           else "이 노드의 파일 여러 개가 같은 경로로 간다"))
            elif path.casefold() != old.casefold() and os.path.lexists(os.path.join(root, path)):
                problems.append("%s: 이미 있다 (덮어쓰지 않는다)" % path)
    if problems:
        die("아무것도 옮기지 않았다:\n  " + "\n  ".join(problems))

    moves, done = [], []
    for node_id, new in plan.items():
        sources = cfg["map"][node_id][SOURCES_KEY]
        for attr in sources:
            old_abs, new_abs = os.path.join(root, sources[attr]), os.path.join(root, new[attr])
            if os.path.normpath(old_abs) != os.path.normpath(new_abs) and os.path.isfile(old_abs):
                moves.append((old_abs, new_abs))
    if all(new == cfg["map"][node_id][SOURCES_KEY] for node_id, new in plan.items()):
        print("옮길 것 없음 (이미 그 위치다)")
        return
    old_sources = {node_id: cfg["map"][node_id][SOURCES_KEY] for node_id in plan}
    try:
        for old_abs, new_abs in moves:
            os.makedirs(os.path.dirname(new_abs), exist_ok=True)
            os.rename(old_abs, new_abs)  # Windows 는 대상이 있으면 거부한다 (덮어쓰지 않음)
            done.append((old_abs, new_abs))
        for node_id, new in plan.items():
            cfg["map"][node_id][SOURCES_KEY] = new
        path = write_config(root, cfg)
    except OSError as e:
        for old_abs, new_abs in reversed(done):
            try:
                os.rename(new_abs, old_abs)
            except OSError:
                pass
        for node_id, sources in old_sources.items():
            cfg["map"][node_id][SOURCES_KEY] = sources
        die("옮기지 못해 모두 되돌렸다 (%s: %s)" % (type(e).__name__, str(e)[:MAX_ERROR_CHARS]))

    moved = {old_abs for old_abs, _ in moves}
    for node_id, new in plan.items():
        sources = old_sources[node_id]
        sandbox = all(attr in SANDBOX_TABS for attr in sources)
        for attr in sources:
            name = label(cfg, {node_id: {"name": "sandbox"}} if sandbox else {}, node_id,
                         *((None, attr) if sandbox else (attr, None)))
            note = "로컬 파일 옮김" if os.path.join(root, sources[attr]) in moved else \
                   ("로컬 파일 없음, 설정만 고침" if new[attr] != sources[attr] else "그대로")
            show("moved", name, sources[attr], "->", new[attr], "(%s)" % note)
    for old_abs, _ in moves:
        remove_empty_dirs(os.path.dirname(old_abs), root)
    print("설정을 고쳤다: %s (노드 %d개, 옮긴 파일 %d개). 캔버스는 변경 안 함. 다음: diff"
          % (path, len(plan), len(moves)))


def cmd_rename(mcp, cfg, root, node_id, title):
    """캔버스 노드 제목(customName)과 설정의 customName 을 함께 바꾼다. 로컬 파일은 건드리지 않는다.

    캔버스 제목이 설정과 이미 다르면 (누가 캔버스에서 바꿈) 덮어쓰지 않고 멈춘다.
    캔버스를 바꾼 뒤 다시 읽어 확인하고, 확인된 경우에만 설정을 고친다.
    """
    entry = cfg["map"].get(node_id)
    if not entry:
        die("설정 map 에 노드 %s 가 없다 (`nodes` 로 id 확인)." % node_id)
    if not title or title != title.strip():
        die("새 제목이 비었거나 앞뒤에 공백이 있다: %r" % title)
    _, nodes = read_graph(mcp, cfg["canvas"])
    if node_id not in nodes:
        die("캔버스에 노드 %s 가 없다 (missing)." % node_id)
    old = canvas_name(nodes[node_id])
    if old != entry[NAME_KEY]:
        die("캔버스 제목 %r 이 설정의 customName %r 과 이미 다르다. 아무것도 바꾸지 않았다. "
            "어느 쪽이 맞는지 확인하고 설정을 먼저 맞춘다." % (old, entry[NAME_KEY]))
    if old == title:
        print("바꿀 것 없음 (이미 그 제목이다)")
        return
    same = [other for other, node in nodes.items() if other != node_id and node.get("name") in SYNC_ATTRIBUTES
            and canvas_name(node).casefold() == title.casefold()]
    if same:
        die("다른 동기화 노드가 이미 이 제목을 쓴다 (대소문자 무시): %s. 아무것도 바꾸지 않았다." % ", ".join(same))
    set_title(mcp, cfg["canvas"], node_id, title)
    _, nodes = read_graph(mcp, cfg["canvas"])
    now = canvas_name(nodes.get(node_id, {}))
    if now != title:
        die("캔버스 제목을 확인하지 못했다 (지금 %r). 설정은 고치지 않았다." % now)
    entry[NAME_KEY] = title
    try:
        path = write_config(root, cfg)
    except OSError as e:
        die("캔버스 제목은 %r 로 바뀌었지만 설정을 쓰지 못했다 (%s). 설정의 %s customName 을 직접 %r 로 고친다."
            % (title, e, node_id, title))
    show("renamed", "%s(%s)" % (old or "(제목 없음)", node_id), "->", title)
    print("캔버스 제목과 설정을 고쳤다: %s. 로컬 파일은 그대로. 열린 캔버스 화면은 새로고침한다." % path)


# ---------- 실행 ----------
CONFIG_COMMANDS = {"diff": cmd_diff, "push": cmd_push, "doctor": cmd_doctor}  # 설정 파일이 필요한 명령


def cmd_default():
    """명령 없이 실행: 설정이 있으면 diff, 없으면 폴더 이름으로 프로젝트를 찾는다 (첫 설정의 1단계)."""
    if find_config():
        root, cfg = load_config()
        cmd_diff(connect(cfg.get("server", DEFAULT_SERVER), root), cfg, root)
        return
    folder = os.path.basename(os.getcwd())
    print("설정 파일이 없다 (첫 설정). 폴더 이름 %r 로 프로젝트를 찾는다:" % folder)
    mcp = connect(DEFAULT_SERVER, os.getcwd())
    cmd_projects(folder, mcp)
    print("다음: 캔버스 id 를 정한 뒤, 로컬 파일이 있으면 init <캔버스 id>, 빈 폴더면 init <캔버스 id> --pull --dry-run")


def run(args):
    command = args[0] if args else ""
    flags = [a for a in args[1:] if a.startswith("--")]
    rest = [a for a in args[1:] if not a.startswith("--")]
    if command in CONFIG_COMMANDS and len(args) == 1:
        root, cfg = load_config()
        CONFIG_COMMANDS[command](connect(cfg.get("server", DEFAULT_SERVER), root), cfg, root)
    elif command == "diff" and args[1:] == ["--all"]:
        root, cfg = load_config()
        cmd_diff(connect(cfg.get("server", DEFAULT_SERVER), root), cfg, root, show_same=True)
    elif command == "pull" and not rest and set(flags) <= {"--force"}:
        root, cfg = load_config()
        cmd_pull(connect(cfg.get("server", DEFAULT_SERVER), root), cfg, root, "--force" in flags)
    elif command == "move" and not flags and rest and len(rest) % 2 == 0:
        root, cfg = load_config()
        cmd_move(cfg, root, [(resolve_node(cfg, ref), dest) for ref, dest in zip(rest[::2], rest[1::2])])
    elif command == "rename" and not flags and len(rest) == 2:
        root, cfg = load_config()
        cmd_rename(connect(cfg.get("server", DEFAULT_SERVER), root), cfg, root, resolve_node(cfg, rest[0]), rest[1])
    elif not args:
        cmd_default()
    elif command == "nodes" and set(flags) <= {"--tree", "--preview"} and len(rest) <= 1:
        cmd_nodes(rest[0] if rest else None, "--tree" in flags, "--preview" in flags)
    elif command == "projects" and not flags:
        cmd_projects(" ".join(rest).strip())
    elif command == "canvases" and not flags and len(rest) == 1:
        cmd_canvases(rest[0])
    elif command == "init" and len(rest) in (1, 2) and (not flags or (
            "--pull" in flags and set(flags) <= {"--pull", "--keep-names", "--dry-run"})):
        cmd_init(rest[0], rest[1] if len(rest) == 2 else DEFAULT_SERVER, "--pull" in flags, "--keep-names" in flags,
                 "--dry-run" in flags)
    else:
        print(USAGE)
        sys.exit(2)


def main():
    try:
        run(sys.argv[1:])
    except urllib.error.HTTPError as e:  # URLError 의 하위 클래스라 먼저 잡는다
        hint = " — 토큰(PAT)이 만료됐거나 권한이 없다" if e.code in (401, 403) else ""
        die("canvas MCP 서버 응답 HTTP %d%s" % (e.code, hint))
    except urllib.error.URLError as e:
        die("canvas MCP 서버에 연결하지 못했다: %s" % e.reason)
    except RuntimeError as e:  # 서버가 돌려준 오류
        die("canvas MCP 오류: %s" % str(e)[:MAX_ERROR_CHARS])
    except UnicodeDecodeError as e:  # ValueError 의 하위 클래스라 먼저 잡는다
        die("UTF-8 로 읽지 못했다: %s" % str(e)[:MAX_ERROR_CHARS])
    except (ValueError, KeyError, TypeError, AttributeError) as e:  # JSON 이 아니거나 필드가 없는 응답
        die("canvas MCP 응답 형식이 예상과 다르다 (%s: %s)" % (type(e).__name__, str(e)[:MAX_ERROR_CHARS]))
    except OSError as e:  # 시간 초과, 파일 읽기 실패 등
        die("%s: %s" % (type(e).__name__, e))


if __name__ == "__main__":
    main()

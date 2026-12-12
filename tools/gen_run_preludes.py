#!/usr/bin/env python3
"""gen_run_preludes.py — 이어지는 예제의 '준비 코드'를 만들어 둔다.

이 책의 코드 블록은 앞 블록에서 만든 변수를 이어 쓰는 경우가 많다.
(예: 9장에서 A, w, V 를 만들고 다음 블록에서 그대로 쓴다)
웹에서는 블록 하나만 따로 실행하므로, 그런 블록은 앞의 블록들을 먼저
돌려 주어야 한다. 그 대응표가 run-preludes.json 이다.

    코드의 djb2-xor 해시(book.js 의 codeKey 와 같은 방식) -> 앞 블록들을 이어 붙인 코드

준비 코드는 꼭 필요한 만큼만 붙인다.

- 블록이 밖에서 가져와야 하는 이름(AST 분석)이 없으면 준비 코드를 붙이지
  않는다 — 이 책의 블록 대부분은 import 부터 다시 시작하는 자급자족 코드다.
- 이름이 필요하면 같은 .tex 파일의 앞 블록 중 그 이름을 참조(정의 포함)하는
  것들만 뒤에서부터 골라 담는다. 제자리 수정 같은 간접 의존까지 보수적으로
  포함하기 위해 '정의하는 블록'이 아니라 '참조하는 블록'을 기준으로 삼는다.
- 그래도 해결되지 않으면 옛 방식(앞 블록 전부)으로 되돌아간다.

    python3 tools/gen_run_preludes.py            # 생성 (+문법 자체 점검)
    python3 tools/gen_run_preludes.py --check    # 실제 실행 검증까지
                                                 # (실패하면 그 블록만 전체
                                                 #  프렐류드로 자동 복귀)

plotly 를 쓰는 tuvis 예제는 이 실행기에서 돌릴 수 없으므로
concept-codes.json 에 넣어 '설명을 돕는 개념 코드'로 표시한다.
"""
import ast
import builtins
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
TEX = Path(os.environ.get(
    "LA4CS_TEX",
    "~/Library/CloudStorage/OneDrive-개인/문서/YMKang_Work/저술_원고/선형대수/latex"
)).expanduser()
OUT = REPO / "docs" / "book"

PYCODE = re.compile(r"\\begin\{pycode\}\n(.*?)\\end\{pycode\}", re.S)

# 준비 코드와 이번에 실행할 코드의 경계.
# pyrunner.js 가 이 줄을 찾아 앞부분은 조용히 돌리고(출력·그림을 버린다)
# 뒷부분만 결과를 보여 준다. 독자에게도 어디까지가 준비 코드인지 알려 준다.
PRELUDE_MARK = "# ─────────── 여기까지는 앞 예제의 준비 코드입니다 ───────────"

# `from tuvis import *` 로 들어오는 이름들
TUVIS_NAMES = set()
_lau = TEX / "code" / "tuvis.py"
if _lau.exists():
    TUVIS_NAMES = {m for m in re.findall(r"^(?:def |)([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|\()",
                                           _lau.read_text(encoding="utf-8"), re.M)
                     if not m.startswith("_")}


def code_key(s: str) -> str:
    """book.js 의 codeKey 와 같은 djb2-xor 해시 (32비트, 36진수)."""
    h = 5381
    for chunk in s:
        h = ((h * 33) & 0xFFFFFFFF) ^ ord(chunk)
        h &= 0xFFFFFFFF
    # 36진수 문자열
    if h == 0:
        return "0"
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while h:
        out = digits[h % 36] + out
        h //= 36
    return out


def source_files():
    """원고의 본문 파일을 장 순서대로 돌려준다."""
    files = []
    for n in range(1, 14):
        d = TEX / "chapters" / f"ch{n:02d}"
        chfile = d / f"ch{n:02d}.tex"
        if not chfile.exists():
            continue
        order = re.findall(r"\\input\{chapters/ch\d\d/([a-z0-9]+)\.tex\}",
                           chfile.read_text(encoding="utf-8"))
        files += [d / f"{stem}.tex" for stem in order]
    files += [TEX / "backmatter" / f"{n}.tex" for n in
              ("appendix_a_setup", "appendix_b_tuvis", "appendix_c_reference")]
    return [f for f in files if f.exists()]


def not_runnable(body: str) -> bool:
    """이 실행기에서 돌릴 수 없는 코드인가?

    주피터 매직(%%writefile), 코랩 전용 코드, 그리고 kaleido(네이티브 바이너리)가
    필요한 그림 파일 저장(write_image, tuvis_render(save=...)).
    준비 코드에 섞이면 뒤따르는 블록까지 깨지므로 함께 걸러 낸다.
    대화형(plotly) 그림 자체는 실행할 수 있다 — pyrunner 가 micropip 으로 설치하고
    결과를 plotly.js 로 그린다.
    """
    return (body.lstrip().startswith("%%")        # 주피터 매직
            or "google.colab" in body             # 코랩 전용
            or "write_image" in body              # kaleido 필요
            or re.search(r"\btuvis_render\(\s*save\s*=", body) is not None)  # 위와 같다


def missing_imports(code: str) -> str:
    """블록이 쓰지만 import 하지 않은 것을 채워 주는 코드를 만든다.

    본문에서는 앞의 설명 흐름상 import 를 생략한 짧은 블록이 있다(주의 박스 등).
    지면에서는 문제가 없지만 웹에서는 그 블록만 따로 실행되므로 이름을 못 찾는다.
    """
    def lacks(use_pat, import_pat):
        """쓰기는 하는데 import 가 없거나 첫 사용보다 뒤에 있는가?"""
        u = re.search(use_pat, code)
        if not u:
            return False
        m = re.search(import_pat, code)
        return m is None or m.start() > u.start()

    need = []
    if lacks(r"\bnp\.", r"import numpy"):
        need.append("import numpy as np")
    if lacks(r"\bplt\.", r"import matplotlib"):
        need.append("import matplotlib.pyplot as plt")
    if lacks(r"\b(draw_\w+|tuvis_\w+|new_axes3?d?|new_matrix_axes|transform|show_matrix"
             r"|set_cam|setCam|animate_transform|UNIT_SQUARE|UNIT_CUBE|PALETTE)\b", r"(?:from|import)\s+tuvis\b"):
        need.append("from tuvis import *")
    return "\n".join(need) + "\n\n" if need else ""


def block_names(code: str):
    """(정의하는 이름, 쓰는 이름 전부, 밖에서 와야 하는 이름) 을 돌려준다.

    문법 오류(맥락 없는 발췌 등)면 (None, None, None).
    증강 대입(x += 1)의 대상은 읽기이기도 하므로 '쓰는 이름'에도 넣는다.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None, None, None
    assigned, used = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            used.add(node.target.id)
        if isinstance(node, ast.Name):
            (assigned if isinstance(node.ctx, ast.Store) else used).add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            assigned.add(node.name)
        elif isinstance(node, ast.arg):
            assigned.add(node.arg)
        elif isinstance(node, ast.alias):
            assigned.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            assigned.add(node.name)
    if "from tuvis import *" in code:
        assigned |= TUVIS_NAMES
    return assigned, used, used - assigned - set(dir(builtins))


def unresolved_names(code: str) -> set:
    """코드가 쓰지만 어디에도 정의되지 않은 이름을 찾는다.

    연습문제에는 \"이 코드의 잘못된 점을 찾으시오\" 처럼 앞뒤 맥락이 없는
    발췌가 있다. 그런 블록은 실행할 수 없으므로 미리 걸러 낸다.
    """
    _, _, ext = block_names(code)
    return ext if ext is not None else set()


def pick_prelude_blocks(earlier, need):
    """필요한 이름(need)을 해결하는 앞 블록들의 최소 목록을 고른다.

    뒤에서부터 보며 '필요한 이름을 참조하는' 블록을 담는다. 담긴 블록이
    또 밖에서 가져오는 이름은 필요 목록에 더한다. 해결 못 한 이름이 남으면
    None (호출 쪽에서 앞 블록 전부로 되돌아간다).
    """
    demand = set(need)
    chosen = []
    for body, assigned, used, ext in reversed(earlier):
        if assigned is None:            # 문법 오류 블록은 판단 불가
            return None
        if (assigned | used) & demand:
            chosen.append(body)
            demand |= ext
            demand -= assigned
    return None if demand else chosen[::-1]


def build_prelude(bodies, body):
    """고른 앞 블록들(bodies)로 준비 코드 문자열을 만든다.

    book.js 는 `pre + code` 로 그냥 이어 붙인다. 끝에 빈 줄을 두지 않으면
    앞 블록의 마지막 줄과 이 블록의 첫 줄이 한 줄로 붙어 SyntaxError 가 난다.
    """
    prev = "\n\n".join(bodies) + "\n" + PRELUDE_MARK + "\n\n"
    return missing_imports(prev + body) + prev


def exec_check(units, preludes, fallbacks):
    """준비 코드 + 블록을 실제로 실행해 본다 (--check).

    최소 선택이 놓친 의존(이름 분석 밖의 상태 공유 등)이 있으면 그 블록만
    옛 방식(앞 블록 전부)으로 되돌린다. 전체 방식으로도 실패하면 환경
    문제(파일·네트워크 등)로 보고 경고만 남긴다.
    """
    import contextlib
    import io

    os.environ.setdefault("MPLBACKEND", "Agg")
    sys.path.insert(0, str(TEX / "code"))          # from tuvis import *
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.show = lambda *a, **k: None
    except ImportError:
        pass
    try:
        import plotly.basedatatypes as pb
        pb.BaseFigure.show = lambda *a, **k: None  # tuvis_render() 무음화
    except ImportError:
        pass

    def run(src):
        ns = {"__name__": "__main__"}
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, "<web>", "exec"), ns)
        try:
            import matplotlib.pyplot as plt
            plt.close("all")
        except ImportError:
            pass

    reverted = envfail = 0
    for key, body, where in units:
        try:
            run(preludes.get(key, "") + body)
            continue
        except Exception as e:
            first = e
        if key in fallbacks:
            try:
                run(fallbacks[key] + body)
                preludes[key] = fallbacks[key]     # 최소 선택이 틀렸다 — 복귀
                reverted += 1
                print(f"  !! 전체 프렐류드로 복귀 {where}: {type(first).__name__}: {first}")
                continue
            except Exception:
                pass
        envfail += 1
        print(f"  ~~ 실행 불가(환경 문제로 추정) {where}: {type(first).__name__}: {first}")
    print(f"실행 검증 : {len(units)}개 중 복귀 {reverted}건, 환경 문제 {envfail}건")


def main():
    preludes = {}
    fallbacks = {}          # 최소 선택이 틀렸을 때를 위한 옛 방식(앞 블록 전부)
    concepts = []
    units = []              # (key, body, 위치) — --check 용
    n_blocks = 0
    n_self = n_min = n_full = 0

    for f in source_files():
        blocks = PYCODE.findall(f.read_text(encoding="utf-8"))
        n_blocks += len(blocks)
        earlier = []        # (body, assigned, used, external)
        for i, code in enumerate(blocks):
            body = code.strip("\n")
            if not_runnable(body):
                concepts.append(code_key(body))
                continue
            info = block_names(body)
            if not earlier:
                # 앞 블록이 없더라도 import 가 빠졌으면 그것만 채워 준다
                fix = missing_imports(body)
                if unresolved_names(fix + body):
                    concepts.append(code_key(body))  # 맥락 없는 발췌
                elif fix:
                    preludes[code_key(body)] = fix + PRELUDE_MARK + "\n\n"
                earlier.append((body, *info))
                continue

            key = code_key(body)
            full = build_prelude([e[0] for e in earlier], body)
            fix = missing_imports(body)
            assigned, used, need = block_names(fix + body)
            if need is None:
                # 문법 분석 불가(발췌 등) — 옛 방식대로 전부 붙인다
                preludes[key] = full
                n_full += 1
            elif not need:
                # 자급자족 — 준비 코드가 필요 없다 (빠진 import 만 채운다)
                if fix:
                    preludes[key] = fix + PRELUDE_MARK + "\n\n"
                fallbacks[key] = full
                n_self += 1
            else:
                chosen = pick_prelude_blocks(earlier, need)
                pre = None if chosen is None else build_prelude(chosen, body)
                if pre is None or unresolved_names(pre + body):
                    preludes[key] = full           # 분석이 못 미친 경우
                    n_full += 1
                elif len(chosen) < len(earlier):
                    preludes[key] = pre
                    fallbacks[key] = full          # --check 실패 시 복귀용
                    n_min += 1
                else:
                    preludes[key] = pre
                    n_full += 1
            units.append((key, body, f"{f.parent.name}/{f.name} 블록 {i + 1}"))
            earlier.append((body, *info))

    if "--check" in sys.argv:
        exec_check(units, preludes, fallbacks)

    (OUT / "run-preludes.json").write_text(
        json.dumps(preludes, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "concept-codes.json").write_text(
        json.dumps(sorted(set(concepts)), ensure_ascii=False, indent=1),
        encoding="utf-8")
    print(f"코드 블록 {n_blocks}개")
    print(f"  자급자족(준비 코드 없음) : {n_self}개")
    print(f"  필요한 앞 블록만 포함    : {n_min}개")
    print(f"  앞 블록 전부 포함        : {n_full}개")
    print(f"run-preludes.json  : {len(preludes)}개")
    print(f"concept-codes.json : {len(set(concepts))}개 (실행 대상 아님)")

    # 자체 점검 — book.js 는 `pre + code` 로 그냥 이어 붙인다.
    # 실제로 그렇게 붙여 문법이 성립하는지 확인한다.
    bad = 0
    for f in source_files():
        for i, code in enumerate(PYCODE.findall(f.read_text(encoding="utf-8"))):
            body = code.strip("\n")
            k = code_key(body)
            if k in set(concepts):
                continue
            joined = preludes.get(k, "") + body
            try:
                compile(joined, "<web>", "exec")
            except SyntaxError as e:
                bad += 1
                print(f"  !! 문법 오류 {f.name} 블록 {i + 1}: {e}")
    print("자체 점검 :", "통과" if bad == 0 else f"{bad}건 실패")


if __name__ == "__main__":
    main()

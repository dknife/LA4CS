#!/usr/bin/env python3
"""fig_manifest.json 의 장별 그림 수를 넘는 옛 figNN.svg 를 지운다.

그림 수가 줄었을 때(예: 손 TikZ 를 PNG 로 교체) 한 번 돌려 준다.
ch14(부록 B)는 build_figures.py 범위 밖이므로 건드리지 않는다.
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAN = REPO / "tools" / "fig_manifest.json"

man = json.loads(MAN.read_text(encoding="utf-8"))
removed = []
for d in sorted((REPO / "docs" / "book" / "img").glob("ch*")):
    ch = int(d.name[2:])
    if ch == 14:
        continue
    keep = man.get(str(ch), 0)
    for f in sorted(d.glob("fig*.svg")):
        n = int(re.match(r"fig(\d+)", f.stem).group(1))
        if n > keep:
            f.unlink()
            removed.append(str(f.relative_to(REPO)))

# 그림이 하나도 안 남은 장은 manifest 에서도 뺀다
for ch in [k for k, v in man.items() if v == 0 or k == "1"]:
    if ch == "1":
        man.pop("1", None)
MAN.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n",
               encoding="utf-8")

print(f"removed {len(removed)}")
for r in removed:
    print(" ", r)

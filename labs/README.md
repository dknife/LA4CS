# 실습 번들 — 쓸모 있는 선형대수 with NumPy

이 폴더는 책의 각 장 LAB 코드를 모아 둔 것입니다. 모든 그림은 `tuvis`
(대화형 plotly)로 그립니다.

## 설치가 필요 없는 길 (권장)

웹북에서 코드 블록의 **실행 버튼**을 누르면 아무 준비 없이 바로 돌아갑니다.
따라 해 보기만 할 거라면 이 폴더를 내려받을 필요도 없습니다.

> https://dknife.github.io/LA4CS/

## 내 컴퓨터에서 고치며 해 보려면 (최초 1회)

이 폴더에서 **딱 한 번**만 실행합니다.

```bash
pip install -e .
```

이 한 줄이 `tuvis.py`(단일 파일 라이브러리)를 파이썬에 등록합니다. 그 뒤로는
어느 장의 어느 파일에서든 경로를 건드릴 필요 없이 다음 한 줄로 끝납니다.

```python
from tuvis import *
```

`ModuleNotFoundError: No module named 'tuvis'` 도, `sys.path` 조작도, 드라이브
마운트도 없습니다.

## 실습 실행

장별 파일을 그대로 실행하면 각 LAB 의 그림이 브라우저 탭으로 뜹니다.

```bash
python ch03.py
```

주피터·VS Code 를 쓴다면 이 폴더를 열고 블록을 한 칸씩 실행하는 방식이 학습에
더 잘 맞습니다.

## 필요한 것

- 파이썬 3.10 이상
- numpy · plotly · matplotlib (`pip install -e .` 가 함께 설치)

---
이 폴더의 `chNN.py` 와 `tuvis.py` 는 **원고에서 자동 생성**됩니다
(`latex/make_labs.py`). 직접 고치지 마세요.

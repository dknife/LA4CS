# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제2장 LAB
#  대규모 배열을 다루는 고성능 넘파이
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch02/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 리스트와 배열의 차이를 확인하시오.
# ---------------------------------------------------------------------

import numpy as np

L = [1, 2, 3]
A = np.array([1., 2., 3.])

print('list  * 2 :', L * 2)      # 반복
print('array * 2 :', A * 2)      # 각 원소에 곱셈
print('list  + L :', L + L)      # 이어 붙이기
print('array + A :', A + A)      # 성분별 덧셈

# ---------------------------------------------------------------------
#  2. 성적표를 행렬로 다루어 보자.
# ---------------------------------------------------------------------

import numpy as np

S = np.array([[85., 92., 78.],
              [90., 88., 95.],
              [76., 80., 70.],
              [65., 71., 88.],
              [92., 95., 91.]])

print('과목별 평균 :', S.mean(axis=0))
print('학생별 평균 :', S.mean(axis=1))
print('가산 후 최고점 :', (S + 5).max())
print('90점 이상 개수 :', (S >= 90).sum())

# ---------------------------------------------------------------------
#  3. 브로드캐스팅으로 곱셈표를 만들어 보자.
# ---------------------------------------------------------------------

import numpy as np

row = np.arange(1, 10)              # shape (9,)
col = row.reshape(9, 1)             # shape (9, 1)
table = col * row                   # 브로드캐스팅 -> (9, 9)

print(table)
print('shape :', table.shape)

# ---------------------------------------------------------------------
#  4. 만든 도구를 시험하시오.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

P = np.array([[3., 1.], [1., 3.], [-2., -1.]])

ax = tuvis_start(xlim=(-4, 4), ylim=(-4, 4))
draw_polygon(ax, P, color='skyblue', alpha=0.3)
draw_vectors(ax, P, labels=['a', 'b', 'c'])
draw_points(ax, P, color='black', s=25)
tuvis_render()

# ---------------------------------------------------------------------
#  5. 행렬을 그림으로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(42)
M = rng.normal(0, 1, (5, 5))

ax1, ax2 = tuvis_start('matrix', ncols=2)
show_matrix(ax1, M, title='M')
show_matrix(ax2, M.T, title='M.T')
tuvis_render()

# ---------------------------------------------------------------------
#  6. 벡터화의 위력을 직접 재어 보자.
# ---------------------------------------------------------------------

import numpy as np
import time
import math

N = 1_000_000
x = np.linspace(0, 2 * np.pi, N)

start = time.time()
y1 = [math.sin(v) for v in x]        # 파이썬 반복문
t1 = time.time() - start

start = time.time()
y2 = np.sin(x)                        # 유니버설 함수
t2 = time.time() - start

print(f'loop      : {t1:.3f} sec')
print(f'vectorized: {t2:.3f} sec')
print(f'speedup   : {t1 / t2:.1f}x')
print('같은 결과인가 :', np.allclose(y1, y2))

# ---------------------------------------------------------------------
#  7. 대각 성분만 남기고 지워 보자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(0)
A = rng.integers(1, 10, (6, 6))

D = np.diag(np.diag(A))     # 대각 성분을 뽑아(1차원) 다시 대각행렬로
print(D)

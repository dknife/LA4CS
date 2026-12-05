# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제3장 LAB
#  선형대수의 기본 자료: 스칼라, 벡터, 행렬
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch03/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 벡터를 두 얼굴로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

V = np.array([[3., 1.], [1., 3.], [-2., 2.],
              [-3., -1.], [0., -3.], [2., -2.]])

ax1, ax2 = tuvis_start(lim=(-4, 4), ncols=2,
                       titles=['vectors as arrows', 'vectors as points'])

draw_vectors(ax1, V)
draw_points(ax2, V, color='crimson', size=6)
tuvis_render()

# ---------------------------------------------------------------------
#  2. 성분 분해를 그림으로 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

v = np.array([4., 3.])
e1 = np.array([1., 0.])
e2 = np.array([0., 1.])

ax = tuvis_start(lim=(-1, 5))
# e1을 4번 이어 붙이기
for k in range(4):
    draw_vector(ax, e1, origin=k * e1, color='crimson', width=0.008)
# 그 끝에서 e2를 3번 이어 붙이기
for k in range(3):
    draw_vector(ax, e2, origin=4 * e1 + k * e2, color='royalblue', width=0.008)
draw_vector(ax, v, color='seagreen', label='v = 4e1 + 3e2')
tuvis_render()

# ---------------------------------------------------------------------
#  3. 데이터 행렬을 산점도로 그리자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(42)
height = rng.normal(168, 8, 10)          # 평균 168, 표준편차 8
weight = 0.9 * (height - 100) + rng.normal(0, 4, 10)
X = np.column_stack([height, weight])    # (10, 2) 데이터 행렬

print('shape :', X.shape)
print('평균  :', X.mean(axis=0))

ax = tuvis_start(xlim=(150, 190), ylim=(40, 90),
                 xlabel='height (cm)', ylabel='weight (kg)')
draw_points(ax, X, color='steelblue', size=5, label='people')
draw_points(ax, X.mean(axis=0).reshape(1, 2), color='crimson',
            size=20, label='mean')
tuvis_render()

# ---------------------------------------------------------------------
#  4. 전치가 무슨 일을 하는지 눈으로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.arange(15).reshape(3, 5).astype(float)

ax1, ax2 = tuvis_start('matrix', ncols=2)
show_matrix(ax1, A, fmt='{:.0f}', title='A (3x5)')
show_matrix(ax2, A.T, fmt='{:.0f}', title='A.T (5x3)')

print('A[1, 3]   =', A[1, 3])
print('A.T[3, 1] =', A.T[3, 1])    # 같은 값
tuvis_render()

# ---------------------------------------------------------------------
#  5. 특별한 행렬을 만들어 보자.
# ---------------------------------------------------------------------

import numpy as np

print('단위행렬:\n', np.eye(4))
print('대각행렬:\n', np.diag([1., 2., 3., 4.]))
print('상삼각  :\n', np.triu(np.ones((4, 4))))
print('하삼각  :\n', np.tril(np.ones((4, 4))))
print('영행렬  :\n', np.zeros((2, 3)))

# ---------------------------------------------------------------------
#  6. 대칭행렬을 만들고 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(1)
M = rng.normal(0, 1, (4, 4))
S = (M + M.T) / 2
print('대칭인가 :', np.allclose(S, S.T))

# 네 도시의 좌표로부터 거리 행렬 만들기
cities = np.array([[0., 0.], [3., 4.], [6., 0.], [3., -4.]])
diff = cities[:, None, :] - cities[None, :, :]     # (4, 4, 2)
D = np.sqrt((diff ** 2).sum(axis=2))               # (4, 4)
print('거리 행렬:\n', np.round(D, 2))
print('대칭인가 :', np.allclose(D, D.T))

# ---------------------------------------------------------------------
#  7. 이미지도 행렬이다.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

# 8x8 체스판 무늬 만들기 (반복문 없이)
i = np.arange(8).reshape(8, 1)
j = np.arange(8).reshape(1, 8)
board = (i + j) % 2                      # 브로드캐스팅

# 왼쪽 위에 대각선 하나 그리기
board = board.astype(float)
board[np.arange(8), np.arange(8)] = 0.5

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3.6))
ax1.imshow(board, cmap='gray'); ax1.set_title('board')
ax2.imshow(board.T, cmap='gray'); ax2.set_title('board.T')
plt.tight_layout(); plt.show()

# ---------------------------------------------------------------------
#  8. 3차원 벡터를 눈으로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

V = np.array([[2., 1., 0.5], [-1., 2., 1.5], [0.5, -1., 2.]])

ax = tuvis_start('3d', xlim=(-2, 3), ylim=(-2, 3), zlim=(-1, 3),
                 cam=(1.59, 1.12, 0.79))     # cam: 보는 각도
draw_vectors(ax, V, labels=['a', 'b', 'c'])
draw_points(ax, V, color='black', size=5)
tuvis_render()

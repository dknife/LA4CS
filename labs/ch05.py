# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제5장 LAB
#  행렬을 다루는 기본적인 연산
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch05/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 행렬 곱을 세 가지 방법으로 계산하자.
# ---------------------------------------------------------------------

import numpy as np

A = np.array([[1., 2., 3.], [4., 5., 6.]])
B = np.array([[7., 8.], [9., 10.], [11., 12.]])

# ① 정의대로
C1 = np.zeros((2, 2))
for i in range(2):
    for j in range(2):
        C1[i, j] = A[i, :] @ B[:, j]

# ② 열 단위로
C2 = np.column_stack([A @ B[:, j] for j in range(2)])

# ③ 랭크-1 조각의 합
C3 = sum(np.outer(A[:, k], B[k, :]) for k in range(3))

print(np.allclose(C1, A @ B), np.allclose(C2, A @ B), np.allclose(C3, A @ B))

# ---------------------------------------------------------------------
#  2. 교환법칙이 깨지는 것을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(42)
count = 0
for _ in range(100):
    A = rng.normal(0, 1, (3, 3))
    B = rng.normal(0, 1, (3, 3))
    if np.allclose(A @ B, B @ A):
        count += 1
print('교환법칙이 성립한 횟수 :', count)

# 그러나 다음 경우에는 항상 성립한다
A = rng.normal(0, 1, (3, 3))
print('A와 I  :', np.allclose(A @ np.eye(3), np.eye(3) @ A))
print('A와 2A :', np.allclose(A @ (2 * A), (2 * A) @ A))
print('대각행렬끼리:', np.allclose(np.diag([1., 2., 3.]) @ np.diag([4., 5., 6.]),
                                  np.diag([4., 5., 6.]) @ np.diag([1., 2., 3.])))

# ---------------------------------------------------------------------
#  3. 행렬의 열이 기저의 상(image)임을 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1.5, -0.5], [0.5, 1.2]])
e1, e2 = np.eye(2)

print('A @ e1 :', A @ e1, ' A의 0열 :', A[:, 0])
print('A @ e2 :', A @ e2, ' A의 1열 :', A[:, 1])

fig, ax = new_axes(xlim=(-2, 3), ylim=(-2, 3))
draw_grid(ax, None, n=2, color='lightgray')
draw_grid(ax, A, n=2, color='steelblue')
draw_vector(ax, e1, color='lightcoral', width=0.010)
draw_vector(ax, e2, color='lightskyblue', width=0.010)
draw_vector(ax, A[:, 0], color='crimson', label='A e1')
draw_vector(ax, A[:, 1], color='royalblue', label='A e2')
fig.show()

# ---------------------------------------------------------------------
#  4. 변환을 이어 붙여 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def rot(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), -np.sin(t)],
                     [np.sin(t),  np.cos(t)]])

R = rot(30)
S = np.diag([2.0, 0.5])
shape = np.array([[0., 0.], [2., 0.], [2., 1.], [0., 1.]])

fig, axes = new_axes(xlim=(-2, 5), ylim=(-2, 3), ncols=3)
for ax, M, t in [(axes[0], np.eye(2), 'original'),
                 (axes[1], R @ S, 'R @ S'),
                 (axes[2], S @ R, 'S @ R')]:
    draw_polygon(ax, shape, color='lightgray', alpha=0.4)
    draw_polygon(ax, transform(M, shape), color='crimson', alpha=0.45)
    ax.set_title(t, fontsize=10)
fig.show()

# ---------------------------------------------------------------------
#  5. 신경망 두 층을 계산해 보자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(0)
x = np.array([0.5, -1.2, 2.0, 0.3])          # 입력 (4,)
W1 = rng.normal(0, 0.5, (4, 3))              # 1층 가중치
b1 = np.zeros(3)
W2 = rng.normal(0, 0.5, (3, 2))              # 2층 가중치
b2 = np.zeros(2)

h = np.maximum(0, x @ W1 + b1)               # ReLU
y = h @ W2 + b2

print('은닉층 :', np.round(h, 3))
print('출력   :', np.round(y, 3))

# 활성화 함수를 빼면 두 층이 한 층으로 합쳐진다
W_combined = W1 @ W2
print('합쳐진 가중치 shape :', W_combined.shape)
print('같은 결과인가 :', np.allclose(x @ W1 @ W2, x @ W_combined))

# ---------------------------------------------------------------------
#  6. 큰 행렬 곱의 비용을 재어 보자.
# ---------------------------------------------------------------------

import numpy as np
import time

for n in [200, 400, 800]:
    A = np.random.rand(n, n)
    B = np.random.rand(n, n)
    start = time.time()
    A @ B
    print(f'n={n:4d} : {time.time() - start:.4f} sec')

# ---------------------------------------------------------------------
#  7. 전치의 순서 규칙을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(3)
A = rng.normal(0, 1, (2, 3))
B = rng.normal(0, 1, (3, 4))
C = rng.normal(0, 1, (4, 5))

print(np.allclose((A @ B @ C).T, C.T @ B.T @ A.T))
print('(ABC).T shape :', (A @ B @ C).T.shape)

# ---------------------------------------------------------------------
#  8. 행렬이 3차원 공간을 어떻게 바꾸는지 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1.0, 0.6, 0.0],
              [0.0, 1.0, 0.5],
              [0.4, 0.0, 1.0]])

fig, ax = new_axes3d(xlim=(-0.5, 2.5), ylim=(-0.5, 2.5), zlim=(-0.5, 2.5))
draw_points(ax, UNIT_CUBE, color='lightgray', size=5)        # 변환 전
draw_points(ax, transform(A, UNIT_CUBE), color='crimson', size=5)
for j, c in enumerate(['crimson', 'seagreen', 'royalblue']):
    draw_vector(ax, A[:, j], color=c, label=f'A e{j + 1}')
setCam(ax, (1.59, 1.12, 0.79))
fig.show()

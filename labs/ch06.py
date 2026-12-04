# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제6장 LAB
#  역행렬: 되돌리는 변환
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch06/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 22 역행렬 함수를 직접 만들자.
# ---------------------------------------------------------------------

import numpy as np

def inv2x2(A):
    """2x2 행렬의 역행렬을 공식으로 구한다."""
    (a, b), (c, d) = A
    det = a * d - b * c
    if np.isclose(det, 0):
        raise ValueError('특이행렬이므로 역행렬이 없습니다')
    return np.array([[d, -b], [-c, a]]) / det

A = np.array([[4., 7.], [2., 6.]])
print(inv2x2(A))
print('넘파이와 일치 :', np.allclose(inv2x2(A), np.linalg.inv(A)))

try:
    inv2x2(np.array([[1., 2.], [2., 4.]]))
except ValueError as e:
    print('예상된 오류 :', e)

# ---------------------------------------------------------------------
#  2. 역행렬로 방정식을 풀고 검산하자.
# ---------------------------------------------------------------------

import numpy as np

A = np.array([[3., 2., -1.],
              [1., -1., 2.],
              [2., 3., 1.]])
b = np.array([10., -1., 13.])

x = np.linalg.solve(A, b)
print('해     :', np.round(x, 6))
print('검산   :', np.allclose(A @ x, b))
print('det(A) :', np.linalg.det(A))

# ---------------------------------------------------------------------
#  3. inv와 solve의 속도를 비교하자.
# ---------------------------------------------------------------------

import numpy as np
import time

rng = np.random.default_rng(0)
for n in [100, 500, 1000]:
    A = rng.normal(0, 1, (n, n)) + n * np.eye(n)   # 잘 조건화된 행렬
    b = rng.normal(0, 1, n)

    t0 = time.time(); x1 = np.linalg.inv(A) @ b; t1 = time.time() - t0
    t0 = time.time(); x2 = np.linalg.solve(A, b); t2 = time.time() - t0

    print(f'n={n:5d}  inv:{t1:.4f}s  solve:{t2:.4f}s  '
          f'err_inv={np.linalg.norm(A @ x1 - b):.2e}  '
          f'err_solve={np.linalg.norm(A @ x2 - b):.2e}')

# ---------------------------------------------------------------------
#  4. 역행렬을 그림으로 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1.5, 0.8],
              [-0.4, 1.1]])
Ainv = np.linalg.inv(A)

house = np.array([[0., 0.], [2., 0.], [2., 1.5], [1., 2.5], [0., 1.5]])

fig, axes = new_axes(xlim=(-2, 5), ylim=(-2, 4), ncols=3)
shapes = [house, transform(A, house), transform(Ainv, transform(A, house))]
titles = ['original', 'after A', 'after A then A inverse']
for ax, P, t in zip(axes, shapes, titles):
    draw_polygon(ax, P, color='crimson', alpha=0.45)
    ax.set_title(t, fontsize=10)

print('완전히 복원되었는가 :',
      np.allclose(transform(Ainv, transform(A, house)), house))
fig.show()

# ---------------------------------------------------------------------
#  5. 특이행렬의 붕괴를 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(1)
P = rng.uniform(-2, 2, (400, 2))

fig, axes = new_axes(xlim=(-8, 8), ylim=(-10, 10), ncols=4)
for ax, eps in zip(axes, [1.0, 0.4, 0.1, 0.0]):
    A = np.array([[1., 2.], [2., 4. + eps]])
    draw_points(ax, transform(A, P), color='steelblue', s=5)
    ax.set_title(f'det = {np.linalg.det(A):.2f}', fontsize=10)
fig.show()

# ---------------------------------------------------------------------
#  6. 역행렬의 순서 규칙을 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[2., 0.], [0., 1.]])        # 가로 2배
B = np.array([[1., 1.], [0., 1.]])        # 전단
shape = np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.]])

AB = A @ B
correct = np.linalg.inv(B) @ np.linalg.inv(A)
wrong = np.linalg.inv(A) @ np.linalg.inv(B)

fig, axes = new_axes(xlim=(-1, 4), ylim=(-1, 3), ncols=3)
for ax, M, t in [(axes[0], AB, 'A@B applied'),
                 (axes[1], correct @ AB, 'undo with B_inv @ A_inv'),
                 (axes[2], wrong @ AB, 'undo with A_inv @ B_inv (wrong)')]:
    draw_polygon(ax, shape, color='lightgray', alpha=0.4)
    draw_polygon(ax, transform(M, shape), color='crimson', alpha=0.45)
    ax.set_title(t, fontsize=9)
fig.show()

# ---------------------------------------------------------------------
#  7. 직교행렬의 역행렬이 전치임을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

def rot(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), -np.sin(t)],
                     [np.sin(t),  np.cos(t)]])

for deg in [0, 30, 45, 90, 137, 250]:
    R = rot(deg)
    ok = np.allclose(np.linalg.inv(R), R.T)
    print(f'{deg:4d} deg : inv == T ? {ok}, det = {np.linalg.det(R):.6f}')

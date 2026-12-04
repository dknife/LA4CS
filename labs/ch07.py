# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제7장 LAB
#  행렬식과 선형변환
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch07/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 행렬식이 넓이임을 수치로 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def area_by_sampling(poly, n=400_000, seed=0):
    """다각형 안에 있는 표본점의 비율로 넓이를 추정한다."""
    rng = np.random.default_rng(seed)
    lo, hi = poly.min(axis=0), poly.max(axis=0)
    P = rng.uniform(lo, hi, (n, 2))
    # 볼록다각형 내부 판정: 모든 변에 대해 같은 쪽에 있는가
    inside = np.ones(n, dtype=bool)
    m = len(poly)
    for k in range(m):
        e = poly[(k + 1) % m] - poly[k]              # 변 벡터
        r = P - poly[k]
        cross = e[0] * r[:, 1] - e[1] * r[:, 0]      # 2차원 외적
        inside &= (cross >= 0)
    return np.prod(hi - lo) * inside.mean()

A = np.array([[3., 1.], [1., 2.]])
before = area_by_sampling(UNIT_SQUARE)
after = area_by_sampling(transform(A, UNIT_SQUARE))

print(f'변환 전 넓이 : {before:.4f}')
print(f'변환 후 넓이 : {after:.4f}')
print(f'비율         : {after / before:.4f}')
print(f'det(A)       : {np.linalg.det(A):.4f}')

# ---------------------------------------------------------------------
#  2. 여인자 전개를 손으로 따라가자.
# ---------------------------------------------------------------------

import numpy as np

A = np.array([[2., -1., 3.],
              [1.,  4., 0.],
              [5.,  2., -2.]])

def minor(A, i, j):
    return np.delete(np.delete(A, i, axis=0), j, axis=1)

def det2(M):
    return M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]

row0 = sum((-1) ** j * A[0, j] * det2(minor(A, 0, j)) for j in range(3))
col1 = sum((-1) ** (i + 1) * A[i, 1] * det2(minor(A, i, 1)) for i in range(3))

print('1행 전개 :', row0)
print('2열 전개 :', col1)
print('넘파이   :', np.linalg.det(A))

# ---------------------------------------------------------------------
#  3. 행렬식이 0이 되는 순간을 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

fig, axes = new_axes(xlim=(-3, 3), ylim=(-3, 3), ncols=5)
for ax, t in zip(axes, [2.0, 1.0, 0.0, -1.0, -2.0]):
    A = np.array([[1., 1.], [1., 1. + t]])
    draw_polygon(ax, transform(A, UNIT_SQUARE), color='crimson', alpha=0.5)
    draw_vector(ax, A[:, 0], color='darkred', width=0.015)
    draw_vector(ax, A[:, 1], color='navy', width=0.015)
    ax.set_title(f't={t}, det={np.linalg.det(A):.1f}', fontsize=9)
fig.show()

# ---------------------------------------------------------------------
#  4. 회전은 넓이를 바꾸지 않는다.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def rot(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), -np.sin(t)],
                     [np.sin(t),  np.cos(t)]])

shape = np.array([[0., 0.], [2., 0.], [2., 1.], [1., 1.5], [0., 1.]])

fig, ax = new_axes(xlim=(-3, 3), ylim=(-3, 3), figsize=(5, 5))
for deg in range(0, 360, 45):
    draw_polygon(ax, transform(rot(deg), shape),
                 color=PALETTE[(deg // 45) % len(PALETTE)], alpha=0.25)
fig.show()

print([round(np.linalg.det(rot(d)), 12) for d in range(0, 360, 45)])

# ---------------------------------------------------------------------
#  5. 44 이상에서 알고리즘의 차이를 체감하자.
# ---------------------------------------------------------------------

import numpy as np
import time

def det_cofactor(A):
    n = A.shape[0]
    if n == 1:
        return A[0, 0]
    if n == 2:
        return A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0]
    return sum((-1) ** j * A[0, j] *
               det_cofactor(np.delete(np.delete(A, 0, 0), j, 1))
               for j in range(n))

rng = np.random.default_rng(0)
for n in [7, 8, 9]:
    A = rng.normal(0, 1, (n, n))
    t0 = time.time(); det_cofactor(A); tc = time.time() - t0
    t0 = time.time(); np.linalg.det(A); tn = time.time() - t0
    print(f'n={n}: 여인자 {tc:8.4f}s, 넘파이 {tn:.6f}s, 비율 {tc/tn:.0f}배')

# ---------------------------------------------------------------------
#  6. 3차원 부피를 확인하자.
# ---------------------------------------------------------------------

import numpy as np

a = np.array([2., 1., 0.])
b = np.array([0., 3., 1.])
c = np.array([1., 0., 4.])

M = np.column_stack([a, b, c])
print('det        :', np.linalg.det(M))
print('삼중적     :', a @ np.cross(b, c))
print('부피(절댓값):', abs(np.linalg.det(M)))

# 세 벡터가 한 평면에 있으면 부피는 0
d = a + b                      # a, b의 조합이므로 같은 평면
print('평면 위 :', np.linalg.det(np.column_stack([a, b, d])))

# ---------------------------------------------------------------------
#  7. 선형성을 확인하는 함수를 만들자.
# ---------------------------------------------------------------------

import numpy as np

def is_linear(f, dim=2, trials=20, seed=0):
    """f가 선형변환의 두 조건을 만족하는지 무작위로 검사한다."""
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        u, v = rng.normal(0, 1, (2, dim))
        c = rng.normal()
        if not np.allclose(f(u + v), f(u) + f(v)):
            return False
        if not np.allclose(f(c * u), c * f(u)):
            return False
    return True

A = np.array([[1., 2.], [3., 4.]])
print('행렬 곱          :', is_linear(lambda x: A @ x))
print('상수항 추가      :', is_linear(lambda x: A @ x + np.array([1., 1.])))
print('성분별 제곱      :', is_linear(lambda x: x ** 2))
print('첫 성분만 남기기 :', is_linear(lambda x: np.array([x[0], 0.])))

# ---------------------------------------------------------------------
#  8. 행렬식이 부피임을 3차원에서 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

M = np.array([[1.2, 0.4, 0.2],
              [0.3, 1.4, 0.1],
              [0.1, 0.2, 1.6]])

fig, ax = new_axes3d(xlim=(-0.3, 2.2), ylim=(-0.3, 2.2), zlim=(-0.3, 2.2))
draw_matrix(ax, M, label='M')
setCam(ax, (1.67, 1.05, 0.72))
fig.show()

print('부피 = |det M| =', round(abs(np.linalg.det(M)), 4))

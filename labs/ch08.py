# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제8장 LAB
#  선형방정식의 풀이
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch08/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 소거 과정을 단계별로 출력하자.
# ---------------------------------------------------------------------

import numpy as np

def show_elimination(A, b):
    Ab = np.column_stack([np.asarray(A, float), np.asarray(b, float)])
    n = len(b)
    print('시작:\n', Ab, '\n')
    for k in range(n):
        for i in range(k + 1, n):
            f = Ab[i, k] / Ab[k, k]
            Ab[i] -= f * Ab[k]
            print(f'R{i+1} <- R{i+1} - ({f:.3f}) R{k+1}')
        print(np.round(Ab, 4), '\n')
    return Ab

A = np.array([[2., 1., -1.],
              [-3., -1., 2.],
              [-2., 1., 2.]])
b = np.array([8., -11., -3.])
show_elimination(A, b)
print('넘파이 해 :', np.linalg.solve(A, b))

# ---------------------------------------------------------------------
#  2. 소거 과정을 그림으로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(1)
A = rng.normal(0, 1, (6, 6))
b = rng.normal(0, 1, 6)
Ab = np.column_stack([A, b])

snaps = [Ab.copy()]
for k in range(6):
    for i in range(k + 1, 6):
        Ab[i] -= (Ab[i, k] / Ab[k, k]) * Ab[k]
    snaps.append(Ab.copy())

fig, axes = new_matrix_axes(ncols=4)
for ax, idx in zip(axes, [0, 2, 4, 6]):
    show_matrix(ax, snaps[idx], fmt='', title=f'after col {idx}')
fig.show()

# ---------------------------------------------------------------------
#  3. 해가 없는 경우와 무수히 많은 경우를 만들어 보자.
# ---------------------------------------------------------------------

import numpy as np

def classify(A, b):
    A = np.asarray(A, float); b = np.asarray(b, float)
    r = np.linalg.matrix_rank(A)
    ra = np.linalg.matrix_rank(np.column_stack([A, b]))
    n = A.shape[1]
    if r < ra:
        return f'해 없음 (rank A={r}, rank [A|b]={ra})'
    if r == n:
        return f'유일한 해 (rank={r}=n)'
    return f'무수히 많음 (자유변수 {n-r}개)'

cases = [
    (np.array([[1., 1.], [1., -1.]]), np.array([5., 1.])),
    (np.array([[1., 2.], [2., 4.]]), np.array([3., 6.])),
    (np.array([[1., 2.], [2., 4.]]), np.array([3., 7.])),
    (np.array([[1., 1., 1.], [0., 1., 2.]]), np.array([6., 8.])),
]
for A, b in cases:
    print(classify(A, b))

# ---------------------------------------------------------------------
#  4. 영공간을 직접 찾아보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[2., 4.],
              [1., 2.]])

# A @ (x, y) = 0 -> 2x + 4y = 0 -> x = -2y
v = np.array([-2., 1.])
print('A @ v :', A @ v)

# 영공간 위의 여러 점이 모두 원점으로 가는지 확인
for c in [-2, -1, 0.5, 3]:
    print(f'{c}v -> ', A @ (c * v))

fig, (ax1, ax2) = new_axes(xlim=(-5, 5), ylim=(-5, 5), ncols=2)

t = np.linspace(-2, 2, 40)
line = np.column_stack([-2 * t, t])           # 영공간 직선
draw_points(ax1, line, color='crimson', s=12)
ax1.set_title('null space (before)')
draw_points(ax2, transform(A, line), color='crimson', s=40)
ax2.set_title('all collapsed to origin')
fig.show()

# ---------------------------------------------------------------------
#  5. LU 분해를 만들고 재사용하자.
# ---------------------------------------------------------------------

import numpy as np

def lu_decompose(A):
    A = np.asarray(A, float).copy()
    n = A.shape[0]
    L, U = np.eye(n), A.copy()
    for k in range(n):
        for i in range(k + 1, n):
            L[i, k] = U[i, k] / U[k, k]
            U[i] -= L[i, k] * U[k]
    return L, U

def lu_solve(L, U, b):
    n = len(b)
    y = np.zeros(n)
    for i in range(n):
        y[i] = b[i] - L[i, :i] @ y[:i]         # L의 대각은 1
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - U[i, i+1:] @ x[i+1:]) / U[i, i]
    return x

rng = np.random.default_rng(5)
A = rng.normal(0, 1, (4, 4)) + 4 * np.eye(4)
L, U = lu_decompose(A)                          # 딱 한 번

for k in range(5):
    b = rng.normal(0, 1, 4)
    x = lu_solve(L, U, b)
    print(f'b{k}: 검산 {np.allclose(A @ x, b)}')

# ---------------------------------------------------------------------
#  6. 피벗팅의 효과를 확인하자.
# ---------------------------------------------------------------------

import numpy as np

def solve_pivot(A, b, pivot=True):
    Ab = np.column_stack([np.asarray(A, float), np.asarray(b, float)])
    n = len(b)
    for k in range(n):
        if pivot:
            p = k + np.argmax(np.abs(Ab[k:, k]))
            Ab[[k, p]] = Ab[[p, k]]
        for i in range(k + 1, n):
            Ab[i] -= (Ab[i, k] / Ab[k, k]) * Ab[k]
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (Ab[i, -1] - Ab[i, i+1:n] @ x[i+1:]) / Ab[i, i]
    return x

for eps in [1e-4, 1e-8, 1e-16]:
    A = np.array([[eps, 1.], [1., 1.]])
    b = np.array([1. + eps, 2.])
    xp = solve_pivot(A, b, pivot=True)
    xn = solve_pivot(A, b, pivot=False)
    print(f'eps={eps:8.0e}  피벗O={np.round(xp,6)}  피벗X={np.round(xn,6)}')

# ---------------------------------------------------------------------
#  7. 큰 시스템을 풀어 보자.
# ---------------------------------------------------------------------

import numpy as np
import time

rng = np.random.default_rng(0)
n = 500
A = rng.normal(0, 1, (n, n)) + n * np.eye(n)     # 대각우세 -> 안정적
b = rng.normal(0, 1, n)

t0 = time.time(); x1 = solve_pivot(A, b); t1 = time.time() - t0
t0 = time.time(); x2 = np.linalg.solve(A, b); t2 = time.time() - t0

print(f'직접 구현 : {t1:.3f}s, 잔차 {np.linalg.norm(A @ x1 - b):.2e}')
print(f'넘파이    : {t2:.3f}s, 잔차 {np.linalg.norm(A @ x2 - b):.2e}')
print(f'속도 차이 : {t1 / t2:.0f}배')

# ---------------------------------------------------------------------
#  8. 열공간과 영공간을 3차원에서 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1., 2., 3.],
              [2., 4., 6.],
              [1., 1., 2.]])          # 랭크 2

fig, ax = new_axes3d(xlim=(-4, 4), ylim=(-4, 4), zlim=(-4, 4))
n = np.cross(A[:, 0], A[:, 2])        # 열공간(평면)의 법선
draw_plane(ax, [0, 0, 0], n, r=3.4, alpha=0.3, show_normal=False)
draw_vector(ax, A[:, 0], color='crimson', label='a1')
draw_vector(ax, A[:, 2], color='seagreen', label='a3')

v = np.array([1., 1., -1.])           # A v = 0
draw_line(ax, -2.2 * v, 2.2 * v, kind='line', color='royalblue', scale=1.0)
draw_text(ax, [2.4, 2.4, -2.4], 'Nul(A)', color='royalblue')
setCam(ax, (1.0, -1.6, 0.92))
fig.show()

print('rank  :', np.linalg.matrix_rank(A))
print('A @ v :', A @ v)

# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제10장 LAB
#  행렬의 대각화
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch10/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 고유값 분해를 만들고 검증하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(0)
A = rng.normal(0, 1, (4, 4))
w, V = np.linalg.eig(A)
Lam = np.diag(w)

print('A == V Lam inv(V) :',
      np.allclose(A, V @ Lam @ np.linalg.inv(V)))
print('inv(V) A V == Lam :',
      np.allclose(np.linalg.inv(V) @ A @ V, Lam))
print('V의 조건수        :', round(np.linalg.cond(V), 3))

# ---------------------------------------------------------------------
#  2. 대각화의 세 단계를 애니메이션처럼 그리자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[3., 1.],
              [1., 2.]])
w, V = np.linalg.eigh(A)
steps = [np.eye(2), V.T, np.diag(w) @ V.T, A]
names = ['start', 'rotate (V.T)', 'stretch (Lambda)', 'rotate back (V)']

t = np.linspace(0, 2 * np.pi, 200)
circle = np.column_stack([np.cos(t), np.sin(t)])
dots = circle[::20]

fig, axes = new_axes(xlim=(-4.5, 4.5), ylim=(-4.5, 4.5), ncols=4)
for ax, M, name in zip(axes, steps, names):
    C = transform(M, circle)
    draw_curve(ax, C, color='steelblue', width=3)
    draw_points(ax, transform(M, dots), color='crimson', s=18)
    ax.set_title(name, fontsize=9)
fig.show()

# ---------------------------------------------------------------------
#  3. 거듭제곱을 두 방법으로 계산하고 속도를 비교하자.
# ---------------------------------------------------------------------

import numpy as np
import time

rng = np.random.default_rng(1)
n, k = 300, 500
M = rng.normal(0, 1, (n, n))
A = (M + M.T) / 2                       # 대칭 -> 안정적인 분해

t0 = time.time(); P1 = np.linalg.matrix_power(A, k); t1 = time.time() - t0

t0 = time.time()
w, Q = np.linalg.eigh(A)
P2 = Q @ np.diag(w ** k) @ Q.T
t2 = time.time() - t0

print(f'직접 거듭제곱 : {t1:.4f} sec')
print(f'대각화 이용   : {t2:.4f} sec')
print('상대 오차     :', np.abs(P1 - P2).max() / np.abs(P1).max())

# ---------------------------------------------------------------------
#  4. 대각화가 안 되는 행렬을 찾아보자.
# ---------------------------------------------------------------------

import numpy as np

mats = {
    'distinct eig'  : np.array([[4., 1.], [2., 3.]]),
    'symmetric'     : np.array([[2., 1.], [1., 2.]]),
    'shear'         : np.array([[2., 1.], [0., 2.]]),
    'identity'      : np.eye(2),
}
for name, A in mats.items():
    w, V = np.linalg.eig(A)
    r = np.linalg.matrix_rank(V)
    print(f'{name:14s}: 고유값 {np.round(w, 3)}, rank(V)={r}, '
          f'대각화 {"가능" if r == 2 else "불가능"}')

# ---------------------------------------------------------------------
#  5. 마르코프 연쇄의 정상상태를 구하자.
# ---------------------------------------------------------------------

import numpy as np

# 링크 구조: L[i][j] = 1 이면 j -> i 링크
L = np.array([[0., 1., 1., 0.],
              [1., 0., 0., 1.],
              [1., 1., 0., 1.],
              [0., 0., 1., 0.]])
M = L / L.sum(axis=0)                # 열 정규화 -> 전이행렬

# 방법 1: 고유벡터
w, V = np.linalg.eig(M)
idx = np.argmin(np.abs(w - 1))
rank_eig = np.real(V[:, idx]); rank_eig /= rank_eig.sum()

# 방법 2: 거듭제곱법
x = np.ones(4) / 4
for _ in range(100):
    x = M @ x
    x /= x.sum()

print('고유벡터법   :', np.round(rank_eig, 6))
print('거듭제곱법   :', np.round(x, 6))
print('가장 중요한 페이지 :', np.argmax(x))

# ---------------------------------------------------------------------
#  6. 행렬 지수함수로 미분방정식을 풀자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

A = np.array([[-0.5, 1.0],
              [-1.0, -0.5]])          # 감쇠 진동
w, V = np.linalg.eig(A)
Vinv = np.linalg.inv(V)
x0 = np.array([2., 0.])

ts = np.linspace(0, 12, 400)
traj = np.array([np.real(V @ np.diag(np.exp(w * t)) @ Vinv @ x0) for t in ts])

plt.figure(figsize=(5, 5))
plt.plot(traj[:, 0], traj[:, 1], lw=1.5)
plt.scatter(*x0, color='crimson', s=50, zorder=5, label='start')
plt.scatter(0, 0, color='black', s=30, zorder=5, label='origin')
plt.gca().set_aspect('equal'); plt.grid(True, alpha=0.3); plt.legend()
plt.show()

print('고유값 :', np.round(w, 4))
print('실수부가 음수 -> 원점으로 수렴, 허수부 -> 회전')

# ---------------------------------------------------------------------
#  7. 닮음변환이 무엇을 보존하는지 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(5)
A = rng.normal(0, 1, (5, 5))
P = rng.normal(0, 1, (5, 5))
B = np.linalg.inv(P) @ A @ P

for name, f in [('trace', np.trace),
                ('det', np.linalg.det),
                ('rank', np.linalg.matrix_rank)]:
    print(f'{name:6s}: A={f(A):.6f}, B={f(B):.6f}'
          if name != 'rank' else f'{name:6s}: A={f(A)}, B={f(B)}')

print('고유값 일치 :',
      np.allclose(np.sort_complex(np.linalg.eig(A)[0]),
                  np.sort_complex(np.linalg.eig(B)[0])))
print('고유벡터 일치 :',
      np.allclose(np.abs(np.linalg.eig(A)[1]),
                  np.abs(np.linalg.eig(B)[1])))

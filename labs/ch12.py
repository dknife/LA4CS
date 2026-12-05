# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제12장 LAB
#  다양한 행렬 분해의 활용
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch12/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 최소제곱 직선을 세 방법으로 구하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(0)
x = np.linspace(0, 10, 30)
y = 2.5 * x + 1.2 + rng.normal(0, 1.5, 30)
A = np.column_stack([x, np.ones_like(x)])

x1 = np.linalg.solve(A.T @ A, A.T @ y)
Q, R = np.linalg.qr(A); x2 = np.linalg.solve(R, Q.T @ y)
x3 = np.linalg.lstsq(A, y, rcond=None)[0]
x4 = np.linalg.pinv(A) @ y

for name, sol in [('normal', x1), ('QR', x2), ('lstsq', x3), ('pinv', x4)]:
    print(f'{name:8s}: {np.round(sol, 8)}')

# ---------------------------------------------------------------------
#  2. 잔차가 열공간에 수직임을 확인하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

A = np.array([[1., 0.], [1., 1.], [1., 2.], [1., 3.]])
b = np.array([1.5, 1.8, 3.2, 3.4])

x = np.linalg.lstsq(A, b, rcond=None)[0]
r = b - A @ x

print('잔차          :', np.round(r, 6))
print('A.T @ r       :', np.round(A.T @ r, 12))
print('각 열과의 내적 :', [round(A[:, j] @ r, 12) for j in range(2)])
print('잔차의 크기    :', round(np.linalg.norm(r), 6))

# 다른 x를 넣어 보면 잔차가 더 커진다
for dx in [[0.1, 0], [0, 0.1], [-0.05, 0.05]]:
    x2 = x + np.array(dx)
    print(f'x + {dx} -> 잔차 {np.linalg.norm(b - A @ x2):.6f}')

# ---------------------------------------------------------------------
#  3. 그람슈미트를 구현하고 시각화하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

a1 = np.array([3., 1.])
a2 = np.array([1., 2.5])

q1 = a1 / np.linalg.norm(a1)
p = (a2 @ q1) * q1                 # a2의 q1 방향 성분
v = a2 - p
q2 = v / np.linalg.norm(v)

print('q1 . q2 :', round(q1 @ q2, 12))

ax = tuvis_start(xlim=(-1, 4), ylim=(-1, 3.5))
draw_vector(ax, a1, color='lightgray', label='a1')
draw_vector(ax, a2, color='lightgray', label='a2')
draw_vector(ax, q1, color='crimson', label='q1')
draw_vector(ax, p, color='mediumpurple', label='proj')
draw_vector(ax, v, origin=p, color='seagreen')
draw_vector(ax, q2, color='royalblue', label='q2')
tuvis_render()

# ---------------------------------------------------------------------
#  4. 유사 역행렬의 세 얼굴을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

cases = [
    ('가역',   np.array([[2., 1.], [1., 3.]]), np.array([5., 10.])),
    ('과결정', np.array([[1., 1.], [2., 1.], [3., 1.]]), np.array([2., 5., 7.])),
    ('부족결정', np.array([[1., 2., 3.]]), np.array([12.])),
]
for name, A, b in cases:
    x = np.linalg.pinv(A) @ b
    print(f'{name:8s}: x={np.round(x, 4)}, '
          f'잔차={np.linalg.norm(A @ x - b):.6f}, '
          f'노름={np.linalg.norm(x):.4f}')

# ---------------------------------------------------------------------
#  5. 작은 특이값을 자르는 효과를 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
# 조건수가 나쁜 행렬 만들기
U, _ = np.linalg.qr(rng.normal(0, 1, (20, 5)))
V, _ = np.linalg.qr(rng.normal(0, 1, (5, 5)))
s = np.array([1.0, 0.5, 0.1, 1e-6, 1e-9])
A = U @ np.diag(s) @ V.T
b = rng.normal(0, 1, 20)

rconds = [1e-12, 1e-8, 1e-5, 1e-2]
for rc in rconds:
    x = np.linalg.pinv(A, rcond=rc) @ b
    print(f'rcond={rc:.0e}: 노름={np.linalg.norm(x):12.4f}, '
          f'잔차={np.linalg.norm(A @ x - b):.6f}')

# ---------------------------------------------------------------------
#  6. QR 알고리즘으로 고유값을 구하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(2)
M = rng.normal(0, 1, (6, 6))
A = (M + M.T) / 2

snaps = [A.copy()]
for k in range(60):
    Q, R = np.linalg.qr(A)
    A = R @ Q
    if k in (2, 9, 59):
        snaps.append(A.copy())

axes = tuvis_start('matrix', ncols=4)
titles = ['k=0', 'k=3', 'k=10', 'k=60']
for ax, S, t in zip(axes, snaps, titles):
    show_matrix(ax, S, fmt='', title=t)

print('대각성분 :', np.round(np.sort(np.diag(A)), 6))
print('넘파이   :', np.round(np.linalg.eigh(snaps[0])[0], 6))
tuvis_render()

# ---------------------------------------------------------------------
#  7. 다항식 회귀와 과적합을 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
x_all = np.sort(rng.uniform(-3, 3, 40))
y_all = 0.5 * x_all ** 3 - 2 * x_all + 1 + rng.normal(0, 1.5, 40)

idx = rng.permutation(40)
tr, te = idx[:25], idx[25:]

degs = range(1, 16)
train_err, test_err = [], []
for d in degs:
    A = np.vander(x_all[tr], d + 1)
    c = np.linalg.lstsq(A, y_all[tr], rcond=None)[0]
    train_err.append(np.linalg.norm(A @ c - y_all[tr]) / len(tr) ** 0.5)
    B = np.vander(x_all[te], d + 1)
    test_err.append(np.linalg.norm(B @ c - y_all[te]) / len(te) ** 0.5)

plt.figure(figsize=(6, 3.8))
plt.semilogy(degs, train_err, 'o-', label='train')
plt.semilogy(degs, test_err, 's-', label='test')
plt.xlabel('polynomial degree'); plt.ylabel('RMSE')
plt.legend(); plt.grid(True, alpha=0.3)
plt.show()

print('최적 차수 :', list(degs)[int(np.argmin(test_err))])

# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제9장 LAB
#  고유값과 고유벡터
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch09/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 고유벡터를 눈으로 찾아보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[2., 1.],
              [1., 2.]])

t = np.linspace(0, np.pi, 36, endpoint=False)
V = np.column_stack([np.cos(t), np.sin(t)])
W = transform(A, V)
cos = np.abs((V * W).sum(axis=1) /
             (np.linalg.norm(V, axis=1) * np.linalg.norm(W, axis=1)))

fig, ax = new_axes(xlim=(-4, 4), ylim=(-4, 4), figsize=(5.5, 5.5))
for v, w, c in zip(V, W, cos):
    ok = c > 0.9999
    draw_vector(ax, w, color=('crimson' if ok else 'lightsteelblue'),
                width=(0.015 if ok else 0.005))
fig.show()

print('고유값 :', np.linalg.eigh(A)[0])

# ---------------------------------------------------------------------
#  2. 특성방정식을 손으로 풀고 확인하자.
# ---------------------------------------------------------------------

import numpy as np

for A in [np.array([[4., 1.], [2., 3.]]),
          np.array([[0., -1.], [1., 0.]]),
          np.array([[2., 0.], [0., 2.]])]:
    tr, det = np.trace(A), np.linalg.det(A)
    disc = tr ** 2 - 4 * det                    # 판별식
    print(f'A=\n{A}')
    print(f'  lambda^2 - {tr:.1f} lambda + {det:.1f} = 0, 판별식={disc:.1f}')
    print(f'  넘파이 고유값: {np.round(np.linalg.eig(A)[0], 4)}\n')

# ---------------------------------------------------------------------
#  3. 고유벡터를 손으로 구해 보자.
# ---------------------------------------------------------------------

import numpy as np

A = np.array([[4., 1.],
              [2., 3.]])
w, V = np.linalg.eig(A)

for lam in w:
    B = A - lam * np.eye(2)
    print(f'lambda = {lam:.1f}, A - lambda I =\n{np.round(B, 4)}')
    print(f'  rank = {np.linalg.matrix_rank(B)} (2보다 작아야 고유벡터가 존재)')

print('\n넘파이 고유벡터 (열):\n', np.round(V, 4))
# 방향 확인: 손으로 구한 (1,1)과 (1,-2)
for v_hand in [np.array([1., 1.]), np.array([1., -2.])]:
    for k in range(2):
        c = abs(v_hand @ V[:, k] /
                (np.linalg.norm(v_hand) * np.linalg.norm(V[:, k])))
        if c > 0.999:
            print(f'{v_hand} 는 lambda={w[k]:.1f} 의 고유벡터')

# ---------------------------------------------------------------------
#  4. 거듭제곱법을 구현하고 수렴을 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

A = np.array([[3., 1., 0.],
              [1., 3., 1.],
              [0., 1., 3.]])
true_lam = np.linalg.eigh(A)[0].max()

rng = np.random.default_rng(0)
v = rng.normal(0, 1, 3); v /= np.linalg.norm(v)

errors = []
for k in range(30):
    v = A @ v
    v /= np.linalg.norm(v)
    errors.append(abs(v @ A @ v - true_lam))

plt.figure(figsize=(5.5, 3.8))
plt.semilogy(errors, 'o-', ms=4)
plt.xlabel('iteration'); plt.ylabel('|error|')
plt.grid(True, alpha=0.3); plt.title('power method convergence')
plt.show()

print('참값   :', true_lam)
print('추정값 :', v @ A @ v)

# ---------------------------------------------------------------------
#  5. 시스템의 장기 거동을 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

# 도시 A, B 사이의 연간 인구 이동 행렬 (열의 합이 1)
M = np.array([[0.9, 0.2],
              [0.1, 0.8]])

x = np.array([1000., 0.])          # 처음에는 모두 A에 있음
history = [x]
for _ in range(40):
    x = M @ x
    history.append(x)
history = np.array(history)

plt.figure(figsize=(6, 3.8))
plt.plot(history[:, 0], label='city A')
plt.plot(history[:, 1], label='city B')
plt.xlabel('year'); plt.ylabel('population')
plt.legend(); plt.grid(True, alpha=0.3)
plt.show()

w, V = np.linalg.eig(M)
print('고유값 :', np.round(w, 6))
idx = np.argmax(w)
steady = V[:, idx] / V[:, idx].sum() * 1000
print('정상상태 (고유벡터로 계산) :', np.round(steady, 2))
print('40년 후 실제              :', np.round(history[-1], 2))

# ---------------------------------------------------------------------
#  6. 대칭행렬의 직교성을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(1)
for k in range(5):
    M = rng.normal(0, 1, (5, 5))
    S = (M + M.T) / 2
    w, V = np.linalg.eigh(S)
    err = np.abs(V.T @ V - np.eye(5)).max()
    print(f'{k}: 실수 고유값 {np.iscomplexobj(w) == False}, '
          f'직교 오차 {err:.2e}')

# ---------------------------------------------------------------------
#  7. 고유값의 성질을 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(3)
A = rng.normal(0, 1, (4, 4))
w = np.sort_complex(np.linalg.eig(A)[0])

tests = {
    'A^2'    : (np.linalg.matrix_power(A, 2), w ** 2),
    'inv(A)' : (np.linalg.inv(A), 1 / w),
    'A+3I'   : (A + 3 * np.eye(4), w + 3),
    'A.T'    : (A.T, w),
}
for name, (M, expected) in tests.items():
    got = np.sort_complex(np.linalg.eig(M)[0])
    print(f'{name:8s}: {np.allclose(got, np.sort_complex(expected))}')

# ---------------------------------------------------------------------
#  8. 고유벡터를 3차원에서 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[2.0, 0.0, 0.0],
              [0.0, 1.5, 0.5],
              [0.0, 0.5, 1.5]])
w, V = np.linalg.eigh(A)
u = V[:, -1]                          # 가장 큰 고유값의 고유벡터
x = np.array([1.0, 0.2, 1.4])         # 고유벡터가 아닌 벡터

fig, ax = new_axes3d(xlim=(-0.5, 2.5), ylim=(-0.5, 2.5), zlim=(-0.5, 2.5))
draw_line(ax, np.zeros(3), 2.4 * u, kind='segment',
          color='lightgray', linestyle='--')
draw_vector(ax, u, color='lightcoral', label='u')
draw_vector(ax, A @ u, color='crimson', label='A u')
draw_vector(ax, x, color='lightsteelblue', label='x')
draw_vector(ax, A @ x, color='royalblue', label='A x')
setCam(ax, (0.95, -1.78, 0.58))
fig.show()

print('고유값                :', np.round(w, 4))
print('A u = lambda u 인가?  :', np.allclose(A @ u, w[-1] * u))
print('A x 가 x 와 같은 방향? :', np.allclose(np.cross(A @ x, x), 0))

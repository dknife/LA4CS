# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제13장 LAB
#  선형대수의 응용
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch13/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 점과 직선, 점과 평면의 거리를 구하자.
# ---------------------------------------------------------------------

import numpy as np

def point_line_distance(q, p, d):
    d = d / np.linalg.norm(d)
    w = q - p
    foot = p + (w @ d) * d
    return np.linalg.norm(q - foot), foot

def point_plane_distance(q, p, n):
    return abs(n @ (q - p)) / np.linalg.norm(n)

print(point_line_distance(np.array([0., 5.]),
                          np.array([0., 0.]), np.array([1., 0.])))
print(point_plane_distance(np.array([1., 1., 1.]),
                           np.zeros(3), np.array([0., 0., 1.])))
print(point_plane_distance(np.array([2., 2., 2.]),
                           np.zeros(3), np.array([1., 1., 1.])))

# ---------------------------------------------------------------------
#  2. 2차원 변환을 합성해 애니메이션처럼 그리자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def T(tx, ty): return np.array([[1., 0., tx], [0., 1., ty], [0., 0., 1.]])
def R(deg):
    t = np.radians(deg)
    return np.array([[np.cos(t), -np.sin(t), 0.],
                     [np.sin(t),  np.cos(t), 0.], [0., 0., 1.]])
def apply(M, pts):
    P = np.column_stack([pts, np.ones(len(pts))])
    Q = (M @ P.T).T
    return Q[:, :2] / Q[:, 2:3]

arrow = np.array([[0., 0.], [0.8, 0.], [0.6, 0.2], [0.6, -0.2]])
fig, ax = new_axes(xlim=(-4, 4), ylim=(-4, 4), figsize=(5.5, 5.5))
for k in range(12):
    deg = k * 30
    M = R(deg) @ T(2.5, 0) @ R(deg * 3)     # 공전 + 자전
    draw_polygon(ax, apply(M, arrow), color=PALETTE[k % len(PALETTE)],
                 alpha=0.55)
fig.show()

# ---------------------------------------------------------------------
#  3. 3차원 물체를 회전시켜 여러 각도에서 보자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

def rot3(axis, deg):
    t = np.radians(deg); c, s = np.cos(t), np.sin(t)
    if axis == 'x': return np.array([[1,0,0],[0,c,-s],[0,s,c]])
    if axis == 'y': return np.array([[c,0,s],[0,1,0],[-s,0,c]])
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

V = np.array([[1., 1., 1.], [1., -1., -1.],
              [-1., 1., -1.], [-1., -1., 1.]])
edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]

fig, axes = plt.subplots(1, 4, figsize=(13, 3.4))
for ax, deg in zip(axes, [0, 30, 60, 90]):
    W = V @ (rot3('y', deg) @ rot3('x', 20)).T
    P = W[:, :2] / (5 - W[:, 2:3])          # 원근투영
    for i, j in edges:
        ax.plot([P[i,0], P[j,0]], [P[i,1], P[j,1]], color='steelblue')
    ax.scatter(P[:, 0], P[:, 1], color='crimson', s=30, zorder=5)
    ax.set_aspect('equal'); ax.set_title(f'y-rot {deg} deg', fontsize=9)
    ax.grid(True, alpha=0.3)
plt.tight_layout(); plt.show()

# ---------------------------------------------------------------------
#  4. 신경망을 처음부터 학습시키자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
n = 150
t = np.linspace(0.2, 3.5, n)
X = np.vstack([np.column_stack([t * np.cos(t * 2), t * np.sin(t * 2)]),
               np.column_stack([-t * np.cos(t * 2), -t * np.sin(t * 2)])])
X += rng.normal(0, 0.12, X.shape)
T_ = np.concatenate([np.zeros(n), np.ones(n)]).reshape(-1, 1)

h = 32
W1 = rng.normal(0, 0.7, (2, h)); b1 = np.zeros(h)
W2 = rng.normal(0, 0.7, (h, 1)); b2 = np.zeros(1)
lr = 0.05

for step in range(6000):
    H = np.tanh(X @ W1 + b1)
    Y = 1 / (1 + np.exp(-(H @ W2 + b2)))          # 시그모이드
    dY = (Y - T_) / len(X)
    dW2 = H.T @ dY; db2 = dY.sum(axis=0)
    dZ1 = (dY @ W2.T) * (1 - H ** 2)
    dW1 = X.T @ dZ1; db1 = dZ1.sum(axis=0)
    W2 -= lr * dW2; b2 -= lr * db2
    W1 -= lr * dW1; b1 -= lr * db1

acc = ((Y > 0.5).astype(float) == T_).mean()
print('정확도 :', round(acc, 4))

g = np.linspace(-4, 4, 250)
G = np.stack(np.meshgrid(g, g), axis=-1).reshape(-1, 2)
P = (1 / (1 + np.exp(-(np.tanh(G @ W1 + b1) @ W2 + b2)))).reshape(250, 250)

plt.figure(figsize=(5, 5))
plt.contourf(g, g, P, levels=20, cmap='RdBu_r', alpha=0.7)
plt.scatter(X[:, 0], X[:, 1], c=T_.ravel(), cmap='RdBu_r',
            s=10, edgecolors='k', linewidths=0.2)
plt.gca().set_aspect('equal'); plt.show()

# ---------------------------------------------------------------------
#  5. 어텐션 가중치를 그림으로 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def softmax(x, axis=-1):
    e = np.exp(x - x.max(axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)

rng = np.random.default_rng(3)
tokens = ['the', 'cat', 'sat', 'on', 'mat']
d = 16
Q = rng.normal(0, 1, (5, d)); K = rng.normal(0, 1, (5, d))
W = softmax(Q @ K.T / np.sqrt(d))

fig, ax = new_matrix_axes()
show_matrix(ax, W, fmt='{:.2f}', cmap='YlOrRd', title='attention weights',
            xticks=tokens, yticks=tokens)

print('각 행의 합 :', np.round(W.sum(axis=1), 6))
fig.show()

# ---------------------------------------------------------------------
#  6. 그래프를 두 덩어리로 나누자.
# ---------------------------------------------------------------------

import numpy as np

def spectral_bisect(A):
    """피들러 벡터의 부호로 그래프를 둘로 나눈다."""
    L = np.diag(A.sum(axis=1)) - A
    w, V = np.linalg.eigh(L)
    return (V[:, 1] > 0).astype(int), w[1]

rng = np.random.default_rng(0)
n = 16
A = np.zeros((n, n))
for i in range(n):
    for j in range(i + 1, n):
        same = (i < 8) == (j < 8)
        p = 0.8 if same else 0.05                # 같은 그룹이면 잘 연결
        if rng.random() < p:
            A[i, j] = A[j, i] = 1

labels, fiedler_value = spectral_bisect(A)
print('예측 그룹 :', labels)
print('실제 그룹 :', (np.arange(n) >= 8).astype(int))
print('피들러 값 :', round(fiedler_value, 6))

# ---------------------------------------------------------------------
#  7. 데이터에 원을 맞추자.
# ---------------------------------------------------------------------

import numpy as np

def fit_circle(x, y):
    A = np.column_stack([2 * x, 2 * y, np.ones(len(x))])
    b = x ** 2 + y ** 2
    a_, b_, c_ = np.linalg.lstsq(A, b, rcond=None)[0]
    return a_, b_, np.sqrt(c_ + a_ ** 2 + b_ ** 2)

rng = np.random.default_rng(0)
t = rng.uniform(0, 2 * np.pi, 60)
for noise in [0.01, 0.05, 0.2, 0.5]:
    x = 3 + 2 * np.cos(t) + rng.normal(0, noise, 60)
    y = -1 + 2 * np.sin(t) + rng.normal(0, noise, 60)
    cx, cy, r = fit_circle(x, y)
    print(f'noise={noise:.2f} -> 중심 ({cx:6.3f}, {cy:6.3f}), 반지름 {r:.3f}')

# ---------------------------------------------------------------------
#  8. 추천 시스템을 만들어 보자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(1)
n_user, n_item, r = 30, 20, 3
true = np.clip(rng.uniform(1, 5, (n_user, r)) @
               rng.uniform(0, 1, (r, n_item)), 1, 5)
mask = rng.random((n_user, n_item)) < 0.5
R = np.where(mask, true, 0.0)

U = rng.normal(0, 1, (n_user, r))
V = rng.normal(0, 1, (n_item, r))
for _ in range(80):
    for i in range(n_user):
        idx = mask[i]
        if idx.any():
            U[i] = np.linalg.lstsq(V[idx], R[i, idx], rcond=None)[0]
    for j in range(n_item):
        idx = mask[:, j]
        if idx.any():
            V[j] = np.linalg.lstsq(U[idx], R[idx, j], rcond=None)[0]

pred = np.clip(U @ V.T, 1, 5)
print('관측 칸 RMSE :', round(np.sqrt(((pred - true)[mask] ** 2).mean()), 5))
print('가려진 칸 RMSE:', round(np.sqrt(((pred - true)[~mask] ** 2).mean()), 5))

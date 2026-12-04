# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제11장 LAB
#  특이값 분해
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch11/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. SVD의 세 단계를 그려 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1.5, 1.2],
              [-0.8, 1.0]])
U, s, Vt = np.linalg.svd(A)

t = np.linspace(0, 2 * np.pi, 200)
circle = np.column_stack([np.cos(t), np.sin(t)])
dots = circle[::16]

steps = [(np.eye(2), 'unit circle'), (Vt, 'V.T'),
         (np.diag(s) @ Vt, 'Sigma V.T'), (A, 'A = U Sigma V.T')]

fig, axes = new_axes(xlim=(-3, 3), ylim=(-3, 3), ncols=4)
for ax, (M, name) in zip(axes, steps):
    C = transform(M, circle)
    draw_curve(ax, C, color='steelblue', width=3)
    draw_points(ax, transform(M, dots), color='crimson', s=16)
    ax.set_title(name, fontsize=9)
print('특이값 :', np.round(s, 4))
fig.show()

# ---------------------------------------------------------------------
#  2. 특이값의 감쇠를 관찰하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
noise = rng.normal(0, 1, (60, 60))
lowrank = rng.normal(0, 1, (60, 4)) @ rng.normal(0, 1, (4, 60))
mixed = lowrank + 0.3 * noise

plt.figure(figsize=(6, 3.8))
for M, name in [(noise, 'random'), (lowrank, 'rank 4'),
                (mixed, 'rank 4 + noise')]:
    s = np.linalg.svd(M, compute_uv=False)
    plt.semilogy(s, 'o-', ms=3, label=name)
plt.xlabel('index'); plt.ylabel('singular value')
plt.legend(); plt.grid(True, alpha=0.3)
plt.show()

# ---------------------------------------------------------------------
#  3. 이미지를 압축하고 오차를 재자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

def make_image(n=160):
    y, x = np.mgrid[0:n, 0:n] / n
    img = 0.3 * y + 0.15 * np.sin(12 * np.pi * x)
    img += 0.5 * (((x - 0.3) ** 2 + (y - 0.7) ** 2) < 0.03)
    img += 0.7 * ((x > 0.55) & (x < 0.9) & (y > 0.15) & (y < 0.45))
    return np.clip(img, 0, 1)

img = make_image()
U, s, Vt = np.linalg.svd(img, full_matrices=False)

ks = [2, 5, 10, 20, 40]
fig, axes = plt.subplots(1, 6, figsize=(16, 3))
axes[0].imshow(img, cmap='gray'); axes[0].set_title('original', fontsize=9)
for ax, k in zip(axes[1:], ks):
    approx = U[:, :k] @ np.diag(s[:k]) @ Vt[:k]
    err = np.linalg.norm(img - approx) / np.linalg.norm(img)
    ax.imshow(np.clip(approx, 0, 1), cmap='gray')
    ax.set_title(f'k={k}, err={err:.3f}', fontsize=9)
for ax in axes:
    ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.show()

# ---------------------------------------------------------------------
#  4. 에카트영 정리를 확인하자.
# ---------------------------------------------------------------------

import numpy as np

rng = np.random.default_rng(3)
A = rng.normal(0, 1, (20, 15))
k = 5

U, s, Vt = np.linalg.svd(A, full_matrices=False)
Ak = U[:, :k] @ np.diag(s[:k]) @ Vt[:k]
best = np.linalg.norm(A - Ak, 'fro')
print(f'SVD 근사 오차      : {best:.6f}')
print(f'이론값 sqrt(sum s^2): {np.sqrt((s[k:] ** 2).sum()):.6f}')

better = 0
for _ in range(2000):
    B = rng.normal(0, 1, (20, k)) @ rng.normal(0, 1, (k, 15))
    if np.linalg.norm(A - B, 'fro') < best:
        better += 1
print(f'2000번 중 더 나은 랭크-{k} 행렬 : {better}개')

# ---------------------------------------------------------------------
#  5. PCA를 구현하고 검증하자.
# ---------------------------------------------------------------------

import numpy as np

def pca(X, k=None):
    X = np.asarray(X, float)
    mean = X.mean(axis=0)
    Xc = X - mean
    U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
    n = X.shape[0]
    var = s ** 2 / (n - 1)
    k = len(s) if k is None else k
    return Xc @ Vt[:k].T, Vt[:k], var[:k], var / var.sum(), mean

rng = np.random.default_rng(7)
X = rng.normal(0, 1, (300, 4)) @ rng.normal(0, 1, (4, 4))

Z, PCs, var, ratio, mean = pca(X)
C = np.cov(X, rowvar=False)               # 공분산행렬
w, V = np.linalg.eigh(C)
print('PCA 분산       :', np.round(var, 6))
print('공분산 고유값  :', np.round(np.sort(w)[::-1], 6))
print('방향 일치      :', np.allclose(np.abs(PCs[0]),
                                      np.abs(V[:, np.argmax(w)])))

# ---------------------------------------------------------------------
#  6. 고차원 데이터를 2차원으로 줄여 보자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
d = 8
centers = rng.normal(0, 4, (3, d))
X = np.vstack([rng.normal(c, 1.2, (70, d)) for c in centers])
y = np.repeat([0, 1, 2], 70)

Xc = X - X.mean(axis=0)
U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
Z = Xc @ Vt[:2].T

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2))
colors = ['crimson', 'royalblue', 'seagreen']
for c in range(3):
    ax1.scatter(X[y == c, 0], X[y == c, 1], s=14, alpha=0.6, color=colors[c])
    ax2.scatter(Z[y == c, 0], Z[y == c, 1], s=14, alpha=0.6, color=colors[c])
ax1.set_title('raw features 0 and 1'); ax2.set_title('PC1 and PC2')
for ax in (ax1, ax2):
    ax.grid(True, alpha=0.3); ax.set_aspect('equal')
plt.tight_layout(); plt.show()

print('상위 2개 설명 비율 :',
      round((s[:2] ** 2).sum() / (s ** 2).sum() * 100, 2), '%')

# ---------------------------------------------------------------------
#  7. PCA로 잡음을 제거하자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(1)
clean = rng.normal(0, 1, (80, 3)) @ rng.normal(0, 1, (3, 60))
noisy = clean + 0.5 * rng.normal(0, 1, clean.shape)

U, s, Vt = np.linalg.svd(noisy, full_matrices=False)
errors = []
for k in range(1, 16):
    approx = U[:, :k] @ np.diag(s[:k]) @ Vt[:k]
    errors.append(np.linalg.norm(clean - approx) / np.linalg.norm(clean))

plt.figure(figsize=(5.5, 3.6))
plt.plot(range(1, 16), errors, 'o-', ms=4)
plt.axvline(3, ls='--', color='gray')
plt.xlabel('k'); plt.ylabel('relative error vs clean signal')
plt.grid(True, alpha=0.3); plt.show()

print('최적 k :', np.argmin(errors) + 1)
print('잡음 낀 원본과의 오차 :',
      round(np.linalg.norm(clean - noisy) / np.linalg.norm(clean), 4))
print('k=3 복원 오차         :', round(errors[2], 4))

# ---------------------------------------------------------------------
#  8. 특이값 분해를 3차원에서 보자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

A = np.array([[1.8, 0.4, 0.0],
              [0.2, 1.2, 0.3],
              [0.0, 0.3, 0.9]])
U, s, Vt = np.linalg.svd(A)

t = np.linspace(0, 2 * np.pi, 120)         # 구를 철사틀처럼 그린다
fig, ax = new_axes3d(xlim=(-2, 2), ylim=(-2, 2), zlim=(-2, 2))

for phi in np.linspace(0.001, np.pi, 7):   # 위도선
    ring = np.column_stack([np.cos(t) * np.sin(phi),
                            np.sin(t) * np.sin(phi),
                            np.full_like(t, np.cos(phi))])
    draw_curve(ax, transform(A, ring), color='lightsteelblue', width=2)
for th in np.linspace(0, np.pi, 6):        # 경도선
    ring = np.column_stack([np.cos(th) * np.sin(t),
                            np.sin(th) * np.sin(t), np.cos(t)])
    draw_curve(ax, transform(A, ring), color='lightsteelblue', width=2)

for k in range(3):                         # 타원체의 세 축
    draw_vector(ax, s[k] * U[:, k],
                color=['crimson', 'seagreen', 'darkorange'][k],
                label=f'{s[k]:.2f}')
setCam(ax, (1.18, -1.51, 0.85))
fig.show()

print('특이값 :', np.round(s, 4))
print('부피비 :', round(np.prod(s), 4), '=', round(abs(np.linalg.det(A)), 4))

# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제1장 LAB
#  선형대수와 도구
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch01/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 코랩 노트를 만들고 신경망 한 층을 계산해 보자.
# ---------------------------------------------------------------------

import numpy as np

X = np.array([[2, 3]])
W = np.array([[1, 2, 1], [2, 5, 1]])

print('Y      =', X @ W)
print('Y (2W) =', X @ (2 * W))   # 가중치를 2배로

# ---------------------------------------------------------------------
#  2. 벡터 세 개를 한 그림에 그려 보자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

vs = np.array([[3, 2], [-2, 3], [1, -3]])   # 3개의 벡터를 행으로 쌓음
colors = ['crimson', 'royalblue', 'seagreen']

fig, ax = plt.subplots(figsize=(4.5, 4.5))
for v, c in zip(vs, colors):
    ax.quiver(0, 0, v[0], v[1], angles='xy', scale_units='xy',
              scale=1, color=c, width=0.012)
    ax.text(v[0] * 1.08, v[1] * 1.08, f'({v[0]}, {v[1]})', color=c)

ax.set_xlim(-4, 4); ax.set_ylim(-4, 4)
ax.set_aspect('equal'); ax.grid(True, alpha=0.3)
ax.axhline(0, color='black', lw=0.8); ax.axvline(0, color='black', lw=0.8)
plt.show()

# ---------------------------------------------------------------------
#  3. 좌표 목록을 점으로 찍어 보자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

# 각 행이 한 사람: (키 cm, 몸무게 kg)
people = np.array([[172, 68], [160, 52], [181, 79],
                   [168, 60], [155, 47]])

fig, ax = plt.subplots(figsize=(4.5, 4))
ax.scatter(people[:, 0], people[:, 1], s=60, color='darkorange')
for h, w in people:
    ax.annotate(f'({h}, {w})', (h, w), textcoords='offset points',
                xytext=(5, 5), fontsize=8)

ax.set_xlabel('height (cm)'); ax.set_ylabel('weight (kg)')
ax.grid(True, alpha=0.3)
plt.show()

# ---------------------------------------------------------------------
#  4. 선형이 아닌 관계와 비교해 보자.
# ---------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(-3, 3, 100)      # -3부터 3까지 100개의 점

fig, ax = plt.subplots(figsize=(4.5, 4))
ax.plot(x, 2 * x, label='y = 2x (linear)', lw=2)
ax.plot(x, x ** 2, label='y = x^2 (nonlinear)', lw=2, ls='--')
ax.axhline(0, color='black', lw=0.8); ax.axvline(0, color='black', lw=0.8)
ax.legend(); ax.grid(True, alpha=0.3)
plt.show()

# ---------------------------------------------------------------------
#  5. 큰 행렬을 곱해 보고 시간을 재 보자.
# ---------------------------------------------------------------------

import numpy as np
import time

n = 1000
A = np.random.rand(n, n)     # 0~1 사이 난수로 채운 1000x1000 행렬
B = np.random.rand(n, n)

start = time.time()
C = A @ B
print(f'{n}x{n} matmul : {time.time() - start:.3f} sec')
print('result shape   :', C.shape)

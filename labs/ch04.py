# =====================================================================
#  쓸모 있는 선형대수 with NumPy — 제4장 LAB
#  벡터를 다루는 기본적인 연산
#
#  이 파일은 원고에서 자동 생성되었습니다. 직접 고치지 마세요.
#  (latex/make_labs.py 가 chapters/ch04/labs.tex 에서 추출)
#
#  실행 전 번들 루트에서 한 번만:  pip install -e .
# =====================================================================

# ---------------------------------------------------------------------
#  1. 덧셈의 두 그림을 나란히 그리자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

a = np.array([3., 1.])
b = np.array([1., 3.])

ax1, ax2 = tuvis_start(lim=(-1, 5), ncols=2,
                       titles=['parallelogram', 'head to tail'])

# ① 평행사변형
draw_polygon(ax1, np.array([[0, 0], a, a + b, b]), color='goldenrod', alpha=0.2)
draw_vector(ax1, a, color='crimson', label='a')
draw_vector(ax1, b, color='royalblue', label='b')
draw_vector(ax1, a + b, color='seagreen', label='a+b')

# ② 꼬리-머리
draw_vector(ax2, a, color='crimson', label='a')
draw_vector(ax2, b, origin=a, color='royalblue', label='b')
draw_vector(ax2, a + b, color='seagreen', label='a+b')
tuvis_render()

# ---------------------------------------------------------------------
#  2. 정규화를 눈으로 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

rng = np.random.default_rng(42)
V = rng.normal(0, 1.5, (12, 2))
U = V / np.linalg.norm(V, axis=1, keepdims=True)

ax = tuvis_start(lim=(-4, 4))
draw_circle(ax, (0, 0), 1.0, color='gray', fill=False, linestyle='--')
for v, u in zip(V, U):
    draw_vector(ax, v, color='lightsteelblue', width=0.008)
    draw_vector(ax, u, color='crimson', width=0.010)
tuvis_render()

print('정규화 후 크기 :', np.round(np.linalg.norm(U, axis=1), 6))

# ---------------------------------------------------------------------
#  3. 내적의 부호를 색으로 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

a = np.array([3., 1.])
t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
V = np.column_stack([3 * np.cos(t), 3 * np.sin(t)])

ax = tuvis_start(lim=(-4, 4))
for v in V:
    d = a @ v
    color = 'crimson' if d > 0.01 else ('royalblue' if d < -0.01 else 'black')
    draw_vector(ax, v, color=color, width=0.008)
draw_vector(ax, a, color='seagreen', width=0.016, label='a')
tuvis_render()

# ---------------------------------------------------------------------
#  4. 각도를 재는 함수를 만들자.
# ---------------------------------------------------------------------

import numpy as np

def angle_between(a, b):
    cos = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))

pairs = [([1, 0], [1, 1]), ([1, 0], [0, 1]),
         ([1, 0], [-1, 1]), ([1, 0], [-1, 0]),
         ([1, 1, 0], [0, 1, 1])]

for a, b in pairs:
    a, b = np.array(a, float), np.array(b, float)
    print(f'{str(a):>18} vs {str(b):>18} : {angle_between(a, b):6.2f} deg')

# ---------------------------------------------------------------------
#  5. 코사인 유사도로 문서를 분류하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

# 단어 [고양이, 강아지, 주식, 금리, 백신] 등장 횟수
docs = np.array([[8., 6., 0., 1., 0.],      # 반려동물
                 [40., 33., 2., 3., 1.],    # 반려동물 (긴 글)
                 [0., 1., 12., 9., 0.],     # 경제
                 [1., 0., 20., 15., 2.],    # 경제
                 [0., 0., 1., 0., 14.]])    # 의학

U = docs / np.linalg.norm(docs, axis=1, keepdims=True)
S = U @ U.T                  # 모든 쌍의 코사인 유사도를 한 번에!

ax = tuvis_start('matrix')
show_matrix(ax, S, fmt='{:.2f}', cmap='YlOrRd', title='cosine similarity')
tuvis_render()

# ---------------------------------------------------------------------
#  6. 정사영으로 벡터를 분해하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

def project(a, b):
    return (a @ b) / (b @ b) * b

a = np.array([2., 3.5])
b = np.array([4., 1.])
p = project(a, b)       # b 방향 성분
r = a - p               # b에 수직인 성분

print('p + r == a ?  :', np.allclose(p + r, a))
print('r . b         :', round(r @ b, 12))

ax = tuvis_start(xlim=(-1, 5), ylim=(-1, 4.5))
draw_vector(ax, b, color='royalblue', label='b')
draw_vector(ax, a, color='crimson', label='a')
draw_vector(ax, p, color='seagreen', label='parallel')
draw_vector(ax, r, origin=p, color='mediumpurple', label='perpendicular')
tuvis_render()

# ---------------------------------------------------------------------
#  7. 외적으로 삼각형 메시의 법선을 구하자.
# ---------------------------------------------------------------------

import numpy as np

tris = np.array([
    [[0., 0., 0.], [1., 0., 0.], [0., 1., 0.]],
    [[0., 0., 0.], [0., 1., 0.], [0., 0., 1.]],
    [[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]],
    [[0., 0., 1.], [1., 0., 1.], [0., 1., 1.]],
])

for k, T in enumerate(tris):
    n = np.cross(T[1] - T[0], T[2] - T[0])
    area = np.linalg.norm(n) / 2
    print(f'triangle {k}: normal={np.round(n / np.linalg.norm(n), 3)}, '
          f'area={area:.3f}')

# ---------------------------------------------------------------------
#  8. 외적을 3차원에서 확인하자.
# ---------------------------------------------------------------------

import numpy as np
from tuvis import *

a = np.array([2., 0.5, 0.])
b = np.array([0.5, 2., 0.])
n = np.cross(a, b)

ax = tuvis_start('3d', xlim=(-1, 3), ylim=(-1, 3), zlim=(0, 4.5),
                 cam=(1.76, 0.94, 0.65))
draw_polygon(ax, np.array([np.zeros(3), a, a + b, b]), alpha=0.4)
draw_vector(ax, a, color='crimson', label='a')
draw_vector(ax, b, color='seagreen', label='b')
draw_vector(ax, n, color='royalblue', label='a x b')
tuvis_render()

print('a 와 수직 :', np.isclose(n @ a, 0))
print('b 와 수직 :', np.isclose(n @ b, 0))
print('넓이      :', np.linalg.norm(n))

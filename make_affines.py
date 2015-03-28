""" Make some fake movement correction affines
"""
from __future__ import division

import numpy as np
from nibabel.eulerangles import euler2mat

np.set_printoptions(precision=2, suppress=True)

# Pretend EPI affine
dims = [64, 64, 32]
vox_sizes = [3., 3, 4.5]
scale = np.diag(vox_sizes + [1])
rot = np.eye(4)
rot[:3, :3] = euler2mat(0.3)
vox_trans = -(np.array(dims) - 1) / 2.
trans = np.eye(4)
trans[:3, 3] = vox_trans
aff = rot.dot(scale.dot(trans))

# Some rather radical movement parameters
N = 10
affines = []
rng = np.random.RandomState(42)
translations = rng.normal(0, 2, size=(N, 3)) # mm
rotations = rng.normal(0, 0.1, size=(N, 3)) # radians
current = aff
for i in range(N):
    rot = np.eye(4)
    rot[:3, :3] = euler2mat(*rotations[i])
    current = rot.dot(current)
    current[:3, 3] += translations[i]
    affines.append(current)

# Some edited output
"""
[[   2.86,   -0.7 ,    0.83,  -80.01],
 [   0.71,    2.91,    0.01, -114.59],
 [  -0.54,    0.13,    4.42,  -54.34]],
[[   2.87,   -0.38,    1.19,  -92.77],
 [   0.31,    2.97,    0.45, -110.87],
 [  -0.82,   -0.2 ,    4.32,  -33.89]],
[[   2.97,   -0.39,    0.31,  -78.95],
 [   0.33,    2.9 ,    1.06, -116.99],
 [  -0.29,   -0.68,    4.36,  -36.41]],
[[   2.93,   -0.5 ,    0.61,  -78.02],
 [   0.4 ,    2.9 ,    0.99, -118.9 ],
 [  -0.5 ,   -0.59,    4.35,  -33.61]],
[[   2.95,   -0.44,    0.49,  -77.86],
 [   0.3 ,    2.78,    1.62, -125.83],
 [  -0.46,   -1.03,    4.17,  -21.66]],
[[   2.98,   -0.2 ,    0.42,  -86.74],
 [   0.12,    2.9 ,    1.12, -118.56],
 [  -0.32,   -0.73,    4.34,  -37.51]],
[[   2.98,   -0.16,   -0.39,  -76.58],
 [   0.22,    2.92,    1.  , -122.56],
 [   0.22,   -0.68,    4.37,  -52.4 ]],
[[   2.97,   -0.  ,   -0.65,  -77.96],
 [   0.08,    2.96,    0.74, -115.63],
 [   0.42,   -0.5 ,    4.39,  -67.82]],
[[   2.97,   -0.35,   -0.31,  -72.76],
 [   0.39,    2.89,    1.04, -127.54],
 [   0.12,   -0.72,    4.37,  -53.2 ]],
[[   2.98,   -0.29,   -0.13,  -77.63],
 [   0.3 ,    2.96,    0.62, -120.9 ],
 [   0.05,   -0.42,    4.45,  -63.17]],
"""

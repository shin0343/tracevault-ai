"""Fit a logistic classifier to two synthetic sensor channels."""
import math
import random

rng = random.Random(91)
data = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(1024)]
w = [0., 0., 0.]
for _ in range(240):
    grad = [0., 0., 0.]
    for x, y in data:
        error = (x + 0.6*y > 0.15) - 1/(1 + math.exp(-(w[0]*x + w[1]*y + w[2])))
        for i, feature in enumerate((x, y, 1)):
            grad[i] += feature * error
    w = [a + b/len(data) for a, b in zip(w, grad)]
print('#pragma once\ninline constexpr double weights[] = {' + ', '.join(map(repr, w)) + '};')

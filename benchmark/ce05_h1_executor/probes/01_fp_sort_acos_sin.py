import math

fp = 0.8
q = 220 * 10 * math.sin(math.acos(fp))
assert 1319.0 < q < 1321.0

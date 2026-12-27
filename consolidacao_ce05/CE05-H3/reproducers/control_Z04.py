import math
def f(v: float, i: float, fp: float) -> float:
    return v * i * math.sin(math.acos(fp))
for v, i, fp in [(220.0, 10.0, 0.8), (127.0, 5.0, 0.95)]:
    assert f(v, i, fp) > 0.0

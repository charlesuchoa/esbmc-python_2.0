def identity(t: float) -> float:
    return t
for t in [0, 1.5]:
    assert identity(t) >= 0

def identity(t):
    return t
for t in [0.0, 1.5]:
    assert identity(t) >= 0

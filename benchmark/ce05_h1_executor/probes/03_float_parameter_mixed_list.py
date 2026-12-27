def identity(t):
    return t

tau = 1.5
for t in [0, tau, 2 * tau]:
    assert identity(t) >= 0

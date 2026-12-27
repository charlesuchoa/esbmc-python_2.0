def power(irr, area, eff):
    return irr * area * eff
for irr, temp in [(1000, 25), (800, 35)]:
    assert power(irr, 1.8, 0.2) > 0.0

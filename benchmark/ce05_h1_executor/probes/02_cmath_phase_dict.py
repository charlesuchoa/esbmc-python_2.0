import cmath

phases = {"Va": complex(1.0, 0.0)}
for name, value in phases.items():
    assert cmath.phase(value) == 0.0

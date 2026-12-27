# [python] cmath.phase on complex values retrieved from a dictionary aborts with pointer/struct mismatch

## Description
A CPython-valid program creating complex phasors and iterating over a dictionary aborts inside the Python cmath model. The same diagnostic and exit status occur in v8.8 and v8.9.

## Reproducer
Save as `01_cmath_phase_pointer_struct.py` (exact audited SHA-256 `6b4166c639ce47ac162e391717b13677e14703d0a3474c364ef3e6b4294c9851`).
```python
import math
import cmath
def fasor(magnitude, graus):
    return magnitude * cmath.exp(1j * math.radians(graus))
fases = {"Va": fasor(127.0, 0.0), "Vb": fasor(127.0, -120.0)}
for nome, valor in fases.items():
    print(nome, abs(valor), math.degrees(cmath.phase(valor)))
```

## Command
```bash
esbmc 01_cmath_phase_pointer_struct.py --python /usr/bin/python3.12 --z3 --floatbv --unwind 20 --color never
```

Equivalent local resource wrapper used in the experiment: GNU timeout (60 s, 5 s kill grace) and prlimit --as=4294967296. The executable is the respective release. The historical_model profiles intentionally omit --unwind and --floatbv; the complete programs use explicit --unwind 20 and --floatbv.

Concrete CPython reference:
```bash
python3.12 01_cmath_phase_pointer_struct.py
```
Exit code 0 in CPython 3.12.3; for instrumented models this is one concrete sample only.

## Expected behavior
The program should be translated without an internal abort. On CPython, the two phase angles are approximately 0 and -120 degrees. If a construct is unsupported, report it without an internal abort.

## Actual behavior
- 8.8.0: exit 134; original H2 screen plus 2 confirming runs.
- 8.9.0: exit 134; two runs with identical diagnosis and exit status.

```text
8.8:
ERROR: function call: argument "py:/tmp/<esbmc-astgen>/models/cmath.py@F@phase@z" type mismatch: got pointer, expected struct
8.9:
ERROR: function call: argument "py:/tmp/<esbmc-astgen>/models/cmath.py@F@phase@z" type mismatch: got pointer, expected struct
```

## Controls
- C04: 8.8.0 VERIFICATION SUCCESSFUL; 8.9.0 VERIFICATION SUCCESSFUL (CE05-H2b).
These controls test nearby code shapes, not equivalence over all inputs.

## Nearby control programs
These independent variants each returned VERIFICATION SUCCESSFUL in both releases. They are not asserted to be equivalent programs.

C04:
```python
import cmath
a = complex(1.0, 0.0) - complex(0.0, 1.0)
print(cmath.phase(a))
```

## Environment
- ESBMC 8.8.0 (commit `63cdd6b913795b65e345b9f20748b5d86f6302b7`)
- ESBMC 8.9.0 (commit `90b1b58d16839b5de7a3698b1e9a14a6840c7a8c`)
- Ubuntu x86_64, Linux 6.8.0-155-generic, CPython 3.12.3
- Z3 backend, 60 s per run, 4 GiB RLIMIT_AS. Z3 v4.13.3 where a solver version is printed; conversion errors may occur before solver invocation.

## Related reports / scope
The repository issue searches for cmath.phase and "type mismatch" cmath returned no matching issues at inspection time. This does not exclude related issues or PRs.

This report originates from a reproducible academic benchmark. The case is the smallest observed for its family in the tested set, not necessarily globally minimal. No root cause or general soundness claim is asserted.

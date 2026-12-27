# [python][z3] Accessing the real part of a complex value constructed from a symbolic float aborts with struct_type_complex sort mismatch

## Description
A Python model creates a complex value using a symbolic float as the real component, then checks its real component. In ESBMC 8.9.0 with Z3, encoding aborts with a sort mismatch involving the complex datatype constructor. This exact diagnostic and exit status were observed in three runs (CE05-H2 screen and two CE05-H2b confirmations).

## Reproducer
Save as `07_z3_complex_struct_sort.py` (exact audited SHA-256 `370e757426292eba2b466f26fe830a495c39cd69eb9b2ecd5e8c5aa01852c400`).
```python
import cmath

import math

def z_resistor(r):
    return complex(r, 0.0)

def verificar(a: float):
    if 1.0 <= a <= 1000.0:
        assert z_resistor(a).real == a
```

## Command
```bash
esbmc --python /usr/bin/python3.12 --z3 --floatbv --unwind 20 --color never --function verificar --assign-param-nondet 07_z3_complex_struct_sort.py
```
Resource wrapper: `timeout --signal=TERM --kill-after=5s 120s prlimit --as=4294967296 --` followed by the command above.

Concrete reference (one sample only):
```bash
python3.12 -c "import runpy; runpy.run_path('07_z3_complex_struct_sort.py')['verificar'](500.5)"
```
Exit 0 with CPython 3.12.3 in all three 8.9 comparisons.

## Expected behavior
For finite floating-point inputs in the guarded interval [1.0, 1000.0], complex(a, 0.0).real equals a in Python. The verifier should check the assertion without constructing an invalid SMT term or aborting. If the construction is unsupported, a normal explicit unsupported-feature diagnostic is preferable to an internal abort.

## Actual behavior
- ESBMC 8.9.0: exit 134 in all three runs. The diagnostic (from one raw stderr log):
```text
ERROR: Z3 error Sort mismatch at argument #1 for function (declare-fun struct_type_complex
             ((_ FloatingPoint 11 53) (_ FloatingPoint 11 53))
             struct_type_complex) supplied sort is (_ BitVec 64) encountered
timeout: the monitored command dumped core
```
- ESBMC 8.8.0: exit 254 in the H2 comparison, with a different diagnostic: `ERROR: TypeError: Python expression nesting exceeded recursion limit of 512`. No claim of the same failure in 8.8.0.
- The older CE03 historical case was recorded as SIGSEGV, but no SIGSEGV was reproduced here. This is a newly observed sort diagnostic, not evidence that 8.9 introduced the underlying bug.

## Environment
- ESBMC 8.9.0, commit `90b1b58d16839b5de7a3698b1e9a14a6840c7a8c`
- ESBMC 8.8.0 comparator, commit `63cdd6b913795b65e345b9f20748b5d86f6302b7`
- Ubuntu x86_64, Linux 6.8.0-155-generic, CPython 3.12.3, Z3, explicit --floatbv and --unwind 20, 4 GiB RLIMIT_AS, 120 s timeout.

## Related reports / scope
The repository issue searches for `struct_type_complex` and `"complex" "sort mismatch"` returned zero matching issues when checked. This does not exclude a related issue or pull request. Other Z3 floating-point sort diagnostics have been reported before (e.g., #9841, #5129); this message and program shape are different, but a distinct root cause is not claimed. The source is the exact 10-line model confirmed in the experiment; no global minimality claim.

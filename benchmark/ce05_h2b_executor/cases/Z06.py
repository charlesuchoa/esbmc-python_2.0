import math
def triangle(v, i, fp):
    s = v * i
    p = v * i * fp
    q = v * i * math.sin(math.acos(fp))
    return p, q, s
for v, i, fp in [(220, 10, 0.8), (127, 5, 0.95), (380, 20, 0.7)]:
    p, q, s = triangle(v, i, fp)
    print(f"V={v} I={i} fp={fp} | P={p:.2f} W Q={q:.2f} var S={s:.2f} VA")

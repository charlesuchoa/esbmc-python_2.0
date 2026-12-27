import math
def triangle(v, i, fp):
    return v * i * fp, v * i * math.sin(math.acos(fp)), v * i
for v, i, fp in [(220, 10, 0.8), (127, 5, 0.95), (380, 20, 0.7)]:
    p, q, s = triangle(v, i, fp)
    print(p, q, s)

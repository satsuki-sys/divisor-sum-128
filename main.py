import os
from math import gcd

_s = bytearray(b"\x01") * 1000
for _i in range(2, 32):
    if _s[_i]:
        _s[_i * _i :: _i] = bytes(len(_s[_i * _i :: _i]))
PRIMES = [i for i in range(2, 1000) if _s[i]]


def is_prime(n):
    # deterministic Miller-Rabin for n < 2^64
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while not d & 1:
        d >>= 1
        r += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        a %= n
        if not a:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    if not n & 1:
        return 2
    c = 0
    while True:
        c += 1
        y, r, q, g = c + 1, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g


def sigma(x):
    n, res, fac = x, 1, {}
    for p in PRIMES:
        if p * p > n:
            break
        while n % p == 0:
            n //= p
            fac[p] = fac.get(p, 0) + 1
        if n == 1:
            break
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            fac[m] = fac.get(m, 0) + 1
        else:
            d = rho(m)
            stack.append(d)
            stack.append(m // d)
    for p, e in fac.items():
        res *= (p ** (e + 1) - 1) // (p - 1)
    return res


inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = next(f for f in os.listdir(inp) if f.endswith(".in"))
with open(os.path.join(inp, name), "rb") as fh:
    nums = fh.read().split()[1:]
cache, lines = {}, []
for t in nums:
    x = int(t)
    v = cache.get(x)
    if v is None:
        v = cache[x] = sigma(x)
    lines.append(str(v))
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, name[:-3] + ".out"), "w") as fh:
    fh.write("\n".join(lines) + "\n")

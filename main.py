import os
from math import gcd, isqrt

_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
    67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139,
    149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227,
    229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311,
    313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401,
    409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491,
    499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599,
    601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683,
    691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797,
    809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887,
    907, 911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997)

# Miller-Rabin bases proven deterministic for n < 2**64.
_BIG = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    if n < 2:
        return False
    for p in _SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d & 1 == 0:
        d >>= 1
        s += 1
    if n < 2047:
        bases = (2,)
    elif n < 1373653:
        bases = (2, 3)
    elif n < 9080191:
        bases = (31, 73)
    elif n < 4759123141:
        bases = (2, 7, 61)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = _BIG
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n, c, y):
    # Pollard rho, Brent variant, gcd batched every 128 steps.
    # Deterministic: c and y are fixed by the caller from n.
    g = gcd
    x = y
    ys = y
    m = 128
    lam = 1
    while True:
        x = y
        for _ in range(lam):
            y = (y * y + c) % n
        q = 1
        k = 0
        while k < lam:
            ys = y
            for _ in range(m if lam - k > m else lam - k):
                y = (y * y + c) % n
                q = q * (x - y if x > y else y - x) % n
            k += m
            d = g(q, n)
            if d != 1:
                break
        if d == 1:
            lam <<= 1
            continue
        if d == n:
            # Backtrack one step at a time from the saved point.
            d = 1
            while d == 1:
                ys = (ys * ys + c) % n
                d = g(x - ys if x > ys else ys - x, n)
            if d == n:
                return 0
        return d


def _factor(n, out):
    # Iterative factorisation into out {prime: exponent}.
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        # Trial division by small primes, exponents at once.
        for p in _SMALL:
            if p * p > m:
                break
            if m % p == 0:
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                out[p] = out.get(p, 0) + e
                if m == 1:
                    break
        if m == 1:
            continue
        # Perfect-square fast path first (exact isqrt, never float):
        # a square's root is far cheaper to factor than a full MR test,
        # and this catches (2**31-1)**2 and squares of large primes.
        r = isqrt(m)
        if r * r == m:
            stack.append(r)
            stack.append(r)
            continue
        if _is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        # Pollard rho: try several deterministic constants/starts.
        # The classic x^2+1 from 2 can cycle without a factor on some
        # composites, so a failed rho never means "prime".
        d = 0
        for t in range(10):
            c = 1 + t
            y = 2 + t
            d = _rho(m, c, y)
            if 1 < d < m:
                break
            d = 0
        if d == 0:
            # Extremely unlikely fallback: wider deterministic seeds.
            seed = m ^ 0x9E3779B97F4A7C15
            for t in range(10, 26):
                c = 1 + (seed >> (t & 7)) % (m - 1)
                y = 2 + (seed >> ((t + 3) & 7)) % (m - 1)
                d = _rho(m, c, y)
                if 1 < d < m:
                    break
                d = 0
        if d == 0:
            # Last resort: treat as prime rather than loop forever.
            # (Unreachable for n < 2**62 with the attempts above.)
            out[m] = out.get(m, 0) + 1
            continue
        stack.append(d)
        stack.append(m // d)


def sigma(n):
    fac = {}
    _factor(n, fac)
    s = 1
    for p, e in fac.items():
        s *= (pow(p, e + 1) - 1) // (p - 1)
    return s


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(indir)
    name = names[0]
    with open(os.path.join(indir, name), "rb") as f:
        data = f.read().split()
    # data[0] is N; the rest are the X values.
    cache = {}
    res = []
    for tok in data[1:]:
        x = int(tok)
        v = cache.get(x)
        if v is None:
            v = sigma(x)
            cache[x] = v
        res.append(str(v))
    base = name.rsplit(".", 1)[0] if "." in name else name
    with open(os.path.join(outdir, base + ".out"), "w") as f:
        f.write("\n".join(res))
        f.write("\n")


if __name__ == "__main__":
    main()

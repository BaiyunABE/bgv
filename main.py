#!/usr/bin/python3

# FHE with LWE
# R = Zq

import numpy as np
# random.seed(42)

mu = 7 # q 的位数
B = 1 # e in {-1, 0, 1}
r = 2 # m in {0, 1}
L = 4

def mod_q(x, q):
    # mod q to (-q/2, q/2]
    return ((x + q//2) % q) - q//2

def is_prime(n):
    if n <= 1:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

class E:
    def __init__(self):
        self.q = None
        self.d = None
        self.n = None
        self.N = None
        self.B = None

    
    def setup(self, mu):
        self.d = 1
        q = 2 ** mu
        while True:
            if is_prime(q):
                break
            q -= 1
        self.q = q
        self.n = 4
        self.N = int(np.ceil((2 * self.n + 1) * np.log2(self.q)))
        self.B = 1
    
    def secret_key_gen(self):
        s = np.zeros(self.n + 1, dtype=int)
        s[0] = 1
        s[1:] = np.random.randint(-self.B, self.B + 1, size=self.n)
        return s
    
    def public_key_gen(self, s, N=0):
        if N == 0:
            N = self.N
        A = np.zeros((N, self.n + 1), dtype=int)
        A[:, 1:] = np.random.randint(0, self.q, size=(N, self.n))
        e = np.random.randint(-self.B, self.B+1, size=N)
        A[:, 0] = (A @ s + 2 * e)
        A[:, 1:] = -A[:, 1:]
        # if np.all(A @ s - 2 * e == 0):
        #     print(f"test 0: pass, A @ s = 2 * e")
        return A
    
    def enc(self, A, m):
        m = np.array([m] + [0] * self.n)
        r = np.random.randint(0, 2, size=self.N)
        c = A.T @ r + m
        return c
    
    def dec(self, s, c):
        m = mod_q(c @ s, self.q) % 2
        return m
    
def bit_decomp(x, q):
    n = len(x)
    l = int(np.ceil(np.log2(q)))
    b = np.zeros(n * l, dtype=int)
    x = x % q
    for i in range(l):
        b[n * i : n * (i + 1)] = [j % 2 for j in x]
        x = [j // 2 for j in x]
    return b

def powersof2(x, q):
    x = x % q
    n = len(x)
    l = int(np.ceil(np.log2(q)))
    p = np.zeros(n * l, dtype=int)
    for i in range(l):
        p[n * i : n * (i + 1)] = [j * (2 ** i) for j in x]
    return p

def switch_key_gen(e, s1, s2):
    N = int(len(s1) * np.ceil(np.log2(e.q)))
    A = e.public_key_gen(s2, N=N)
    p = powersof2(s1, e.q)
    A[:, 0] += p
    return A

def switch_key(e, B, c1):
    b = bit_decomp(c1, e.q)
    # print(f'b = {b.shape}')
    # print(f'B = {B.T.shape}')
    c2 = B.T @ b
    return c2

def teste():
    e = E()
    e.setup(mu)
    s = e.secret_key_gen()
    A = e.public_key_gen(s)
    m = 1
    c = e.enc(A, m)
    m = e.dec(s, c)

    if m == 1:
        print("test 1: pass, m == 1")

    b = bit_decomp(c, e.q)
    p = powersof2(s, e.q)

    if b @ p % e.q == c @ s % e.q:
        print("test 2: pass, b @ p == c @ s")
    
    s1 = s
    s2 = e.secret_key_gen()
    B = switch_key_gen(e, s1, s2, e.q)
    c1 = c
    c2 = switch_key(e, B, c1)
    if abs(mod_q(c2 @ s2 - c1 @ s1, e.q)) < e.q / 2:
        print(f"test 3: pass, c2 @ s2 - c1 @ s1 = {mod_q(c2 @ s2 - c1 @ s1, e.q)}")
    
    if m == 1:
        print("test 4: pass, m == 1")

def scale(c, q, p, r):
    c_new = np.zeros_like(c)
    for i in range(len(c)):
        target = int(np.floor((p / q) * c[i]))
        for cand in range(target, target + r):
            if (cand - c[i]) % r == 0:
                c_new[i] = cand
                break
    return c_new

class FHE:
    def __init__(self):
        self.e = None
        self.L = None

    def setup(self, L):
        self.L = L
        # mu = int(np.ceil(np.log2(L))) + 1
        mu = int(np.ceil(np.log2(L))) + 3
        self.e = np.zeros(L, dtype=E)
        for i in range(L):
            self.e[i] = E()
            self.e[i].setup((i + 1) * mu)
            self.e[i].B = 1
        # print(f"e.q = {[self.e[i].q for i in range(L)]}")
        # print(f"e.d = {[self.e[i].d for i in range(L)]}")
        # print(f"e.n = {[self.e[i].n for i in range(L)]}")
        # print(f"e.N = {[self.e[i].N for i in range(L)]}")
        # print(f"e.B = {[self.e[i].B for i in range(L)]}")

    def key_gen(self):
        s = [self.e[i].secret_key_gen() for i in range(self.L)]
        # print(f's = {s}')
        A = [self.e[i].public_key_gen(s[i]) for i in range(self.L)]
        # print(f"A = {A}")
        s1 = [np.outer(s[i], s[i]).flatten() for i in range(self.L)]
        # print(f"s1 = {s1}")
        s2 = [bit_decomp(s1[i], self.e[i].q) for i in range(self.L)]
        # print(f's2 = {s2}')
        B = [switch_key_gen(self.e[i], s2[i + 1], s[i]) for i in range(self.L - 1)] # Bj: sj+1->sj
        # print(f'B = {B}')
        return s, (A, B)
    
    def enc(self, A, m):
        c = self.e[-1].enc(A[-1], m)
        # print(f'c = {c}')
        return c, L - 1
    
    def dec(self, s, c):
        c, j = c
        # print(f'c = {c}')
        # print(f'j = {j}')
        m = self.e[j].dec(s[j], c)
        # print(f'm = {m}')
        return m
    
    def refresh(self, c, B):
        c, j = c
        # print(f'c = {c.shape}')
        c1 = powersof2(c, self.e[j].q)
        # print(f'c1 = {c1.shape}')
        c2 = scale(c1, self.e[j].q, self.e[j - 1].q, 2)
        # print(f'q = {self.e[j - 1].q}')
        # print(f'logq = {int(np.ceil(np.log2(self.e[j - 1].q)))}')
        # print(f'c2 = {c2.shape}')
        # print(f'B = {B[j - 1].shape}')
        c3 = switch_key(self.e[j - 1], B[j - 1], c2)
        # print(f'c3 = {c3.shape}')
        return c3, j - 1
    
    def add(self, A, B, c1, c2):
        c1, j1 = c1
        c2, j2 = c2
        if j1 < j2:
            c1, c2 = c2, c1
            j1, j2 = j2, j1
        while j1 != j2:
            n = len(c1)
            c1 = np.pad(c1, (0, n * n - n))
            c1, j1 = self.refresh((c1, j1), B)
        c3 = (c1 + c2) % self.e[j1].q
        n = len(c3)
        c3 = np.pad(c3, (0, n * n - n))
        c4 = self.refresh((c3, j1), B)
        return c4
    
    def mult(self, A, B, c1, c2):
        c1, j1 = c1
        c2, j2 = c2
        if j1 < j2:
            c1, c2 = c2, c1
            j1, j2 = j2, j1
        while j1 != j2:
            n = len(c1)
            c1 = np.pad(c1, (0, n * n - n))
            c1, j1 = self.refresh((c1, j1), B)
        c3 = np.outer(c1, c2).flatten()
        n = len(c3)
        c4 = self.refresh((c3, j1), B)
        return c4


def testfhe():
    fhe = FHE()
    fhe.setup(L)
    s, (A, B) = fhe.key_gen()
    m = 1
    c = fhe.enc(A, m)
    m = fhe.dec(s, c)

    if m == 1:
        print("test 1: pass, m == 1")
    
    m1 = 1
    m2 = 1

    c1 = fhe.enc(A, m1)
    c2 = fhe.enc(A, m2)

    c3 = fhe.add(A, B, c1, c2)
    m = fhe.dec(s, c3)
    print(f'm = {m}')

    c1 = fhe.enc(A, m1)
    c2 = fhe.enc(A, m2)

    c3 = fhe.mult(A, B, c1, c2)
    m = fhe.dec(s, c3)
    print(f'm = {m}')


def test_all():
    import itertools
    random_seed = 0
    np.random.seed(random_seed)

    fhe = FHE()
    fhe.setup(L)
    s, (A, B) = fhe.key_gen()

    def fresh(m):
        return fhe.enc(A, m)

    print("=" * 50)
    print("Test 0: 基础加解密 (所有单比特)")
    ok = True
    for m in (0, 1):
        c = fresh(m)
        got = fhe.dec(s, c)
        if got != m:
            print(f"  FAIL: m={m}, got={got}")
            ok = False
    if ok:
        print("  PASS")

    print("=" * 50)
    print("Test 1: 同层加法 (所有 2-bit 组合)")
    ok = True
    for m1, m2 in itertools.product((0, 1), repeat=2):
        c1, c2 = fresh(m1), fresh(m2)
        c3 = fhe.add(A, B, c1, c2)
        got = fhe.dec(s, c3)
        exp = (m1 + m2) % 2
        if got != exp:
            print(f"  FAIL: {m1}+{m2} = {exp}, got {got}")
            ok = False
    if ok:
        print("  PASS")

    print("=" * 50)
    print("Test 2: 同层乘法 (所有 2-bit 组合)")
    ok = True
    for m1, m2 in itertools.product((0, 1), repeat=2):
        c1, c2 = fresh(m1), fresh(m2)
        c3 = fhe.mult(A, B, c1, c2)
        got = fhe.dec(s, c3)
        exp = (m1 * m2) % 2
        if got != exp:
            print(f"  FAIL: {m1}*{m2} = {exp}, got {got}")
            ok = False
    if ok:
        print("  PASS")

    print("=" * 50)
    print("Test 3: 乘法后异层加法 a + b*c")
    ok = True
    for m1, m2, m3 in itertools.product((0, 1), repeat=3):
        c1, c2, c3 = fresh(m1), fresh(m2), fresh(m3)
        prod = fhe.mult(A, B, c2, c3)     # 在 L-2 层
        res = fhe.add(A, B, c1, prod)
        got = fhe.dec(s, res)
        exp = (m1 + m2 * m3) % 2
        if got != exp:
            print(f"  FAIL: {m1}+{m2}*{m3} = {exp}, got {got}")
            ok = False
    if ok:
        print("  PASS")

    # print("=" * 50)
    print("Test 4: 复合 (a+b)*c")
    ok = True
    for m1, m2, m3 in itertools.product((0, 1), repeat=3):
        c1, c2, c3 = fresh(m1), fresh(m2), fresh(m3)
        s_ab = fhe.add(A, B, c1, c2)       # 同层加法
        res = fhe.mult(A, B, s_ab, c3)     # 乘法
        got = fhe.dec(s, res)
        exp = ((m1 + m2) * m3) % 2
        if got != exp:
            print(f"  FAIL: ({m1}+{m2})*{m3} = {exp}, got {got}")
            ok = False
    if ok:
        print("  PASS")

    print("=" * 50)
    print("Test 5: 多次乘法 (a*b)*c")
    ok = True
    for m1, m2, m3 in itertools.product((0, 1), repeat=3):
        c1, c2, c3 = fresh(m1), fresh(m2), fresh(m3)
        p1 = fhe.mult(A, B, c1, c2)        # L-2
        p2 = fhe.mult(A, B, p1, c3)      # L-3
        got = fhe.dec(s, p2)
        exp = (m1 * m2 * m3) % 2
        if got != exp:
            print(f"  FAIL: {m1}*{m2}*{m3} = {exp}, got {got}")
            ok = False
    if ok:
        print("  PASS")

    # print("=" * 50)
    print("Test 6: 同一批密文多次使用 (稳定性)")
    ok = True
    for _ in range(10):
        m1, m2 = np.random.randint(0, 2, size=2)
        c1, c2 = fresh(int(m1)), fresh(int(m2))
        r1 = fhe.dec(s, fhe.add(A, B, c1, c2))
        r2 = fhe.dec(s, fhe.mult(A, B, c1, c2))
        if r1 != (m1 + m2) % 2 or r2 != (m1 * m2) % 2:
            print(f"  FAIL: m=({m1},{m2}), add={r1}, mult={r2}")
            ok = False
            break
    if ok:
        print("  PASS")


if __name__ == "__main__":
    # teste()
    # testfhe()
    test_all()


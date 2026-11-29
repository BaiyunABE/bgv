#!/usr/bin/python3

# FHE with LWE
# R = Zq

import numpy as np
# random.seed(42)

mu = 7 # q 的位数
B = 1 # e in {-1, 0, 1}
r = 2 # m in {0, 1}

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
    n = len(x)
    l = int(np.ceil(np.log2(q)))
    p = np.zeros(n * l, dtype=int)
    for i in range(l):
        p[n * i : n * (i + 1)] = [j * (2 ** i) for j in x]
    return p

def switch_key_gen(e, s1, s2, q):
    N = int(len(s1) * np.ceil(np.log2(q)))
    A = e.public_key_gen(s2, N=N)
    p = powersof2(s1, q)
    A[:, 0] += p
    return A

def switch_key(e, B, c1, q):
    b = bit_decomp(c1, q)
    c2 = B.T @ b
    return c2 

def test():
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
    c2 = switch_key(e, B, c1, e.q)
    if abs(mod_q(c2 @ s2 - c1 @ s1, e.q)) < e.q / 2:
        print(f"test 3: pass, c2 @ s2 - c1 @ s1 = {mod_q(c2 @ s2 - c1 @ s1, e.q)}")
    
    if m == 1:
        print("test 4: pass, m == 1")


if __name__ == "__main__":
    test()

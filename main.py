#!/usr/bin/python3

# FHE with LWE
# R = Zq

import random
import numpy as np
# random.seed(42)


n = 1 # 密文维度
d = 1 # 多项式维度
mu = 7 # q 的位数
p = 5
B = 1 # e in {-1, 0, 1}
r = 2 # m in {0, 1}



def mod_q(x, q):
    # mod q to (-q/2, q/2]
    return ((x + q//2) % q) - q//2

class E:
    def is_prime(self, n):
        if n <= 1:
            return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0:
                return False
        return True

    def __init__(self):
        self.q = None
        self.N = None
        self.B = None

    
    def setup(self, mu):
        self.mu = mu
        q = 2 ** mu
        while True:
            if self.is_prime(q):
                break
            q -= 1
        self.q = q
        self.N = int(np.ceil(3 * np.log2(self.q)))
        self.B = 1
    
    def secret_key_gen(self):
        s = np.zeros(2, dtype=int)
        s[0] = 1
        s[1] = random.randint(-self.B, self.B)
        return s
    
    def public_key_gen(self, s):
        A = np.zeros((self.N, 2), dtype=int)
        A[:, 1] = np.random.randint(0, self.q, size=self.N)
        e = np.random.randint(-self.B, self.B+1, size=self.N)
        A[:, 0] = (A @ s + 2 * e)
        A[:, 1] = -A[:, 1]
        return A
    
    def enc(self, A, m):
        r = np.random.randint(0, 2, size=self.N)
        c = (A.T @ r + [m , 0])
        return c
    
    def dec(self, s, c):
        m = mod_q(c @ s, self.q) % 2
        return m
    
    def bit_decomp(self, x):
        # x in Zq^2
        # output vector (not matrix) b in R_2^{2l}
        l = int(np.ceil(np.log2(self.q)))
        b = np.zeros(2 * l, dtype=int)
        x = x % self.q
        for i in range(l):
            b[2*i:2*i+2] = [j % 2 for j in x]
            x = [j // 2 for j in x]
        return b
    
    def powersof2(self, x):
        # x in Zq^2
        # output vector (not matrix) b in R_2^{2l}
        l = int(np.ceil(np.log2(self.q)))
        p = np.zeros(2 * l, dtype=int)
        for i in range(l):
            p[2*i:2*i+2] = [j * (2 ** i) for j in x]
        return p
    
    def switch_key_gen(self, s1, s2):
        A = self.public_key_gen(s2)
        p = self.powersof2(s1)
        p = np.pad(p, (0, self.N - len(p)))
        A[:, 0] += p
        return A
    
    def switch_key(self, B, c1):
        b = self.bit_decomp(c1)
        b = np.pad(b, (0, self.N - len(b)))
        c2 = B.T @ b
        return c2
    
    def test(self):
        self.setup(mu)
        s = self.secret_key_gen()
        A = self.public_key_gen(s)
        m = 1
        c = self.enc(A, m)
        m = self.dec(s, c)

        if m == 1:
            print("test 1: pass, m == 1")

        b = self.bit_decomp(c)
        p = self.powersof2(s)

        if b @ p % self.q == c @ s % self.q:
            print("test 2: pass, b @ p == c @ s")
        
        s1 = s
        s2 = self.secret_key_gen()
        B = self.switch_key_gen(s1, s2)
        c1 = c
        c2 = self.switch_key(B, c1)
        if abs(mod_q(c2 @ s2 - c1 @ s1, self.q)) < self.q / 2:
            print(f"test 3: pass, c2 @ s2 - c1 @ s1 = {mod_q(c2 @ s2 - c1 @ s1, self.q)}")
        
        if m == 1:
            print("test 4: pass, m == 1")

if __name__ == "__main__":
    e = E()
    e.test()
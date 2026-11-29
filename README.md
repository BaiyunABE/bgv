# BGV

A FHE implementation for learning, based on Brakerski–Gentry–Vaikuntanathan, *Fully Homomorphic Encryption without Bootstrapping* (ePrint 2011/277).

---

## Roadmap

- [x] LWE 加解密
- [x] BitDecomp / PowersOf2
- [x] 密钥切换
- [x] 同态加法
- [x] 同态乘法
- [x] 重线性化
- [x] 模数切换
- [x] BGV 模数链

---

## 约定

- 密文分量和 `bit_decomp` 输入：$[0,q)$
- 解密内积：整数算完再约化到 $(-q/2,q/2]$

---

## 当前状态

```bash
$ ./main.py
==================================================
Test 0: 基础加解密 (所有单比特)
  PASS
==================================================
Test 1: 同层加法 (所有 2-bit 组合)
  PASS
==================================================
Test 2: 同层乘法 (所有 2-bit 组合)
  PASS
==================================================
Test 3: 乘法后异层加法 a + b*c
  PASS
Test 4: 复合 (a+b)*c
  PASS
==================================================
Test 5: 多次乘法 (a*b)*c
  PASS
Test 6: 同一批密文多次使用 (稳定性)
  PASS
```


---

## 参考文献

- C. Gentry. *A Fully Homomorphic Encryption Scheme.* PhD thesis, Stanford University, 2009.
- Z. Brakerski, C. Gentry, V. Vaikuntanathan. *Fully Homomorphic Encryption without Bootstrapping.* ITCS 2012. ePrint 2011/277.
- Z. Brakerski, V. Vaikuntanathan. *Efficient Fully Homomorphic Encryption from (Standard) LWE.* FOCS 2011. ePrint 2011/344.

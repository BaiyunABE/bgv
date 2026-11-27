# BGV

A FHE implementation for learning, based on Brakerski–Gentry–Vaikuntanathan, *Fully Homomorphic Encryption without Bootstrapping* (ePrint 2011/277).

---

## Roadmap

- [x] LWE 加解密
- [x] BitDecomp / PowersOf2
- [x] 密钥切换
- [ ] 同态加法
- [ ] 同态乘法
- [ ] 重线性化
- [ ] 模数切换
- [ ] BGV 模数链

---

## 约定

- 密文分量和 `bit_decomp` 输入：$[0,q)$
- 解密内积：整数算完再约化到 $(-q/2,q/2]$

---

## 当前状态

```bash
./main.py
```

```
test 1: pass, m == 1
test 2: pass, b @ p == c @ s
test 3: pass, c2 @ s2 - c1 @ s1 = 2
test 4: pass, m == 1
```

测试 3 的残差 2 是密钥切换噪声 $2b^Te$，符合预期。

---

## 参考文献

- C. Gentry. *A Fully Homomorphic Encryption Scheme.* PhD thesis, Stanford University, 2009.
- Z. Brakerski, C. Gentry, V. Vaikuntanathan. *Fully Homomorphic Encryption without Bootstrapping.* ITCS 2012. ePrint 2011/277.
- Z. Brakerski, V. Vaikuntanathan. *Efficient Fully Homomorphic Encryption from (Standard) LWE.* FOCS 2011. ePrint 2011/344.

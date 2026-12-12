# Zenodo 25077247 研究资料

预印本：**FR (Function-of-R) Decoupling-by-Bisection Framework: Discrete Dynamical Analysis of the Collatz Map**

| 项 | 内容 |
| --- | --- |
| 作者 | Ren, Fei；Ren, Fuwen |
| DOI | [10.5281/zenodo.25077247](https://doi.org/10.5281/zenodo.25077247) |
| 版本 | v10，2026-12-11 发布 |
| 许可 | CC BY 4.0 |
| 来源 | https://zenodo.org/records/25077247 |
| 下载 | 2026-12-12，MD5 与 Zenodo 元数据逐一核对一致 |

## 文件

| 文件 | 大小 | MD5 |
| --- | --- | --- |
| `20261211math_bb2_ch.pdf` | 831,637 B | `9b98f653fc0ca895e429bf07bc48f7c4` |
| `20261211math_bb2_en.pdf` | 588,012 B | `ed02a4a11baf849529aa9a2a9086ec05` |
| `collatz.c` | 4,185 B | `5e906bc25af8db3e3eac9048b5b74e7c` |
| `FR_Collatz.lean` | 30,873 B | `27c3288d707210f4953460e42dd644cb` |

上表是 Zenodo 原件的字节数与 MD5，仓库内容与之一致：仓库根目录的 `.gitattributes`
对 `papers/**/*.lean`、`*.c`、`*.pdf` 关掉了行尾转换（本机全局 `core.autocrlf=true`，
不关的话 `collatz.c` 会在入库时被折成 LF、`FR_Collatz.lean` 会在检出时被折成 CRLF，
两者都会让 MD5 对不上）。核对方式：

```bash
python -c "import hashlib,pathlib; p=pathlib.Path('papers/zenodo-25077247/FR_Collatz.lean'); print(len(p.read_bytes()), hashlib.md5(p.read_bytes()).hexdigest())"
```

## 内容速览

- 把奇数写成 `n₀ = 2Q + R`（`R = 1`），将大数量级 `2Q` 与余项 `R` 解耦，
  把 Collatz 迭代展开成 `(Q, R)` 上的确定性系统；
- 用单调不增的 Lyapunov 势 `x = Q/R` 论证 `Q > 0` 时无非平凡 FR 环，
  并指出原映射若有非平凡环，轨道必进入 `Q = 0` 区域；
- 提出两个未证猜想：凹性猜想（首次穿越满足 `R_tc ≤ 14`）与极限截断猜想；
- 穷举 `5 ≤ n ≤ 10^11` 的奇数，只观察到四种首次穿越构型：
  `(1,2)`、`(3,4)`、`(4,5)`、`(13,14)`。

## 阅读提示

- 这是**预印本**，未经同行评议；摘要自己声明**不证明** Collatz 猜想。
- 论文的"无环证明"只在 `Q > 0` 分支成立，`Q = 0` 分支交由未证的凹性猜想处理；
  发散情形则由同样未证的极限截断猜想处理。
- `FR_Collatz.lean` 共 838 行，含 **8 条 `axiom`**、0 处 `sorry`、27 个 `theorem`：
  `pigeonhole`（鸽笼原理，第 183 行）、六条分式序关系占位 `frac_lt_not_eq` / `frac_trans_eq_eq` /
  `frac_trans_lt` / `frac_trans_lt_eq` / `frac_trans_eq_lt` / `frac_eq_refl`（第 482\~521 行）、
  `step_R_pos`（第 528 行）。文件头注释也说明其结论依赖公理，**不是完整的机器验证证明**，
  适合当作框架与接口参考；这 8 条本身都是可证的，只是尚未补上证明。
- `collatz.c` 是配套穷举程序（OpenMP），默认 `N = 100000000000ULL`，
  可 `gcc -O3 -fopenmp collatz.c -o collatz` 复算统计。

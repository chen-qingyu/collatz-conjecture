# arXiv 1909.03562 研究资料

论文：**Almost all orbits of the Collatz map attain almost bounded values**

| 项 | 内容 |
| --- | --- |
| 作者 | Terence Tao |
| arXiv | [1909.03562](https://arxiv.org/abs/1909.03562)（本目录为 v7） |
| 期刊 | *Forum Math. Pi* 10 (2022), Paper No. e12, 56 pp. |
| 版本 | arXiv v7，2026-07-16 修订（初版 2019-09-08） |
| 许可 | arXiv.org perpetual non-exclusive license |
| 来源 | https://arxiv.org/pdf/1909.03562v7 |
| 下载 | 2026-12-16 |

## 文件

| 文件 | 大小 | MD5 |
| --- | --- | --- |
| `1909.03562v7.pdf` | 1,774,306 B | `4c40380cf0d5c40aa5045ea1f31ebec9` |

SHA-256：`62cf49d4d8e8e681c7a4738ebaf56f3dbb7b67de95f37ccbac6e428ef3fc394e`

## 内容速览

- 映射 `Col(N) = 3N+1`（N 奇）、`N/2`（N 偶），`Col_min(N) = inf_n Col^n(N)`。
- 证明：对任意 `f(N) → ∞`，几乎所有 N（对数密度意义）满足 `Col_min(N) ≤ f(N)`，
  即几乎所有轨道最终会掉到任意缓慢增长的阈值以下（「almost bounded」）。
- 此前的 Korec 结果是对任意 `θ > log 3 / log 4 ≈ 0.7924`，几乎处处（自然密度意义）
  有 `Col_min(N) ≤ N^θ`。
- 证明使用 Syracuse 迭代、首次穿越随机变量的近似输运性质，以及 3-adic 循环群上
  某偏斜随机游走特征函数的高频估计。
- 这是「几乎处处」结果，**不证明 Collatz 猜想**；例外集与所有轨道仍未被解决。

## 阅读提示

- 注意「几乎」的密度概念：本文是**对数密度**意义下的 almost all，既不是自然密度，
  更不是对全体正整数。
- 常被引作 Tao 2019；正式期刊版为 2022 年。引用时建议同时列出 arXiv 版本与期刊版。

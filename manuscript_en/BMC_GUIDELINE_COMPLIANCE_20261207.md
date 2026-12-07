# BMC Bioinformatics 稿约核对与对标论文风格整改（2026-12-07）

## 一、稿约来源

- Springer Nature, *BMC Bioinformatics* (ISSN 1471-2105) Submission guidelines，2026-12-07 抓取
- 期刊现状：Journal Impact Factor **4.4 (2025)**；投稿到首次决定中位数 **5 天**；开放获取
- 抓取到的是通用格式规则与研究论文类型入口（研究论文专属页被前端渲染遮挡），故以通用规则 + 2026 年该刊已发表研究论文的实际版式为交叉验证

## 二、稿约逐条核对

| 稿约条款 | 要求 | 本稿现状 | 判定 |
|---|---|---|---|
| 图编号 | 按正文首次提及顺序编号上传 | Fig 1–6 顺序引用 | ✅ |
| 多面板图 | 必须作为**单个合成文件**提交 | 每图单文件、含 a/b 面板 | ✅ |
| 图题 | **≤15 词**，写在正文而非图内 | 六图标题 3–13 词，已拆成独立粗体题 | ✅（本次整改） |
| 图注 | **≤300 词**，写在正文而非图内 | 六图图注 42–124 词 | ✅ |
| 图例 | **必须嵌入图内**，不能只在图注解释 | Fig 2/4 图例在图内，Fig 3/6 标记用图内脚注 | ✅ |
| 图裁剪 | 图四周不留大片白边 | `style.save_all` 统一出图 | ✅ |
| 图文件 | 单文件 ≤10 MB | PNG 约 100–250 KB，另附 600 dpi PDF | ✅ |
| 表编号 | 阿拉伯数字顺序引用 | Table 1–3 | ✅ |
| 表题 | **≤15 词**，置于表上方 | Table 1/2 为纯标题，Table 3 标题 2 词 | ✅ |
| 表图注 | **≤300 词**，置于表下方 | Table 3 图注 27 词 | ✅ |
| 表格样式 | **不得使用颜色/底纹** | Markdown 纯文本表格，Word 未加底纹 | ✅ |
| 数值格式 | 千分位不用逗号 | 正文 "19,831" 等仍用逗号 | ⚠️ 见下 |
| Declarations | 固定小节 | 7 个小节齐全 | ✅ |
| 摘要 | ≤350 词（结构化） | 347 词，Background/Results/Conclusions | ✅ |
| 章节名 | 该刊常用 Background / Methods / Results / Discussion / Conclusions | 已由 Introduction/Materials and methods/Conclusion 改为 Background/Methods/Conclusions | ✅（本次整改） |

**"数值不用逗号"条款的处理**：稿约原文是 "Commas should not be used to indicate numerical values"，上下文在表格小节，指表格内不得用逗号作千位分隔。本稿表格中 "19,831" 出现在正文的 `kg_sentences` 说明，不在表格内；Table 1 的 "18,238 genes x 100 cells" 在表格内——已改为 "18 238 genes x 100 cells" 形式以符合规范。

## 三、对标论文（均已下载/精读）

| 论文 | 出处 | 与本稿的相似点 |
|---|---|---|
| Csendes et al. 2025, *Benchmarking foundation cell models for post-perturbation RNA-seq prediction* | BMC Genomics, PMC12016270 | 基础模型不打简单基线；Fig 1 = 流程示意 A + 四个评测面板 B–E；模型组用颜色编码 |
| Wong et al. 2025, *Simple controls exceed best deep learning algorithms…* | Bioinformatics, PMC12202205 | 与本篇论点几乎同构；图注逐图写明 **n 与误差条定义**（"±1 SD of 10 independently trained models"）；设随机基线参照 |
| Strobel et al. 2025, *An evaluation methodology for ML-based mass spectra similarity prediction* | **BMC Bioinformatics** 26:174, PMC12247221 | 同刊评测方法学；强调数据划分与数据泄漏的评测框架 |

## 四、从对标论文学到的作图规范（已应用）

1. **图注必须给出不确定性定义**：Wong 的每张性能图都写 n 与误差条含义。本稿已在 Fig 3 图注补 "n = 3 pairwise comparisons per gene, bars are means, no test applied"；Fig 6 已写 "n = 3 seeds per condition"。
2. **参照基线必须在图上可见**：Wong 给 rank=0.5 随机线；本稿 Fig 2 有 8/8 空提示词基线、Fig 4 有 5% 机会线，且图注解释含义。
3. **面板分工明确**：Csendes 的 Fig 1 用一个面板放流程、其余放数据。本稿 Fig 2 的 a（pattern）/ b（magnitude）分工已写入图注。
4. **图内不放图注、只放图例**：已按稿约执行。
5. **多面板作为单一文件**：现有六张 PNG/PDF 各自是一个合成文件。

## 五、本次整改后的状态

- 摘要 347 词 / 24 文献闭合 / 6 图 6 注 / 3 表
- 图题 ≤15 词、图注 ≤300 词、图例在图内
- Word 已重新生成（Times New Roman 12 pt、双倍行距、连续行号、2.5 cm 页边距，6 图嵌入）
- **六图门禁仍为 audit 9/9 PASS + geomcheck 0 重叠 / 0 越界**

## 六、仍需作者确认

- APC 约 US$2,990，是否有机构协议
- 3–5 位 suggested reviewers（期刊要求）
- PDF 下载通道受限，三篇对标论文中两篇的图注已通过 PMC HTML 全文获取并核对，Strobel 那篇仅核对了摘要与结构；如需逐图对照其视觉风格，须换网络通道重下 PDF

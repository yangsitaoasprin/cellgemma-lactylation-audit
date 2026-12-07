# -*- coding: utf-8 -*-
r"""自建基因集：乳酸化轴与组蛋白修饰机器。

MSigDB Hallmark 没有乳酸化/组蛋白修饰签名，而这正是本课题的核心维度，
因此按文献手工构建。每个集合的成员选择依据如下：

KLA_WRITERS  乳酸化写入酶
  AARS1 —— 2024 年多项研究报道丙氨酰-tRNA 合成酶可作为乳酸转移酶，
           以乳酰-CoA 为供体在蛋白赖氨酸上写乳酸化（本课题主线）。
  EP300 / CREBBP —— p300/CBP 具有乳酸转移酶活性，是经典的乳酸化写入酶。
  KAT2A（GCN5）、KAT5（TIP60）、KAT7（HBO1）、KAT8（MOF）、
  KAT6A/KAT6B、ELP3 —— 组蛋白乙酰转移酶家族成员，多篇报道具备或参与
           乳酸化修饰（其中 KAT2A 报道最明确）。

KLA_ERASERS  乳酸化擦除酶
  HDAC1-3、HDAC6、HDAC8 —— 锌依赖组蛋白去乙酰化酶，具去乳酸化酶活性。
  SIRT1-4、SIRT6 —— NAD+ 依赖去乙酰化酶，SIRT1/2/3 报道可去乳酸化。

GLYCOLYSIS_LACTATE  糖酵解—乳酸生成与转运轴
  己糖激酶→磷酸果糖激酶→醛缩酶→GAPDH→PGK→PGAM→烯醇化酶→丙酮酸激酶
  全链条，加乳酸脱氢酶 LDHA/B/C、单羧酸转运体 SLC16A1/A3/A4/A7、
  线粒体丙酮酸载体 MPC1/2、丙酮酸脱氢酶激酶 PDK1-4、以及 HIF1A/MYC/SLC2A1
  这几个上游调控者。

LACTATE_RECEPTOR  乳酸受体
  HCAR1（即 GPR81，经典乳酸受体）、GPR4、OXGR1。

组蛋白修饰四大类机器（与"磷酸化/乙酰化/甲基化"评价直接相关）：
  HISTONE_ACETYLTRANSFERASE / HISTONE_DEACETYLASE
  HISTONE_METHYLTRANSFERASE / HISTONE_DEMETHYLASE
  HISTONE_PHOSPHO_KINASE / HISTONE_PHOSPHATASE

ISR_CORE  整合应激反应核心（沿用本课题此前 16 基因口径，作为阳性对照）
"""

CUSTOM_SETS = {
    "KLA_WRITERS": [
        "AARS1", "EP300", "CREBBP", "KAT2A", "KAT2B", "KAT5", "KAT6A",
        "KAT6B", "KAT7", "KAT8", "ELP3",
    ],
    "KLA_ERASERS": [
        "HDAC1", "HDAC2", "HDAC3", "HDAC6", "HDAC8",
        "SIRT1", "SIRT2", "SIRT3", "SIRT4", "SIRT6",
    ],
    "GLYCOLYSIS_LACTATE": [
        "HK1", "HK2", "HK3", "GPI", "PFKL", "PFKM", "PFKP",
        "PFKFB1", "PFKFB2", "PFKFB3", "PFKFB4",
        "ALDOA", "ALDOB", "ALDOC", "TPI1", "GAPDH", "PGK1",
        "PGAM1", "PGAM2", "ENO1", "ENO2", "ENO3", "PKM", "PKLR",
        "LDHA", "LDHB", "LDHC",
        "SLC16A1", "SLC16A3", "SLC16A4", "SLC16A7",
        "MPC1", "MPC2", "PDK1", "PDK2", "PDK3", "PDK4", "PDP1",
        "HIF1A", "MYC", "SLC2A1", "SLC2A3",
    ],
    "LACTATE_RECEPTOR": ["HCAR1", "GPR4", "OXGR1"],
    "HISTONE_ACETYLTRANSFERASE": [
        "KAT2A", "KAT2B", "KAT5", "KAT6A", "KAT6B", "KAT7", "KAT8",
        "EP300", "CREBBP", "ELP3", "HAT1", "NCOA1", "NCOA2", "NCOA3", "TAF1",
    ],
    "HISTONE_DEACETYLASE": [
        "HDAC1", "HDAC2", "HDAC3", "HDAC4", "HDAC5", "HDAC6", "HDAC7",
        "HDAC8", "HDAC9", "HDAC10", "HDAC11",
        "SIRT1", "SIRT2", "SIRT3", "SIRT4", "SIRT5", "SIRT6", "SIRT7",
    ],
    "HISTONE_METHYLTRANSFERASE": [
        "EZH1", "EZH2", "EHMT1", "EHMT2", "SETD1A", "SETD1B", "SETDB1",
        "SETDB2", "SUV39H1", "SUV39H2", "KMT2A", "KMT2B", "KMT2C", "KMT2D",
        "KMT5A", "KMT5B", "KMT5C", "DOT1L", "ASH1L", "NSD1", "NSD2", "NSD3",
        "SMYD1", "SMYD2", "SMYD3", "SMYD4", "SMYD5",
        "PRMT1", "PRMT5", "PRMT6", "PRMT7", "CARM1",
    ],
    "HISTONE_DEMETHYLASE": [
        "KDM1A", "KDM1B", "KDM2A", "KDM2B", "KDM3A", "KDM3B",
        "KDM4A", "KDM4B", "KDM4C", "KDM4D",
        "KDM5A", "KDM5B", "KDM5C", "KDM5D",
        "KDM6A", "KDM6B", "KDM7A", "KDM8", "PHF8", "JARID2",
    ],
    "HISTONE_PHOSPHO_KINASE": [
        "RPS6KA1", "RPS6KA2", "RPS6KA3", "RPS6KA4", "RPS6KA5", "RPS6KB1",
        "AURKA", "AURKB", "AURKC", "PRKACA", "PRKACB", "PRKACG",
        "ATM", "ATR", "PRKDC", "CHEK1", "CHEK2", "TTK",
        "NEK6", "BUB1", "BUB1B", "PLK1",
    ],
    "HISTONE_PHOSPHATASE": [
        "PPP1CA", "PPP1CB", "PPP1CC", "PPP2CA", "PPP2CB",
        "PPP4C", "PPP6C", "PHLPP1", "PHLPP2",
        "DUSP1", "DUSP2", "DUSP4", "DUSP5", "DUSP6",
    ],
    "ISR_CORE": [
        "ATF4", "DDIT3", "DDIT4", "TRIB3", "CHAC1", "XBP1", "GDF15",
        "TXNIP", "MTHFD2", "SHMT2", "PHGDH", "EIF4EBP1", "ASNS",
        "SESN2", "ATF3", "CEBPB",
    ],
}

# 小基因集的超几何检验需要最低成员数，4 个以下的集合只报告不做检验
MIN_SIZE_FOR_TEST = 5

# PGAA × PerturbShift-UQ 整合目标状态报告

日期: 2026-07-17

## 目标

将 PGAA（分布感知扰动响应检测）与 PerturbShift-UQ（OOD 预测 + UQ）结合，
扩展 benchmark，形成 Cell Systems / Nature Computational Science 级别论文。

## 已完成

### 1. 桥接模块 (`src/perturbshift_uq/pgaa_bridge.py`)
- `PerturbationDataset` → PGAA-W/PGAA-H 自动转换
- 支持 target gene 自动提取 / 手动 mapping
- unit-level headroom score 聚合（含 pi0 校准诊断）
- 7 个单元测试通过

### 2. 5 个数据集 PGAA headroom 分析

| 数据集 | perturbations | 状态 |
|---|---|---|
| Papalexi/Satija 2021 ECCITE | 9 | ✅ |
| Schraivogel/Steinmetz 2020 | 12 | ✅ |
| Datlinger/Bock 2017 TCR CRISPR | 9 | ✅ |
| Datlinger/Bock 2021 TCR CRISPR | 12 | ✅ |
| Norman/Weissman 2019 K562 CRISPRa | 6 | 🔄 计算中 |

### 3. Headroom vs Prediction Error 关联分析
- 聚合 leave-study + null-guard + OOD: r=0.27, p<1e-30 (n=3,705 units)
- Leave-study-out: r=0.07, p=0.005 (n=1,886 units)
- 高 headroom 单元有更大的 mean predictor overreach

### 4. 论文草稿
- `docs/PGAA_HEADROOM_MANUSCRIPT_SKELETON.md`
- `manuscript/HEADROOM_MANUSCRIPT_DRAFT.md`

## 待完成

1. **Norman 2019 headroom 完成**（计算中）
2. Replogle 2022 K562 essential (1.5GB) 下载 + headroom
3. 2000 permutations 重新跑全部 headroom
4. PGAA-H pi0 校准诊断（bridge 模块已支持，待数据）
5. Figure generation
6. 最终 manuscript 润色
7. Cover letter

## 关键限制

当前 benchmark 以 null-dominated units 为主。
Norman 2019 的 CEBPE 是 PGAA-H 已知最强信号（ELANE rank 57 vs 1661 by PGAA-W），
是展示 headroom-aware prediction 价值的关键 case。

## 质量

- pytest: 78 passed
- ruff: All checks passed
- mypy src: Success

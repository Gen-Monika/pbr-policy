# 许可与分发说明

本项目的原创代码适用 BSD 3-Clause（见 `LICENSE`）。仓库提供策略实现、接入补丁与基准测试组件，但不打包分发完整的第三方宿主求解器；源自或沿用自上游开源项目的组件保留其各自原有许可，来源与适用范围说明如下。

## 组件来源与许可范围

- **本项目原创策略与接入代码（BSD 3-Clause）**：
  - `code/aspect_pbr/`、`code/moose_pbr/`、`code/lamem_pbr/`、`code/elmer_opm/`（以及 `reproduce/contrib/` 中对应的策略头文件、Fortran 模块与接入补丁）提供本项目的策略实现与接入补丁；其中统一差异补丁保留定位修改所需的上游上下文行。
  - `proof/` 下的 Lean 4 形式化证明源码与 `code/figs/`、`code/wallclock_analysis/` 等分析绘图脚本为本项目原创代码。
- **含 OpenFOAM 上游派生片段的插件与微基准组件（适用 OpenFOAM 的 GPL-3.0-or-later 许可）**：
  - `code/pbrDICFrozen/`、`code/pbrGAMG/`、`code/pbrPETSc/`、`code/pbrSolverTimer/` 以及 `reproduce/contrib/openfoam-petsc/` 中的对应组件构建于 OpenFOAM 接口之上，并包含沿用自 OpenFOAM 上游源码的片段（包括 `DICPreconditioner.C` 的 DIC 构建/应用例程、`lduMatrix::Amul` 内部循环与 `PCG` 求解计时封装），其使用与再分发遵循 OpenFOAM 上游许可条款。
- **上游算例输入文件**：
  - `reproduce/cases/` 中基于各宿主官方案例修改的算例输入文件保留各自上游项目的许可条款。

## 宿主求解器获取与许可

使用前需依各宿主软件自有许可协议另行获取对应求解器：

| 软件 | 许可 |
|---|---|
| ASPECT | GPL-2.0-or-later |
| MOOSE | LGPL-2.1 |
| LaMEM | 见其仓库 |
| Elmer | GPL-2.0 |
| OpenFOAM | GPL-3.0-or-later |
| PETSc | BSD-2-Clause |

用户在将本仓库中的模块、插件或补丁编译链接至特定宿主软件后，生成的组合产物须遵守相应宿主软件及其上游组件的许可条款。

## 数据与引用

- `data/` 与 `reproduce/expected/` 下的实测数据可随代码一并使用，引用时请注明本仓库与论文。
- 论文文稿与第三方文献不随本仓库分发；引用格式见根目录 `README.md`。

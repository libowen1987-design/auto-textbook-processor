# 🔬 Auto-Textbook-Processor & Electromagnetism Notes

> **27 本教材目录（电磁/微波/EMC）+ 3 个电力电子教材体系 = 合计 30 个教材体系 · 电力电子学慕课数字化笔记 · 1,200+ 张科学图表 · 350+ 份可运行代码**

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/yourusername/auto-textbook-processor.svg?style=social)](https://github.com/yourusername/auto-textbook-processor/stargazers)

---

## ⚠️ 免责声明（重要）

> **本项目不包含任何受版权保护的原版 PDF 或电子书文件。**
>
> 所有内容均为个人学习笔记、基于物理定律的原创 Python 仿真代码、以及从公开公式推导生成的科学图表，属于合理使用（Fair Use）。
>
> 本项目仅包含个人对基本电磁学理论的理解与代码实现，不对任何教材内容主张版权。如需原书请通过正规渠道**购买支持正版**。

---

## 📖 项目简介

本项目是本人历时多年积累的**电磁场与微波技术**学习资源库，包含：

- 📚 **27 本教材目录**的系统性学习笔记（Markdown + LaTeX 公式，目录全清单见下）；另有 **3 个电力电子教材体系**（王兆安《电力电子技术》/ 陈坚《电力电子学》/ Kassakian《Principles of Power Electronics》）并入电力电子慕课轨道，教材体系合计 30
- ⚡ **电力电子学第二条学习轨道**（`study_notes/pe_power_electronics_course/`）：依据哈工大/华中科大慕课大纲与王兆安《电力电子技术》等公开书目整理，公式自主推导、代码自主编写。**全 8 章已于 2026-12-03 完成**（器件→整流→逆变→DC-DC→AC-AC→PWM/软开关→驱动保护磁件→应用专题，收官章聚焦开关电源/电机驱动/新能源/工程机械电动化）
- 🧲 **电磁学精读第三条学习轨道**（`study_notes/em_electromagnetics_course/`，2026-12-04 启动）：从 Paul《Introduction to Electromagnetic Compatibility》精读起步，**全 11 章已于 2026-12-13 完成**（EMC 问题框架 + 法规限值 + 频域频谱 + 传输线 + 非理想器件 + 传导发射 + 天线 + 辐射发射 + 串扰 + 屏蔽 + 系统设计，累计底本勘误 27 处均带数值证据；全书总索引与收官统计已产出（EM_paul_master_index.md + 勘误地图），下一轨道 Harrington《时谐电磁场》**ch1（2026-12-15，4 处底本勘误 + 4 项判决）与 ch2 波动学引论（2026-12-16，4 处底本勘误 + 5 项判决）与 ch3 定理与概念（2026-12-17，5 处底本勘误 + 6 项判决）与 ch4 平面波函数（2026-12-18，6 处底本勘误 + 6 项判决）与 ch5 柱面波函数（2026-12-19，6 处底本勘误 + 6 项判决 + 附加判决 1 组）与 ch6 球面波函数（2026-12-20，12 处底本勘误 + 7 项判决）与 ch7 微扰法与变分法（2026-12-21，8 处底本勘误 + 7 项判决）、ch8 微波网络（2026-12-22，7 处底本勘误 + 6 项判决）已完成；Harrington 全书（ch1–ch8）收官（ch09 不存在，底本探测确认）；转 Pozar《Microwave Engineering》4e 轨道，ch5 阻抗匹配与调谐（2026-12-23，5 处底本勘误 + 5 项判决）、ch6 微波谐振器（2026-12-24，5 处底本勘误 + 6 项判决）、ch7 功分器与耦合器（2026-12-25，9 处底本勘误 + 6 项判决）、ch8 微波滤波器（2026-12-26，5 处底本勘误 + 3 口径注记 + 6 项判决）、ch9 铁氧体器件（2026-12-27，5 处底本勘误 + 2 口径注记 + 6 项判决）、ch10 微波放大器设计（2026-12-28，6 处底本勘误 + 3 口径注记 + 6 项判决）、ch11 振荡器与混频器（2026-12-29，6 处底本勘误 + 3 口径注记 + 6 项判决）、ch12 微波系统概论（2026-12-30，6 处底本勘误 + 3 口径注记 + 6 项判决）、ch13 噪声与非线性失真（2026-12-31，3 处底本勘误 + 3 口径注记 + 6 项判决）、ch14 有源射频与微波器件（2027-01-01，1 处底本勘误 + 4 口径注记 + 6 项判决）已完成，**Pozar 轨道（ch5–ch14，4e 正文全覆盖、无 ch15）收官**；转 Taflove《Computational Electrodynamics》3e FDTD 轨道，ch1 进入21世纪的电动力学（2027-01-02，0 处底本勘误 + 3 口径注记 + 6 项判决，自写 Yee FDTD 仿真器判决定性导引章）已完成**）；以本仓库各书 `notes/` 完整精洗版为底本，数值验证代码自主编写
- 💻 **350+ 个可运行的 Python 仿真程序**（覆盖传输线、天线、FDTD、FEM、散射、电力电子拓扑等）
- 📊 **1,200+ 张科学图表**（由代码生成，非扫描件，展示电磁场分布、频响特性、史密斯圆图等）
- 🤖 **多平台教材数字化技能**（`skills/textbook-digitizer/`）：平台中立的六阶段流水线，面向 OpenClaw / Claude Code / 飞书 Aily 等任意 AI agent 平台（OpenClaw 适配保留于 `openclaw_skills/`）

### 覆盖的主要教材

| 领域 | 代表书籍 |
|------|---------|
| 电磁场理论 | Griffiths《Introduction to Electrodynamics》, Jackson《Classical Electrodynamics》 |
| 微波工程 | Pozar《Microwave Engineering》, Collin《Foundations for Microwave Engineering》 |
| 天线 | Balanis《Antenna Theory》, Kraus《Antennas》 |
| 计算电磁学 | Taflove《Computational Electrodynamics》, Jin《The Finite Element Method》 |
| 微波技术 | 梁昌洪《简明微波》, 廖承恩《微波技术基础》 |
| 经典电动力学 | Landau《Electrodynamics of Continuous Media》, 郭硕鸿《电动力学》 |
| **电力电子学** | 王兆安《电力电子技术》（哈工大慕课体系）, 陈坚《电力电子学》（华中科大慕课体系）, Kassakian《Principles of Power Electronics》（MIT OCW） |
| **电磁兼容** | Paul《Introduction to Electromagnetic Compatibility》（精读轨道底本）, Bogatin, zhang_emc, hemming |
| **数值方法/散射** | Harrington《Time-Harmonic Electromagnetic Fields》（下一精读底本）, Tsang 散射, Chew, Sheng & Song |

**27 本教材目录全清单**（`study_notes/` 下，2026-12-15 逐目录核验）：balanis, bogatin, bondeson, cheng, chew, collins, griffiths, guoshuohong, harrington, hemming, houle_sullivan, jackson, jin, kraus, landau, liangchanghong, liaochengeng, ludwig, paul_emc, pozar, razavi, sadiku, sheng_song, taflove, tsang_scattering, xiechufang, zhang_emc —— 另有 2 个课程轨道目录：`pe_power_electronics_course/`（全 8 章）、`em_electromagnetics_course/`（Paul 全 11 章收官）。历史版本（README_orig）的「29 本 / 314 章」为上游模板口径，与仓库实际目录数不符，以此处实测为准。

---

## 📂 目录结构

```

auto-textbook-processor/
├── .gitignore                     # 过滤原始PDF等版权材料
├── README.md                      # 本文件
├── LICENSE                        # MIT License
│
├── skills/                        # 多平台教材数字化技能（规范版）
│   └── textbook-digitizer/
│       ├── SKILL.md               # 平台中立的六阶段流水线定义
│       └── references/            # OCR/模板/审计参考
│
├── openclaw_skills/               # OpenClaw 适配（向后兼容入口）
│   ├── SKILL.md                   # 指向规范版的适配说明
│   ├── textbook-digitizer.skill   # 触发器配置
│   └── references/                # OCR/模板/审计参考
│
├── study_notes/                   # 全部教材（按书名/课程分目录）
│   ├── {book_name}/               # 27 本教材目录（含 paul_emc、harrington 等，全清单见「项目简介」）
│   │   ├── notes/                 .md 中英双语笔记
│   │   ├── code/                  .py 例题复现代码
│   │   └── figures/               .png 科学图表（本地，未推送GitHub）
│   ├── pe_power_electronics_course/   # 电力电子学慕课轨道（2026-11 起，全8章完成）
│       ├── README.md              学习计划与参考来源
│       ├── notes/                 PE_ch01–08 章节笔记（Markdown+LaTeX，全8章完成）
│       ├── code/                  每章复现代码（已运行验证）
│       └── figures/               .svg 图表（代码可再生成）
│   └── em_electromagnetics_course/    # 电磁学精读轨道（2026-12-04 起，进行中）
│       ├── README.md              精读计划（Paul EMC 起步）与质量标准
│       ├── notes/                 EM_paul_ch01-11… + Harrington/Pozar/Taflove 精读笔记（Paul/Harrington/Pozar 三书收官）
│       ├── code/                  数值验证代码（已运行验证，含收官统计脚本）
│       └── figures/               88 张 .svg 图表（代码可再生成）
│
├── assets/                        # 项目资产
│   ├── sponsor_alipay_qr.png      # 支付宝赞赏码
│   └── sponsor_wechat_qr.png      # 微信赞赏码
│
└── [其他文件]
```
## 🛠️ 快速开始

### 环境依赖

```bash
pip install numpy matplotlib scipy scikit-rf pyfmm pymupdf pdfplumber

# 可选：科学绘图风格
pip install scienceplots
```

### 运行示例

```bash
# 复现 Pozar 微波工程 第4章 阻抗匹配实例
python study_notes/pozar/code/pozarch04_examples.py

# 生成 Balanis 天线方向图
python study_notes/balanis/code/balanisch06_examples.py

# FDTD 电磁场传播可视化
python study_notes/taflove/code/taflove_fdtd_1d.py

# 电力电子：单相全控桥 α 扫描 + 三相整流 + 电容滤波谐波谱
python study_notes/pe_power_electronics_course/code/pe_ch02_rectifier.py

# 电力电子 ch08：反激CCM/正激应力/FOC电流环/光伏MPPT/LCL 验证（全8章收官）
python study_notes/pe_power_electronics_course/code/pe_ch08_applications.py
```

### 生成图表

```bash
python study_notes/pozar/code/pozarch04_examples.py
# 输出: study_notes/pozar/figures/ex04_01_series_impedance.png
```

---

## 📊 成果统计

| 指标 | 数量 |
|------|:----:|
| 覆盖教材 | **27 本教材目录 + 3 个电力电子教材体系 = 30 个教材体系；另有 2 个课程轨道（电力电子慕课全 8 章 / 电磁学精读，Paul 收官、Harrington 收官、Pozar 收官、Taflove ch1 完成）** |
| Python 代码文件 | **350+ 个** |
| 生成图表 | **1,200+ 张** |
| 覆盖章节 | **342 章节（电磁学）+ 8 章（电力电子，2026-12-03 全部完成）+ 电磁学精读进行中（Paul 全 11 章收官 2026-12-13；Harrington ch1 完成 2026-12-15、ch2 完成 2026-12-16、ch3 完成 2026-12-17、ch4 完成 2026-12-18、ch5 完成 2026-12-19、ch6 完成 2026-12-20、ch7 完成 2026-12-21、ch8 完成 2026-12-22；Harrington 收官→转 Pozar，ch5 完成 2026-12-23、ch6 完成 2026-12-24、ch7 完成 2026-12-25、ch8 完成 2026-12-26、ch9 完成 2026-12-27、ch10 完成 2026-12-28、ch11 完成 2026-12-29、ch12 完成 2026-12-30、ch13 完成 2026-12-31、ch14 完成 2027-01-01；Pozar 收官→转 Taflove，ch1 完成 2027-01-02）** |
| 教材数字化技能 | **1 个（多平台版 + OpenClaw 适配）** |

---

## 🤝 支持与打赏

如果这个项目对你的学习或研究有帮助，欢迎通过以下方式支持：

### GitHub Sponsors
[![GitHub Sponsor](https://img.shields.io/badge/GitHub-Sponsor-ea4aaa?style=for-the-badge&logo=github)](https://github.com/sponsors/yourusername)

### Buy Me a Coffee
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?style=for-the-badge&logo=buy-me-a-coffee)](https://www.buymeacoffee.com/yourusername)

### 微信 / 支付宝赞赏码

> 感谢您的支持！
>
> <img src="assets/sponsor_wechat_qr.png" width="200" alt="WeChat QR" /> <img src="assets/sponsor_alipay_qr.png" width="200" alt="Alipay QR" />

---

## 📄 License

本项目采用 [MIT License](LICENSE)。

- ✅ 可以： fork、star、提交 PR、学习参考
- ✅ 可以：基于原创代码进行修改和再发布
- ❌ 禁止：将本项目包含的笔记/代码声称是你原创的教材内容
- ❌ 禁止：使用本项目名义分发未经授权的教材 PDF

---

## 🙏 致谢

- **教材作者们**：感谢所有电磁学与电力电子学教材作者的卓越工作
- **公开课程资源**：中国大学MOOC（哈工大/华中科大电力电子课程）、MIT OpenCourseWare
- **开源社区**：感谢 `numpy`、`scipy`、`matplotlib`、`scikit-rf` 等项目的维护者
- **AI Agent 平台**：textbook-digitizer 技能已升级为多平台版本（OpenClaw / Claude Code / 飞书 Aily 等），感谢各平台提供的 agent 运行环境


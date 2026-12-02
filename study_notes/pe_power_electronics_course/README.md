# 电力电子学 MOOC 教材数字化笔记（Power Electronics）

> 电磁学 27 本教材之外的第二条学习轨道：**电力电子学**，依据公开大学慕课大纲（哈工大《电力电子技术》/ 华中科大《电力电子学》/ MIT OCW 6.622）与公开书目（王兆安《电力电子技术》第5版等）整理，公式自主推导、代码自主编写，不含任何教材原文复制。

## 目录结构

```
pe_power_electronics_course/
├── README.md          # 本文件
├── notes/             # 章节笔记（Markdown + LaTeX，每章 ≥5KB，含溯源）
│   ├── PE_ch01_intro_devices.md    绪论与功率半导体器件
│   ├── PE_ch02_rectifier.md        整流电路（不控/相控/有源逆变）
│   ├── PE_ch03_inverter.md         逆变电路（电压型/三相/SPWM）
│   ├── PE_ch04_dcdc.md             DC-DC 斩波（基本族+隔离族）
│   ├── PE_ch05_acac.md             AC-AC 变换（调压/周波变流器）
│   ├── PE_ch06_pwm_softswitch.md   PWM 控制技术与软开关/谐振变换器
│   └── PE_ch07_drive_protect.md    驱动、保护、缓冲电路、磁性元件设计
├── code/              # 复现代码（每章对应，已运行验证）
│   └── pe_ch0X_*.py
└── figures/           # 代码生成的 SVG 图表（运行代码亦可再生成）
```

## 运行

```bash
pip install numpy matplotlib scipy
python notes/../code/pe_ch02_rectifier.py   # 任意一章，输出到 ../figures/
```

## 章节推进计划

| 序 | 章节 | 状态 |
|----|------|------|
| 01 | 绪论与功率半导体器件（二极管/晶闸管/MOSFET/IGBT/SiC/GaN） | ✅ |
| 02 | 整流电路（不控/相控、有源逆变、6k±1 谐波） | ✅ |
| 03 | 逆变电路（三相方波 0.78Ud、SPWM 线性调压、单极性倍频） | ✅ |
| 04 | DC-DC 斩波（Buck/Boost/Buck-Boost/反激/正激/全桥，CCM/DCM 边界） | ✅ |
| 05 | AC-AC 变换（交流调压、调功、周波变流器 f_o≤f_1/3） | ✅ |
| 06 | PWM 控制技术与软开关/谐振变换器（利用率0.866→1.0、滞环跟踪、ZVS/ZCS、PSFB） | ✅ |
| 07 | 驱动、保护、缓冲电路、磁性元件（RCD缓冲、栅驱权衡、AP法选芯） | ✅ |
| 08 | 应用专题（开关电源/电机驱动/新能源/工程机械电动化） | ⬜ |

## 质量标准（对齐 textbook-digitizer 审计）

每章：笔记 ≥5KB、LaTeX `$`/`$$` 配对、代码 `exit 0`、图 ≥1 张、头部注明 Source。
分级：🟢 A ≥15KB+代码+≥2图 · 🟡 B 5–15KB · 🟠 C 稀疏 · 🔴 D <5KB 返工。

## 主要参考来源（公开资源）

- 哈尔滨工业大学《电力电子技术》中国大学MOOC（王兆安体系，第18次开课）
- 华中科技大学《电力电子学》中国大学MOOC（陈坚《电力电子学》第3版体系）
- MIT OCW 6.334 / 6.622 Power Electronics（Kassakian《Principles of Power Electronics》）
- 刘进军、王兆安《电力电子技术》第6版，机械工业出版社 2022（第7章 PWM 控制技术 / 第8章 软开关技术）
- Erickson & Maksimovic《Fundamentals of Power Electronics》



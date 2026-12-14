# Paul《电磁兼容导论》全书总索引（收官整理）

> Source：Paul, Clayton R., *Introduction to Electromagnetic Compatibility*, 2nd ed., Wiley 2006。
> 精读底本：本仓库 `study_notes/paul_emc/notes/` 各章精洗版。
> 整理时间：2026-12-14（电磁学精读轨道收官轮，总第 19 轮）。
> 全 11 章于 2026-12-04 ~ 12-13 共 10 轮读完，每日 1 章、无断档。统计口径由 `code/em_paul_master_summary.py` 断言复现（7 组断言，exit 0）。

## 1. 全书概览

- **章数 / 轮数**：11 章 / 10 轮（ch1-2 合并为 1 轮），2026-12-04 ~ 12-13，连续 10 天。
- **笔记**：10 篇共 **115.8 KB**（118 562 B），每篇 ≥5 KB，最大 ch07 天线 16.8 KB；公式全部独立推导、注明来源。
- **代码**：章节脚本 10 个 + 收官统计脚本 1 个，全部可运行、断言通过。
- **配图**：31 张 SVG（章节图 30 张 + 本收官勘误地图 1 张）。
- **底本勘误**：**27 处**，全部带数值证据（独立推导 + 代码复现），分布于 ch5–ch11 共 7 章；ch1–ch4 未发现实质错误。
- **判决**：对底本公式/算例做出"判对/判自洽/判错"的数值裁决，headline 判决 15 项（ch7×2、ch8×1、ch9×4、ch10×4、ch11×4），另有每章代码断言级复核。

## 2. 章节地图

| 章 | 主题 | 完成日 | 笔记 | 勘误 | 一句话要点 |
|----|------|--------|------|------|-----------|
| 01-02 | EMC 问题框架 + 法规限值 | 12-04 | 10.8 KB | 0 | 三要素（源-耦合-受体）与电尺寸判据；FCC/CISPR/MIL-STD-461E/DO-160E/车辆 CISPR 12·25·SAE J551·J1113 限值体系与 LISN 角色 |
| 03 | 频域与频谱 | 12-05 | 7.8 KB | 0 | 梯形脉冲双 sinc 包络：$20\lg\lvert\sin x/x\rvert$ 三段折线；带宽三约定与 $BW\approx 1/(\pi\tau_r)$；占空比漂移与振铃对包络的破坏 |
| 04 | 传输线 | 12-06 | 10.6 KB | 0 | 电报方程与 TEM 静场等价；反弹图振铃判据；$\lambda/4$ 变换与趋肤损耗 |
| 05 | 非理想器件 | 12-07 | 9.7 KB | **2** | 电容 SRF 与分流、电感镜像、磁珠复磁导率；器件高频模型决定滤波器真实频响 |
| 06 | 传导发射 | 12-08 | 14.6 KB | **3** | LISN 是标准化界面；CM/DM 分解与相位诊断；插入损耗 datasheet 陷阱；π 滤波器 X/Y 电容安全不对称 |
| 07 | 天线 | 12-09 | 16.8 KB | **7** | 赫兹偶极/小环对偶；天线因子闭合测量链；Friis 传输与地面反射多径；双锥与 LPDA |
| 08 | 辐射发射 | 12-10 | 13.9 KB | **5** | 共模电流 µA 级即触限（2500×/68 dB 口径）；电流探头预合规判据；屏蔽层转移阻抗 |
| 09 | 串扰 | 12-11 | 11.4 KB | **2** | 三导体传输线单位长度参数；容性/感性主导判据；FEXT 抵消机理 |
| 10 | 屏蔽 | 12-12 | 11.1 KB | **5** | $SE=A+R+M$ 三分量与精确级数等价；近场波阻抗；孔缝-波导通风；低频磁场屏蔽失效区 |
| 11 | 系统设计 | 12-13 | 9.0 KB | **3** | 叠层/接地/去耦/滤波/线缆/机箱的整机编排；过孔电感、去耦分工、ESD 与布线规则 |

章节笔记（GitHub）：
[ch01-02](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch01-02_intro_limits.md) · [ch03](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch03_spectra.md) · [ch04](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch04_lines.md) · [ch05](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch05_components.md) · [ch06](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch06_conducted.md) · [ch07](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch07_antennas.md) · [ch08](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch08_radiated.md) · [ch09](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch09_crosstalk.md) · [ch10](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch10_shielding.md) · [ch11](https://github.com/libowen1987-design/auto-textbook-processor/blob/main/study_notes/em_electromagnetics_course/notes/em/EM_paul_ch11_systemdesign.md)

## 3. 底本勘误总表（27 处）

### ch5 非理想器件（2 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 1 | (5.13) | 电容高频阻抗分子虚部 $\mathrm{j}\omega/(RC)$ → $\mathrm{j}\omega L/(RC)$ | 量纲检查失败，修正后高频极限回到 $\mathrm{j}\omega L$ |
| 2 | §5 算例 | 电感 1.2 mH → **1.2 µH** | 由 SRF 110 MHz + 寄生 1.7 pF 反推；1.7 fF 物理不可能 |

### ch6 传导发射（3 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 3 | LISN 表头 | 50 mH → **50 µH** | 表内三阻抗值反推；CISPR 16-1-2 / Tektronix / Tekbox 交叉证据 |
| 4 | LISN 表 | 1 mF → **1 µF** | 表内三阻抗值反推；正文 2.65 kΩ 与 1 µF 自洽 |
| 5 | §6.4 | 时钟 50 MHz → **50 kHz** | 3/4 次谐波 150/200 kHz 恰在传导频段内，50 MHz 讲不通 |

### ch7 天线（7 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 6 | (7.1c-f) | 完全场表达式乱码 | 量纲检查失败 |
| 7 | §7.1.1 | $R_{rad}=7.9\ \mathrm{m}\Omega@3\ \mathrm{MHz}$ → **7.9 µΩ** | $I=\sqrt{1\ \mathrm{W}/R}=356\ \mathrm{A}$ 反证 |
| 8 | (7.21) | 多乘 4.77 | $\eta_0/8\pi^2$ 即系数本身，否则 $R=349\ \Omega\ne73\ \Omega$ |
| 9 | 增益 | dB 基准混乱：1.76/2.15/5.17 是 dBi 值 | 正确 dBd 口径 −0.39/0/+3.01 |
| 10 | Friis (7.71) | $\sqrt{60P_TG_T/d}$ → $\sqrt{60P_TG_T}/d$ | 量纲 $\mathrm{V}/\sqrt{\mathrm{m}}$，差 $\sqrt d$ 倍（$d=100$ m 时 10 倍） |
| 11 | 地面反射 | "摆动 ~50 dB" | $\lvert F\rvert\le1+\lvert\Gamma\rvert\le2$，上限 6.02 dB |
| 12 | 双锥 (7.94) | $\eta_0\pi\ln(\cot)$ → $(\eta_0/\pi)\ln(\cot)$ | 偏 $\pi^2$ 倍；$\theta_h=30°$ 应 157.9 Ω 非 1559 Ω |

### ch8 辐射发射（5 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 13 | §8.1.1 | 共模仅需 **8 mA** → **8 µA**（千倍） | $20\ \mathrm{mA}/7.96\ \mu\mathrm{A}=2513$（68.0 dB），仅 µA 口径与底本自述比例自洽 |
| 14 | (8.24) | $V_{SA}$ 标 dBmV、常数 +4.041 | 常数为 **dBµV** 口径（真 dBmV 应 −55.96），差恰 60 dB |
| 15 | (8.27) | $V_{SA}$ 标 dBmV、常数 −13.58 | 同为 **dBµV**（真 dBmV −73.58）；且缺 $20\lg L-20\lg d$ 项，仅对 1 m 电缆/3 m 测距有效 |
| 16 | (8.39a) | $Z_T$ 单位 (V/m) | **Ω/m**（每安培屏蔽电流的每米纵向压降） |
| 17 | (8.32a) | $\sqrt{60P_TG/d}$ → $\sqrt{60P_TG}/d$ | 继承 #10；修正式与坡印廷闭合偏差 0.03% |

### ch9 串扰（2 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 18 | §9.5.5 | 电感主导不等式 $Z_C^2\ll R_{NE}R_{FE}$ 印反 | 应为 $R_{NE}R_{FE}\ll Z_C^2$；与边界行为归谬 |
| 19 | §9.1 | 标题 "Three roles" | 实为 4 种角色 |

### ch10 屏蔽（5 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 20 | (10.50) | $+10\lg(\sigma_r r^3/(\mu_r f^2))$ | $322+10\lg(\sigma_r/(\mu_r f^3 r^2))$；Cu $r=1$ m @1 MHz：印刷式 202.0 vs 直算 141.7，**差 60.3 dB** |
| 21 | (10.37) | $\sqrt{\mu_r\sigma_r f}$ 误置分母 | 应在分子：$A=131.4\,t\sqrt{\mu_r\sigma_r f}$；Cu 1 mm@1 MHz 应 131.4 dB，印刷式 $1.3\times10^{-4}$ dB |
| 22 | (10.35) | 对数前形式多一个 $\sqrt{\mu_0}$ | 印刷式 227.1 比数值式 168 高 59.0 dB = $-20\lg\sqrt{\mu_0}$；数值式 168 本身正确 |
| 23 | §10.2.3 | $\hat E_t/\hat E_1=2\hat\eta/(\eta_0+\hat\eta)$（$=1.96\times10^{-6}$） | 应为 $2\eta_0/(\eta_0+\hat\eta)\approx2.0$，错置 $\eta_0/\lvert\hat\eta\rvert\sim10^6$ 倍 |
| 24 | 表 10.1 | Mumetal $\mu_r=30000@1$ kHz | §10.4.1 正文给 ≈10000；$A$(1 mm)@1 kHz 差 **52.7 dB**、$R$ 差 4.8 dB |

### ch11 系统设计（3 处）
| # | 位置 | 印成 → 应为 | 数值证据 |
|---|------|-------------|----------|
| 25 | §11.3 | 过孔电感系数 **1.3 nH/mm** → **μ₀/2π=0.2 nH/mm** | =IPC/Hall 5.08 nH/inch 折算；代例 8.45 nH 与同页例 1.2 nH 差 **7.0×**，例值反而正确 |
| 26 | §11.4 | L 滤波器 IL 第二项 $R_L/Z_b$ → **$R_L/Z_c$** | 严格电路解；印刷式 100 kHz 偏高 **26.6 dB**、1 MHz 偏低 **11.9 dB**，修正闭式≡精确解 |
| 27 | §11.8 | "stub 长度 $< t_r/10$" 量纲错置（长度<时间） | 应为 stub **时延** $<t_r/10$，即长度 $\le v_p t_r/10$（FR-4、1 ns 边沿 → 16.8 mm） |

## 4. 勘误类型学与复核方法论

按成因分类（`code/em_paul_master_summary.py` 断言 [3] 复现）：

| 类型 | 数量 | 占比 | 典型 |
|------|------|------|------|
| 公式结构错（项位置/多乘系数/不等式方向） | 12 | 44% | #20（对数项 60.3 dB）、#26（阻抗项错置） |
| 单位量级错（m↔µ、dBmV↔dBµV、千倍） | 9 | 33% | #13（8 mA→µA）、#14/15（60 dB 口径） |
| 其他（乱码/dB 基准/物理上限/量纲错置/表正文矛盾） | 6 | 22% | #11（50 dB→6.02 dB）、#27（长度<时间） |

**结构+量级合计 21 处（78%）**——两类都能被"数值代入"一击致命，据此固化教材公式三步复核法（全书一以贯之）：
1. **量纲检查**：每一项先过量纲（抓出 #1、#10、#16、#27）；
2. **边界/特例代入**：代教材自己的算例与物理边界（抓出 #2、#7、#8、#25）；
3. **跨章/跨源一致性**：与本书其他章节、自身文字表述、标准文件（CISPR 16-1-2、IEC 61000-4-2）互校（抓出 #3-5、#17、#24）。

## 5. 判决索引（headline 15 项）

- **ch7**：例 7.2 小环系数判**正确**（精确推迟势全空间积分 $P/(7.10)=0.9994$）；例 7.3 判**自洽**（$R_{rad}=1.5\ \Omega$ 复现 20.7 mW→2.83 W，137×）。
- **ch8**：$Z_0/R$ 恒等式判决 + (8.39a) 低频极限=直流电阻（1 kHz 偏差 $7.6\times10^{-4}$）；(8.12)/(8.16) 系数、20 mA 算例 40.0 dBµV/m 复核通过。
- **ch9**：主导判据修正（#18 反向后）+ 邻近效应 5:1 量化；FEXT 抵消双判决（弱耦合严格抵消 / 紧排线 12.4% 残差）；时域峰值 + 容感交越 2.0 MHz；屏蔽式同轴极限。
- **ch10**：$R+A+M\equiv$ 精确式（≤0.1 dB）且与独立级数等价；$Z_{w,e}\cdot Z_{w,m}=\eta_0^2$ 且近远场在 $r=\lambda_0/2\pi$ 精确合并（归谬 #20 印刷式）；界面透射不对称（E 在第二界面、H 在第一界面）；低频磁场屏蔽失效区及两条补救。
- **ch11**：过孔电感三线对照（例值落在正确线上）；L 滤波器修正闭式≡精确解（相对偏差 $<10^{-9}$）；去耦分工 15.9/50.3/225 MHz；系统尺寸链（stub 16.8 mm、λ/20=15 cm、地环 79 mV、ESD 24.2 A）。

## 6. 工程机械 EMC 试验视角（全书串联）

面向重机产品的电气试验（传导/辐射发射、抗扰度、屏蔽），本书直接可用的结论：

- **传导发射（ch6）**：LISN 是标准化界面（50 µH+1 µF+50 Ω，CISPR 16-1-2 口径）；超标整改先做 CM/DM 分解再动滤波器；器件插入损耗 datasheet 是 50 Ω/50 Ω 口径，实际阻抗环境会偏离；Y 电容受漏电流安全约束、X 电容受放电电阻约束，二者不可互换。
- **辐射发射（ch7-8）**：测量链预算 = 天线因子 + 电缆损耗 + 接收机口径（dBµV→dBµV/m 闭合）；**µA 级共模电流即触限**（#13 是全书最重要的量级感）；电流探头预合规筛查比暗室全测快一个数量级；电缆是主要天线，屏蔽层选型看转移阻抗 $Z_T$（Ω/m）低频值与编织几何修正。
- **屏蔽（ch10）**：机柜 SE 用 $A+R+M$ 核算，但工程上限由缝隙决定（钢板材料吸收动辄数百 dB，实测 >80 dB 已是缝隙受限系统值）；通风孔用波导衰减式核算（蜂窝 100 dB 量级）；**低频磁场是屏蔽失效区**（$R$ 变负），高导磁材料 + 厚壁是唯一出路——这对电机/变压器近场环境直接相关。
- **系统级（ch11）**：EMS 整改三板斧（源项抑制→路径切断→受体加固）；去耦分工按 SRF 而不是容值排布；ESD 按 IEC 61000-4-2 口径（330 Ω+150 pF，Lv4 首峰 30 A，$8\ \mathrm{kV}/330\ \Omega=24.2\ \mathrm{A}$）；布线规则量化：stub 时延 $<t_r/10$、猪尾巴 1 cm 就有 10.8 nH、边沿 10 ns→1 ns 等效带宽×10（+20 dB）。
- **标准对应**：FCC Part 15 / CISPR 11·22（工科医与 ITE）、CISPR 12·25 与 SAE J551/J1113（车辆，含工程机械）、MIL-STD-461E（军用）、DO-160E（机载）、IEC 61000-4-2（ESD）、CISPR 16-1-2（测量设备）。

## 7. 配图索引（31 张）

- ch01-02：`limits`（限值体系）、`lisn`、`esize`（电尺寸）
- ch03：`envelope`（双 sinc 包络）、`risetime`、`duty`
- ch04：`bounce`（反弹图）、`zin`、`loss`
- ch05：`resistor`、`cap_srf`、`inductor`
- ch06：`lisn`、`cm_dm`、`filter_map`
- ch07：`patterns`、`loop_fcc`、`multipath`
- ch08：`cm_dm`、`probe`、`suscept`
- ch09：`dominance`、`fext`、`timedomain`
- ch10：`se_components`、`wave_impedance`、`waveguide`
- ch11：`via_inductance`、`decoupling`、`filter_il`
- 收官：`master_errata_map`（勘误地图，本轮新增）

命名前缀均为 `em_paul_`，SVG/PNG 同存于 `figures/`。

## 8. 收尾与下一轨道

- 本索引 + 统计脚本 + 勘误地图为 Paul 收官产物；飞书成果包同步刷新至全书全量。
- **下一轨道：Harrington《Time-Harmonic Electromagnetic Fields》（时谐电磁场）**——矩量法/等效原理/对偶的理论根基，随后按 PLAN 推进 Taflove（FDTD）→ Jin（FEM）→ Pozar/梁昌洪（微波工程）。数值方法轨道与用户的仿真/试验能力建设直接相关。

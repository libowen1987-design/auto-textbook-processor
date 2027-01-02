# 电磁学精读轨道（Electromagnetics Deep-Reading Track）

> 电力电子学轨道（`../pe_power_electronics_course/`）收官后的第三条学习轨道：**电磁学精读**，从 Paul《Introduction to Electromagnetic Compatibility》出发，后续推进 Harrington / Taflove / Jin / Pozar / 梁昌洪 等书目。以本仓库 `study_notes/{book}/notes/` 下的完整精洗版笔记为精读底本，交叉验证数值自主推导、代码自主编写，不含任何教材原文复制。

## 目录结构

```
em_electromagnetics_course/
├── README.md          # 本文件
├── notes/             # 精读笔记（Markdown + LaTeX，每轮 ≥5KB，含溯源）
│   ├── EM_paul_ch01-02_intro_limits.md   Paul ch1-2：EMC问题框架 + 法规限值体系
│   ├── EM_paul_ch03_spectra.md           Paul ch3：频域与频谱分析（梯形脉冲双sinc包络）
│   ├── EM_paul_ch04_lines.md             Paul ch4：传输线与信号完整性（反弹图/振铃/λ4变换）
│   ├── EM_paul_ch05_components.md        Paul ch5：非理想器件（SRF/四段频响/铁氧体，含2处底本勘误）
│   ├── EM_paul_ch06_conducted.md         Paul ch6：传导发射（LISN/CM-DM分解/π滤波器/电源拓扑，含3处底本勘误）
│   ├── EM_paul_ch07_antennas.md          Paul ch7：天线（偶极子/小环/天线因子/AF链/Friis/多径，含7处底本勘误+2项判决）
│   ├── EM_paul_ch08_radiated.md          Paul ch8：辐射发射（CM/DM分解/差模回路面/共模导线/探头/抗扰模型/转移阻抗，含5处底本勘误）
│   ├── EM_paul_ch09_crosstalk.md         Paul ch9：串扰（三导体线参数/弱耦合集总模型/NE-FE/时域导数模型/公共阻抗，含2处底本勘误+4项判决）
│   ├── EM_paul_ch10_shielding.md         Paul ch10：屏蔽（屏蔽效能/吸收与反射损耗/多次反射修正/近场波阻抗/孔缝波导/转移阻抗，含5处底本勘误+4项判决）
│   ├── EM_paul_ch11_systemdesign.md      Paul ch11：系统设计（叠层/接地/去耦/滤波/线缆/ESD/电源/布线/机箱，含3处底本勘误+4项判决；Paul 收官）
│   ├── EM_paul_master_index.md           Paul 全书总索引（收官整理：27处勘误总表+类型学+判决索引+工程视角串联）
│   ├── EM_harrington_ch01_fundamentals.md Harrington ch1：基本概念（六基本量/麦氏方程/本构/复功率/Debye，含4处底本勘误+4项判决）
│   ├── EM_harrington_ch02_waves.md      Harrington ch2：波动学引论（亥姆霍兹方程/有耗介质/反射与Fresnel/传输线/波导/偶极子辐射，含4处底本勘误+5项判决）
│   ├── EM_harrington_ch03_theorems.md   Harrington ch3：定理与概念（对偶/唯一性/等效原理/互易/感应定理/张量格林函数/积分方程/辐射场，含5处底本勘误+6项判决）
│   ├── EM_harrington_ch04_plane_wave_functions.md Harrington ch4：平面波函数（分离变量/矩形与圆形波导模/平板波导色散/tee结与小孔耦合/带状线，含6处底本勘误+6项判决）
│   ├── EM_harrington_ch05_cylindrical_wave_functions.md Harrington ch5：柱面波函数（贝塞尔函数族/Hankel方向判决/圆波导根谱与壁衰减/圆腔TM010频率与Q/定向耦合器/介质杆单模条件，含6处底本勘误+6项判决）
│   ├── EM_harrington_ch06_spherical_wave_functions.md Harrington ch6：球面波函数（球贝塞尔函数族/平面波(-j)^n展开/球腔两族根谱与主模Q=28428.7/PEC球Mie全谱/赫兹偶极子/Chu极限，含12处底本勘误+7项判决）
│   ├── EM_harrington_ch07_perturbational.md Harrington ch7：微扰法与变分法（简并2×2/非简并(7-12)(7-14)误差标度/瑞利商驻值/腔体介质微扰3/(εr+2)/正弦偶极子73.1Ω/波克林顿量纲/膜片Δk_c，含8处底本勘误+7项判决）
│   ├── EM_harrington_ch08_microwave_networks.md Harrington ch8：微波网络（S 参数功率归一/幺正-互易-无源三判据分离/魔T酉性/膜片电抗零点与量纲/缝隙 G-Y0/参考面平移，含7处底本勘误+6项判决）
│   ├── EM_pozar_ch05_impedance_matching.md Pozar ch5：阻抗匹配与调谐（L型8拓扑仅2可行/单双枝节/双枝节禁区圆心-半径闭式/λ4变换器VSWR≤2带宽/指数锥零陷，含5处底本勘误+5项判决）
│   ├── EM_pozar_ch06_microwave_resonators.md Pozar ch6：微波谐振器（串联/并联RLC Q三式与BW/短路λ2近谐振倒数勘误/λ4半值/TE101闭式≡自导壁积分/Q与V-S比±13%/圆腔TE011≡TM111全a/d简并/介质腔Itoh-Rudokas乘式勘误/铁氧体γ与YIG Q/耦合β与双口实测带宽，含5处底本勘误+6项判决）
│   ├── EM_pozar_ch07_power_dividers_couplers.md Pozar ch7：功分器、定向耦合器与滤波器（三端口无损互易不可全匹配/T型与电阻分器/Wilkinson奇偶模与不等分K²及Z0K端口前提/支线耦合器/环形混合单符号病灶/平行耦合线C↔k与相位/Lange，含9处底本勘误+6项判决）
│   ├── EM_pozar_ch08_filter_design.md    Pozar ch8：微波滤波器（周期结构/Bloch 阻抗与定 k 镜像截止 2 倍错位/插入损耗法 g 表实测校验/频率变换几何中心/阶数三式 2 倍虚高/Richard 变换与阶跃阻抗/耦合线 Z0e 开方勘误与腔体 Qe-k，含 5 处底本勘误 + 3 口径注记 + 6 项判决）
│   ├── EM_pozar_ch09_ferrite_devices.md  Pozar ch9：铁氧体器件（Polder 张量与圆极化本征模 μ±=1+ωm/(ω0∓ω)/有耗限幅 ∝1/α/法拉第旋转 45° 设计/共振隔离器衰减缺 1/√μ′/结式环行器 Bosma 条件实为 J1′ 首根 1.8412 而非 TM11 的 3.8317/YIG 三频率式分岔与相噪，含 5 处底本勘误 + 2 口径注记 + 6 项判决）
│   ├── EM_pozar_ch10_microwave_amplifiers.md Pozar ch10：微波放大器设计（三增益波量直算互证/K-Δ⟺μ1&μ2 恒等价/稳定圆与 DEV_B 边缘危险区/单向化 U 界只对最大点成立/MAG-MSG 在 K=1 并合/等增益圆与 g_s 归一化倒置/恒定噪声圆与 Friis/§10.7.6 例题六个数字复算，含 6 处底本勘误 + 3 口径注记 + 6 项判决）
│   ├── EM_pozar_ch11_oscillators_mixers.md Pozar ch11：振荡器与混频器（Barkhausen 与起振暂态 α 符号/频率稳定度缺因子 2/两端口起振 ΓinΓS=1⟺ΓoutΓL=1 等价/负阻串联判据 vs 波量积判据在 |R|>Z0 失效/Colpitts 负阻量纲/OM≡0 与 OM=20lg|S11ΓT|/DR 的 Q0=1/tanδ/Leeson 相噪与 Q 加倍 −6.02dB/变容调谐 f∝1/√C/Bessel 精确变频 vs Taylor 小信号/IM3-IP3-SFDR 链/DSB−3.01dB 条件，含 6 处底本勘误 + 3 口径注记 + 6 项判决）
│   ├── EM_pozar_ch12_microwave_systems.md Pozar ch12：微波系统概论（4e 第14章，天线 G/T 与 T_sys/Friis 链路预算与 Eb/N0/BPSK-QPSK-M-QAM 误码率/雷达方程 R∝P^{1/4} 与积分式量纲/辐射计 ΔT 与 NEP 量纲/大气与雨衰 ITU-R P.838 两版本对照/两射线 Γ=−1 才 1/R⁴/等离子体频率系数 8.9787√n_e/微波加热与 SAR，含 6 处底本勘误 + 3 口径注记 + 6 项判决）
│   ├── EM_pozar_ch13_noise_nonlinear.md Pozar ch13：噪声与非线性失真（4e 第10章，热噪声 kTB 与可用功率/F↔Te 与 Friis 级联/二端口噪声参数 Y⟺Γ 与等噪声圆/幂级数 1dB 压缩与谐波/双音互调 IM2-IM3 与 IIP3/级联 IIP3 与交调/DR-SFDR-ADC，含 3 处底本勘误 + 3 口径注记 + 6 项判决）
│   ├── EM_pozar_ch14_active_rf_devices.md Pozar ch14：有源射频与微波器件（pn 结 I-V 与结电阻 rj/变容管 Cj 调谐 √10/MESFET fT 与 Cgd 修正/放大器 S 参数 K-|Δ| 与同时共轭匹配/功放 A/B/C/E/F 效率（类C极限勘误）/Barkhausen 与反射振荡/Leeson 相噪/混频 FFT 与无源混频 F=Lc 级联恒等，含 1 处底本勘误 + 4 口径注记 + 6 项判决）
│   └── EM_taflove_ch1_electrodynamics_21c.md Taflove ch1：进入21世纪的电动力学（FDTD 方法论导引：Maxwell 遗产与军口频域技术/MoM-FMM 复杂度/Yee 蛙跳网格三里程碑/CFL 与 magic step/数值色散二阶收敛/宽带一次仿真 DFT/散度保持与能量守恒/显式局域与时间反演，0 处底本勘误 + 3 口径注记 + 6 项判决；Pozar 轨道收官、Taflove 轨道开篇）
├── code/              # 验证代码（每轮对应，已运行验证）
│   ├── em_paul_ch0102_limits.py
│   ├── em_paul_ch03_spectra.py
│   ├── em_paul_ch04_lines.py
│   ├── em_paul_ch05_components.py
│   ├── em_paul_ch06_conducted.py
│   ├── em_paul_ch07_antennas.py
│   ├── em_paul_ch08_radiated.py
│   ├── em_paul_ch09_crosstalk.py
│   ├── em_paul_ch10_shielding.py
│   ├── em_paul_ch11_systemdesign.py
│   ├── em_paul_master_summary.py          收官统计：全书口径断言（7组）+ 勘误地图出图
│   ├── em_harrington_ch01_fundamentals.py Harrington ch1：判决4组（c/η0、σ/ωε分界、趋肤深度、Debye）+ 勘误4处数值证据
│   ├── em_harrington_ch02_waves.py      Harrington ch2：判决5组（α/β闭式≡复开方、功率守恒+λ/4匹配、Fresnel布鲁斯特角、WR-90、偶极子数值积分）+ 勘误4处数值证据
│   ├── em_harrington_ch03_theorems.py   Harrington ch3：判决6组（互易48间距、对偶T²=-I/T⁴=I、PO系数2+镜像相消、索末菲渐近+Fraunhofer、PEC腔TE101反例、辐射场横向性）+ 勘误5处数值证据
│   ├── em_harrington_ch04_plane_wave_functions.py Harrington ch4：判决6组（亥姆霍兹四阶残差、WR-90色散、圆波导根、平板导模计数、tee酉性、模式正交）+ 勘误6处数值证据（含FD带状线直接解）
│   ├── em_harrington_ch05_cylindrical_wave_functions.py Harrington ch5：判决6组+附加1组（贝塞尔残差/恒等式/渐近式、Hankel方向相位斜率、根谱排序与简并、壁衰减因子、TM010频率/Q/轴向边界、耦合器sin²、LP01/LP11单模窗）+ 勘误6处数值证据
│   ├── em_harrington_ch06_spherical_wave_functions.py Harrington ch6：判决7组（球贝塞尔六性质、(-j)^n展开、球腔根谱归属与麦氏残差、主模Q 3D≡1D、PEC球Mie能量恒等/瑞利/光学/后向/光学定理、偶极子远场、Chu极限）+ 勘误12处数值证据
│   ├── em_harrington_ch07_perturbational.py Harrington ch7：判决7组（简并2×2对角化、非简并误差α²/α³标度、瑞利商复步长驻值、同心介质球精确频移vs一阶、正弦偶极子R_rad=73.1Ω、Pocklington量纲、膜片Δk_c）+ 勘误8处数值证据
│   ├── em_harrington_ch08_microwave_networks.py Harrington ch8：42 条断言（闭式S≡电路解/功率波无½/环行器vs衰减器/魔T酉性1.000/膜片零点与量纲/缝隙G-Y0与g=2/参考面平移）+ 勘误7处数值证据
│   ├── em_pozar_ch05_impedance_matching.py Pozar ch5：65 条断言（L型正解反解/单枝节d扫根/双枝节门槛g≤1+cot²θ+禁区圆/λ4带宽tan²θ*=2r−5+2/r/指数锥sinc闭式）+ 勘误5处数值证据 + 3 张配图
│   ├── em_pozar_ch06_microwave_resonators.py Pozar ch6：66 条断言（RLC Q三式与BW/短路λ2与λ4与开路λ2导数法测Q/TE101场结构壁积分≡闭式2.7e-10与Q∝√s/圆腔Bessel 12格核验与TE011≡TM111/介质腔Itoh-Rudokas恒等与铁氧体μκ/耦合β与双口实测BW）+ 勘误5处数值证据 + 3 张配图
│   ├── em_pozar_ch07_power_dividers_couplers.py Pozar ch7：103 条断言（判1 三端口定理与T型20 / 判2 Wilkinson 21 / 判3 支线耦合器14 / 判4 环形混合18 / 判5 耦合线18 / 判6 例题与det审计12）+ 勘误9处数值证据 + 3 张配图
│   ├── em_pozar_ch08_filter_design.py Pozar ch8：113 条断言（判1 周期结构与 Bloch 12 / 判2 定 k 镜像参数 14 / 判3 插入损耗法 22 / 判4 频率变换 14 / 判5 Richard+逆变器+阶跃阻抗 14 / 判6 耦合线与腔体 14）+ 勘误 5 处数值证据 + 3 张配图
│   ├── em_pozar_ch09_ferrite_devices.py Pozar ch9：81 条断言（判1 Polder 张量与圆极化本征模 15 / 判2 法拉第旋转 9 / 判3 隔离器 10 / 判4 结式环行器 19 / 判5 移相器 9 / 判6 YIG 器件 19）+ 勘误 5 处数值证据 + 3 张配图
│   ├── em_pozar_ch10_microwave_amplifiers.py Pozar ch10：81 条断言（判1 增益定义互证 14 / 判2 稳定性 12 / 判3 噪声 17 / 判4 单向化 8 / 判5 等增益圆 17 / 判6 例题复算与级联 13）+ 勘误 6 处数值证据 + 3 张配图
│   ├── em_pozar_ch11_oscillators_mixers.py Pozar ch11：85 条断言（判1 反馈模型与起振 13 / 判2 两端口振荡条件 17 / 判3 负阻振荡器 15 / 判4 介质谐振振荡器与相噪 17 / 判5 混频器 12 / 判6 互调与动态范围 11）+ 勘误 6 处数值证据 + 3 张配图
│   ├── em_pozar_ch12_microwave_systems.py Pozar ch12：81 条断言（判1 天线与G/T 12 / 判2 通信链路与BER 16 / 判3 雷达 14 / 判4 辐射计 10 / 判5 传播 17 / 判6 应用 12）+ 勘误 6 处数值证据 + 3 张配图
│   ├── em_pozar_ch13_noise_nonlinear.py Pozar ch13：81 条断言（判1 热噪声与噪声温度 12 / 判2 级联与系统 14 / 判3 二端口噪声参数 12 / 判4 幂级数压缩与谐波 14 / 判5 双音互调与截点 17 / 判6 动态范围 12）+ 勘误 3 处数值证据 + 3 张配图
│   ├── em_pozar_ch14_active_rf_devices.py Pozar ch14：72 条断言（判1 二极管 12 / 判2 晶体管 10 / 判3 放大器S参数 14 / 判4 功放类别 12 / 判5 振荡器 12 / 判6 混频器 12）+ 勘误 1 处数值证据 + 3 张配图
│   └── em_taflove_ch1_electrodynamics_21c.py Taflove ch1：72 条断言（判1 历史口径 10 / 判2 CFL 稳定性 14 / 判3 数值色散 14 / 判4 复杂度算术 10 / 判5 宽带 DFT 12 / 判6 Yee 结构守恒 12）+ 0 勘误（3 口径注记）+ 3 张配图
└── figures/           # 代码生成的 SVG 图表（运行代码亦可再生成）
    ├── em_paul_ch0102_limits.svg   FCC/CISPR 22 传导+辐射限值叠加
    ├── em_paul_ch0102_lisn.svg     LISN 简化源阻抗-频率特性
    ├── em_paul_ch0102_esize.svg    λ/10 电尺寸判据 + 上升沿临界走线长度
    ├── em_paul_ch03_envelope.svg   梯形脉冲双sinc精确包络 + 三段渐近线
    ├── em_paul_ch03_risetime.svg   同一时钟、不同上升沿的高频段对比
    ├── em_paul_ch03_duty.svg       占空比 0.50 vs 0.45：偶次谐波从陷零到再生
    ├── em_paul_ch04_bounce.svg     反弹图：匹配/开路/低阻三种端接的负载响应
    ├── em_paul_ch04_zin.svg        短路与开路支线输入电抗（λ/4 谐振）
    ├── em_paul_ch04_loss.svg       趋肤深度 + 导体/介质损耗频率特性
    ├── em_paul_ch05_resistor.svg   1.05kΩ 电阻四段频响：|Z| 与相位（f1=126MHz、f0=1.23GHz）
    ├── em_paul_ch05_cap_srf.svg    100pF/470pF/0.1µF 电容 SRF：加大容值反而更高阻抗
    ├── em_paul_ch05_inductor.svg   1.2µH 电感自谐振峰（111MHz）与 SRF 之上容性反转
    ├── em_paul_ch06_lisn.svg       LISN 四元件阻抗-频率特性（50 µH/1 µF 修正值 + 传导频段）
    ├── em_paul_ch06_cm_dm.svg      CM/DM 相位诊断：V_P/V_N 相位差 0°→CM、180°→DM + 模态分离
    ├── em_paul_ch06_filter_map.svg π滤波元件分工图：4 kHz/15.7 kHz/62 kHz/1 MHz 四个特征频率
    ├── em_paul_ch07_patterns.svg   归一化方向图（极坐标）：赫兹/半波/全波偶极子
    ├── em_paul_ch07_loop_fcc.svg   1cm² PCB环 100mA 辐射 vs FCC Class B 限值（例7.2 超限0.8dB）
    ├── em_paul_ch07_multipath.svg  地面反射因子 |F| 等值图：频率×天线高度扫描（深零点与1–4m扫描必要性）
    ├── em_paul_ch08_cm_dm.svg      CM vs DM 辐射：同场强下共模仅需 8 µA（底本"8 mA"为千倍之误）+ 30 MHz 双模交点
    ├── em_paul_ch08_probe.svg      电流探头单位判决：+4.04 常数在 dBµV 口径闭合，dBmV 读数偏低恰 60 dB
    ├── em_paul_ch08_suscept.svg    抗扰感应电压（磁/电两条路径）：匹配端重合 + 20 dB/dec + 40 MHz 适用界
    ├── em_paul_ch09_dominance.svg  NE 串扰频响：50Ω 感性主导 / 1kΩ 容性主导 + 勘误①标注 + λ/6 拐点
    ├── em_paul_ch09_fext.svg       FEXT 抵消判决：弱耦合齐次抵消至数值底 / 紧排线 12% 残差 / 非齐次不抵消
    ├── em_paul_ch09_timedomain.svg 时域导数模型：梯形波→边沿尖峰 peak=M·Vpp/tr + CI 基底
    ├── em_paul_ch10_se_components.svg 屏蔽效能三成分分解：R+A+M vs 精确式（Cu 1mm）+ M(t/δ) 修正曲线（交叉点≈34μm）
    ├── em_paul_ch10_wave_impedance.svg 近场波阻抗：Z_w,e·Z_w,m=η₀² + r=λ₀/2π 处 R_E/R_H 合并进远场 168 式
    ├── em_paul_ch10_waveguide.svg     波导通风孔：截止频率与 27.3·l/d 衰减 + 蜂窝板（d=3mm/l=11mm → 100.1dB）
    ├── em_paul_ch11_via_inductance.svg 过孔电感判决：系数应为 μ0/2π=0.2 nH/mm（印刷式 1.3 差 7×，例值 1.2 nH 反而正确）
    ├── em_paul_ch11_decoupling.svg     去耦电容 |Z(f)|：SRF 决定有效上限（0.1µF 15.9 MHz）+ 底本频段口径对照
    ├── em_paul_ch11_filter_il.svg      L 型滤波插入损耗三式对照：印刷式低频端偏高 26.6 dB（R_L/Z_b → R_L/Z_c）
    ├── em_paul_master_errata_map.svg   收官勘误地图：27 处按章按类堆叠（结构 12 / 量级 9 / 其他 6）
    ├── em_harrington_ch01_sigma_omega_eps.svg σ/ωε 分界频率图：铜/海水/土壤/变压器油 + FR-4 tanδ 恒线（50 Hz–30 GHz 标注）
    ├── em_harrington_ch01_complex_power.svg   有耗平板功率守恒：净通量=耗散 2.286 mW + 勘误③底本式≡0 演示
    ├── em_harrington_ch01_debye.svg           水 Debye 弛豫 ε'/ε''：19.24 GHz 峰 + 2.45 GHz 微波加热点
    ├── em_harrington_ch02_alpha_beta_map.svg  α/k0、β/k0 随 σ/ωε 介质→导体全谱（log-log + 良导体渐近线 + FR-4/海水/铜工程点）
    ├── em_harrington_ch02_reflection_brewster.svg air→FR-4 Fresnel 反射（布鲁斯特角64.5°）+ PEC 前驻波（λ/4首波腹）
    ├── em_harrington_ch02_dipole_rrad.svg     偶极子辐射电阻数值积分：半波73.1Ω✓、全波199Ω（标注底本90Ω勘误）
    ├── em_harrington_ch03_cavity_te101_counterexample.svg PEC腔TE101反例：无损介质唯一性证明缺口（场非零、麦氏残差2.8e-14、壁面切向E≤5.7e-16）
    ├── em_harrington_ch03_radiation_polarization_error.svg 辐射场横向性：N×r̂ 与横向投影 r̂×(N×r̂) 对比（底本3-85缺横向投影）
    ├── em_harrington_ch03_reciprocity.svg     互易定理数值验证：⟨a,b⟩=⟨b,a⟩，48间距0.3–5λ相对差≤0.000
    ├── em_harrington_ch04_dispersion_wr90.svg WR-90 色散：β/λg/vp/vg/η_TE-η_TM 随频率（vp·vg=c² 恒等）
    ├── em_harrington_ch04_slab_modes.svg      平板波导导模计数：分支枚举精确根数（floor(2V/π)+1）vs 底本式（恒高 n₁ 倍）
    ├── em_harrington_ch04_orthogonality_smatrix.svg 模式正交交叉功率矩阵（非对角≤1e-16）+ E/H tee S 矩阵酉性判决
    ├── em_harrington_ch05_bessel_roots.svg  J0/J1/N0 曲线 + 圆波导特征根谱逐条标注（TE11 1.841 → TM02 5.520）
    ├── em_harrington_ch05_attenuation.svg   铜圆波导壁衰减：完整式（含截止因子，近截止陡增）vs 底本式（系统性偏低）
    ├── em_harrington_ch05_coupling_fiber.svg 定向耦合器 sin²(CL) 交换（L_c/2 仅 50%）+ 介质杆 LP01 根渐近 p01=2.4048
    ├── em_harrington_ch06_spherical_bessel_cavity.svg 球贝塞尔 j0/j1/j2/n0 + 球腔特征根标注（主模 (xj1)'=0 @2.7437 / j1=0 @4.4934）
    ├── em_harrington_ch06_mie_pec.svg PEC 球消光效率（瑞利律(10/3)x⁴ → 光学区 Q→2）+ 后向散射（仅含 (-1)^n 级数收敛到 πa²）
    ├── em_harrington_ch06_dipole_chu.svg 赫兹偶极子远场方向图 |sinθ| + 小天线 Chu 极限（完整式 1/(ka)³+1/(ka) vs 底本式）
    ├── em_harrington_ch07_degenerate_variational.svg 简并2×2两态分裂（±|V12|）vs 底本对角元直线 + 误差标度双对数（斜率2.00/3.00/1.89/1.03）
    ├── em_harrington_ch07_cavity_perturbation.svg 同心介质球精确频移 vs 含3/(εr+2)一阶式 vs 底本式 + 精确/底本比值随εr
    ├── em_harrington_ch07_dipole_rad.svg 正弦电流分布（中心为最大值）+ R_rad随L/λ（λ/2命中73.1Ω，近λ发散已截断）
    ├── em_harrington_ch08_iris_reactance.svg 膜片电抗：感性侧底本(d=a/2归零、d→a发散)vs正解单调 + 容性侧无量纲系数 vs B/Y0
    ├── em_harrington_ch08_magic_tee.svg 魔T的|S|热图（底本/正解）+ 各列功率和（0.5 vs 1.0）
    ├── em_harrington_ch08_slot_conductance.svg 宽壁纵缝 G/Y0 随缝宽（d=1mm→0.160，匹配需6.24mm）+ 电纳调零后VSWR
    ├── em_pozar_ch05_lsection.svg L型匹配：底本 X/Z0=r/Q vs 正解 Q + 按底本值装出的 VSWR（r=2→2.618）
    ├── em_pozar_ch05_double_stub.svg 双枝节禁区（Γ 面）：λ/8 圆心(0,-0.667)r=0.333 / λ/4 圆心(0.5,0)r=0.5 / 3λ/8 圆心(0,0.667)r=0.333
    ├── em_pozar_ch05_transformer.svg λ/4 变换器 |Γ|–f/f0（带宽 200%/62.5%/32.0%）+ 指数锥 βL=nπ 零陷
    ├── em_pozar_ch06_rlc_q.svg 串联RLC谐振：一阶半功率点 f/f0=1±1/(2Q)（P=0.494/0.506）+ Q定义值与实测值 y=x
    ├── em_pozar_ch06_cavity_q.svg 矩形腔 Q_c–d/a（WR-90 虚线 d/a=1.1514，Q 峰 7838）+ 圆腔 TE011 vs TM111 全 a/d 重合（Δf/f<1e-12）
    ├── em_pozar_ch06_resonator_coupling.svg 短路λ/2 |Z_in|：正解 0.5Ω vs 底本 5000Ω（10⁴ 差）+ |S11(ω0)|–β V 形与 QL/Q0
    ├── em_pozar_ch07_wilkinson.svg 等分Wilkinson（臂70.71Ω/R=100Ω）：|S11|@f0=−314.8dB（机器精度）、S21/S31恒−3.01dB、S32隔离零陷；右：功率分配P(K)与不等分K=2（0.80/0.20）
    ├── em_pozar_ch07_branchline_ratrace.svg 支线耦合器 vs 环形混合：RL≥20dB带宽 10.48% / 32.22%；右：环行Σ/Δ/隔离口全扫（隔离口在f0深零）
    ├── em_pozar_ch07_coupled_line.svg 平行耦合线 C(f) 与 11dB 门限两次穿越 → |ΔC|≤1dB 带宽 62.68%（0.687–1.313）；六族输出隔离对比（T/电阻 −6.02dB，其余机器精度）
    ├── em_pozar_ch08_prototype_orders.svg 原型查询：Butterworth N=2/3/4/6 与 Chebyshev 0.5dB N=3/5 阶梯实测 |S21| + 闭式圆点；右：阶数三式（Ωs/Ωc=2 处精确 5 阶 vs 底本 12.6 阶）
    ├── em_pozar_ch08_constantk_cutoff.svg 定 k 对称节 |A|=|1−ω²LC/2| 的名义/真截止错位 （1.414→2.000 GHz）+ 定 k 与 m=0.6 镜像阻抗（起伏 4.45%→1.14%）
    ├── em_pozar_ch08_coupled_z0e.svg 耦合线 Z0e/Z0o 平方根式 vs 线性式（3 dB：120.71 vs 291.42 Ω，2.4142 倍）+ J 单节式 vs N 节式（恒差 π/2）
    ├── em_pozar_ch09_polder_modes.svg 圆极化本征模 μ± vs ω/ω0（ω0 处 μ+→∞、μ−=1.2917 有限；两模差 452.4 倍）+ 有耗 |μ+| 峰高 292/58/12 ∝ 1/α
    ├── em_pozar_ch09_circulator_bosma.svg J1′(x) 与 J1(x) 首根（1.841184 / 3.831706，比 2.0811）对照底本 TM110 标签错 + 环行器 |S| 热图（‖S−Sᵀ‖F=√6）
    ├── em_pozar_ch09_yig_tuning.svg YIG 三式分岔（3000 Oe：线性 8.40 / H_eff 6.77 / Kittel 10.57 GHz）+ 相噪 20.00 dB/dec 与底 −166.97 dBc/Hz
    ├── em_pozar_ch10_stability_circles.svg 稳定圆：例题器件圆整体在单位圆外（C_L=3.1807, r_L=1.9686）+ DEV_B 有条件稳定（K=0.9160，粉色 |Γ_in|>1 区）
    ├── em_pozar_ch10_gain_circles.svg 等 G_A 圆族（10/11/12 dB）+ Γ_opt 与 S11* + MAG 随 K 退化（K→1 落到 MSG=137.5）
    ├── em_pozar_ch10_noise.svg 恒定噪声圆族（1.10/1.20/1.50/2.00 dB）+ 例题点 Γ_S=0.60∠115°（实测 NF 1.1092 dB）+ Friis 级联 NF 随首级增益
    ├── em_pozar_ch11_startup_transient.svg 起振暂态：底本 α=(1−|T|)/τ 给衰减 0.8187 vs 修正 (|T|−1)/τ 给增长 1.2214（τ 后包络对照）
    ├── em_pozar_ch11_leeson_phase_noise.svg Leeson 相噪：VCO vs DRO（F=2,f0=10GHz,QL=2500），拐点 f0/2QL=2e6 Hz，Q 加倍整体 −6.0206 dB
    ├── em_pozar_ch11_ip3_sfdr.svg 输出功率与 IM3 渐近线交于 IIP3=10 dBm + SFDR=77.3333 dB（Nfloor=−106 dBm）
    ├── em_pozar_ch12_ber_waterfall.svg BPSK/QPSK/16-QAM 误码率瀑布 + 底本 M-QAM 缺 log₂M 错线（10.53 dB 处 0.19919 vs 0.003966，50.25 倍）
    ├── em_pozar_ch12_radar_two_ray.svg 左：R_max∝P^{1/4} 与脉冲积分；右：两射线 Γ=−1 远场斜率 −3.97 vs Γ=−0.95 回退 −2.00
    ├── em_pozar_ch12_rain_plasma.svg 左：雨衰 γ_R(f,R) 底本表 vs ITU-R P.838-0/-3（30 GHz k_H −10.7%/−30.5%）；右：等离子体频率 8.9787√n_e vs 底本错线（~10⁵ 倍）
    ├── em_pozar_ch13_friis_noise_circles.svg 左：Friis 级联 F_total 随首级增益三族 + 勘误E1（正确 2.04 dB vs 底本「F₁+0.25」=1.75 dB）；右：Smith 圆图等噪声圆族（Fmin=0.5 dB，Rn=8 Ω）
    ├── em_pozar_ch13_compression_im3.svg 左：基波压缩曲线与三阶截点外推（P1dB 与 IIP3=P1dB+9.64 dB）；右：双音输出谱 FFT 实测 + 勘误E2（IM2=a₂V0² vs 底本 a₂V0²/2 错2倍）
    ├── em_pozar_ch13_sfdr_crossmod.svg 左：SFDR=(2/3)(IIP3−Pn) 随带宽变化（IIP3=10 dBm，F=3dB/B=1MHz 算例 80.65 dB）；右：交调深度 ∝V₂² 与勘误E3 系数对比
    ├── em_pozar_ch14_pa_efficiency.svg 左：η(导通角) 真实曲线（A 50%→B 78.54%→θ→0 趋 100%）+ 勘误E1（底本「η≤90%」虚线）；右：类 A/B/C 电流脉冲波形
    ├── em_pozar_ch14_diode_iv_cj.svg 左：pn 结半对数 I-V 与 rj=2.152 Ω 切线（V_D=0.6V，I_D=12.01mA）；右：变容管 Cj(V_R) 曲线与 Cj(3V_bi)=Cj0/2、Cj(9V_bi)=Cj0/√10 标记
    ├── em_pozar_ch14_leeson_mixer.svg 左：Leeson 相噪 L(Δf)（Q=2500/625，转角 f0/2Q=2 MHz，本底 FkT/P0=−180.97 dBc/Hz）；右：混频输出 FFT 谱（差频 110 Hz / 和频 1890 Hz 峰 = V_RF·V_LO/2=−46.0 dB）
    ├── em_taflove_ch1_cfl_magic.svg 左：1D CFL 稳定性（S=1.01 失稳增长实测 ρ=1.3256 vs 理论 1.3266）；右：magic step S=1 波形精确平移 300 格（形状偏差 5e-29）
    ├── em_taflove_ch1_dispersion.svg 左：数值色散二阶收敛（N_λ=10/20/40/80 误差比 4.0975/4.0234）；右：S→1 误差→0 + 2D 各向异性（轴向 1.241% > 对角 0.415%）
    └── em_taflove_ch1_dft_wideband.svg 左：单次时域仿真 magic step 波形保持（实测 FDTD 数据，平移 d=128）；右：宽带响应一次到位 1025 频点 rfft 与解析谱 rel<1e-6
```

## 运行

```bash
pip install numpy matplotlib scipy
python em_paul_ch0102_limits.py   # 在 code/ 目录下，输出到 ../figures/，exit 0 = 全部断言通过
python em_paul_ch03_spectra.py    # 同上，含 5 组断言（FFT对解析、渐近线斜率、带宽约定、占空比、单脉冲FT桥接）
python em_paul_ch04_lines.py      # 同上，含 7 组断言（线参数、反弹级数、输入阻抗、微带εeff、趋肤深度、时延表）
python em_paul_ch05_components.py # 同上，含 7 组断言（趋肤、双线参数、电阻四段频响、电容SRF、电感自谐振、共模扼流圈、磁珠）
python em_paul_ch06_conducted.py  # 同上，含 7 组断言（LISN表复算与勘误、CM/DM分解可逆、地线电感、Y电容、X电容/漏感、插入损耗陷阱、Buck/时钟勘误）
python em_paul_ch07_antennas.py   # 同上，含 7 组断言（赫兹偶极子+勘误②、小环精确推迟势判决、半波73Ω+勘误③+例7.3、阵因子、方向性/AF链+勘误④、Friis+勘误⑤、反射多径+双锥+勘误⑥⑦）
python em_paul_ch08_radiated.py   # 同上，含 7 组断言（(8.12)/(8.16)系数、勘误①共模8µA+68dB自洽、勘误②探头+4.04、勘误③预测式−13.58、Z₀/R恒等式判决、勘误④单位+低频极限、勘误⑤√d判决）
python em_paul_ch09_crosstalk.py  # 同上，含 7 组断言（速度、排线Neumann自推+邻近5:1量化、地平面镜像恒等、勘误①主导判据反向、FEXT抵消双判决、时域峰值+CI交越、屏蔽式同轴极限）
python em_paul_ch10_shielding.py  # 同上，含 7 组断言（常数复现+勘误③59.0dB差、M(0.1)=-11.84、R+A+M≡精确式≤0.1dB+独立级数等价、Z_w恒等式与边界合并、勘误①202vs141.7dB、界面系数不对称+勘误④、波导蜂窝100.1dB+表10.1自洽+Mumetal 52.7dB差）
python em_paul_ch11_systemdesign.py # 同上，含 7 组断言（微带例反推铜厚、勘误①过孔系数7×、SRF分工、勘误②IL式两端皆错+闭式≡严格解、斜率20/40/混合区、ESD 24.2A+pigtail 10.8nH、stub量纲16.8mm+λ/20+地环79mV）
python em_paul_master_summary.py    # 收官统计：含 7 组断言（章数/勘误27/分类12-9-6/笔记115.8KB/图30+代码11/日期连续/数值锚点），输出勘误地图
python em_harrington_ch01_fundamentals.py # Harrington ch1：含 8 组断言（c/η0口径、σ/ωε分界频率、趋肤深度、Debye峰、勘误①Ω²量纲、勘误②点积≡0、勘误③实部矛盾、勘误④α两倍）
python em_harrington_ch02_waves.py     # Harrington ch2：含 12 处断言（α/β闭式6工况、低耗/良导体近似界、界面功率守恒、λ/4匹配Γ≈0、布鲁斯特角、WR-90 fc+vp·vg、半波73Ω/全波199Ω、D=1.5/1.64、勘误①2/k、勘误②差η0倍、勘误③、勘误④Neumann）
python em_harrington_ch03_theorems.py  # Harrington ch3：含 10 处断言（互易48间距、对偶T²=-I/T⁴=I、PO系数2+镜像切向相消、索末菲渐近+Fraunhofer 2D²/λ、腔模麦氏残差/能量恒等/壁面切向场、勘误①-⑤数值证据）
python em_harrington_ch04_plane_wave_functions.py # Harrington ch4：含 22 处断言（亥姆霍兹四阶残差、WR-90色散恒等、圆波导根、平板导模枚举、tee酉性、模式正交、勘误①-⑥数值证据）
python em_harrington_ch05_cylindrical_wave_functions.py # Harrington ch5：含 33 处断言（贝塞尔残差9.2e-9、渐近式1e4点、Hankel相位斜率±1.0003、根谱排序+3.8317简并、壁衰减因子√(1-(fc/f)²)、TM010频率0.3827c/a+Q=18122三式互证、TE轴向sin→cos、耦合器L_c/2=50%、LP01根→2.4048、LP11截止2.405、勘误①-⑥数值证据）
python em_harrington_ch06_spherical_wave_functions.py # Harrington ch6：含 41 处断言（球贝塞尔定义/递推/朗斯基/渐近/方程残差、(-j)^n展开2.5e-16vs(-1)^n=1.0、球腔两族根+主模2.743707+麦氏残差2.6e-6+PEC边界3.9e-17、主模Q=28428.7 3D≡1D（We=Wm严格）、Mie朗斯基|W+j|9.5e-15+能量恒等+瑞利x⁴比16.0012+光学区Q→2.01/2.00+后向(-1)^n收敛0.996/1.000+光学定理0差、偶极子P积分6.7e-16+R_rad=80π²、Chu 1/(ka)³+1/(ka)、勘误①-⑫数值证据）
python em_harrington_ch08_microwave_networks.py # Harrington ch8：含 42 处断言（闭式S≡共节点电路解1.1e-16、纯电纳吸收0且|a|²−|b|²≡Re(ΣVI*)、环行器酉不对称‖S−Sᵀ‖=1.0、衰减器对称不酉eig(I−S†S)=0.75、魔T底本残差1.0000/正解0、感性膜片底本d=a/2归零+d→a发散2.3×10³Ω、容性膜片0.622无量纲+半开即0、缝隙G/Y0(1mm)=0.160+匹配6.235mm+g=2半功率、参考面平移4.4e-16、勘误①-⑦数值证据）
python em_pozar_ch05_impedance_matching.py # Pozar ch5：含 65 处断言（L型反解14/单枝节21/双枝节10/λ4带宽12/指数锥8；含双枝节禁区圆解析几何；脚本末段另出 3 张图）
python em_pozar_ch06_microwave_resonators.py # Pozar ch6：含 66 处断言（判1 RLC17/判2 传输线11/判3 矩形腔10/判4 圆腔9/判5 介质腔铁氧体12/判6 耦合7；脚本末段另出 3 张图）
python em_pozar_ch07_power_dividers_couplers.py # Pozar ch7：含 103 处断言（判1 三端口定理与T型20/判2 Wilkinson21/判3 支线耦合器14/判4 环形混合18/判5 耦合线18/判6 例题与det审计12；脚本末段另出 3 张图）
python em_pozar_ch08_filter_design.py # Pozar ch8：含 113 处断言（判1 周期结构与 Bloch12/判2 定 k 镜像参数14/判3 插入损耗法22/判4 频率变换14/判5 Richard+逆变器+阶跃阻抗14/判6 耦合线与腔体14；脚本末段另出 3 张图）
python em_pozar_ch09_ferrite_devices.py # Pozar ch9：含 81 处断言（判1 Polder 张量15/判2 法拉第9/判3 隔离器10/判4 结式环行器19/判5 移相器9/判6 YIG19；脚本末段另出 3 张图）
python em_pozar_ch10_microwave_amplifiers.py # Pozar ch10：含 81 处断言（判1 三增益定义互证14/判2 稳定性12/判3 噪声17/判4 单向化8/判5 等增益圆17/判6 例题复算与级联13；脚本末段另出 3 张图）
python em_pozar_ch11_oscillators_mixers.py # Pozar ch11：含 85 处断言（判1 反馈模型与起振13/判2 两端口振荡条件17/判3 负阻振荡器15/判4 介质谐振振荡器与相噪17/判5 混频器12/判6 互调与动态范围11；脚本末段另出 3 张图）
python em_pozar_ch12_microwave_systems.py # Pozar ch12：含 81 处断言（判1 天线与G/T12/判2 通信链路与BER16/判3 雷达14/判4 辐射计10/判5 传播17/判6 应用12；脚本末段另出 3 张图）
python em_pozar_ch13_noise_nonlinear.py # Pozar ch13：含 81 处断言（判1 热噪声与噪声温度12/判2 级联与系统14/判3 二端口噪声参数12/判4 幂级数压缩与谐波14/判5 双音互调与截点17/判6 动态范围12；脚本末段另出 3 张图）
python em_pozar_ch14_active_rf_devices.py # Pozar ch14：含 72 处断言（判1 二极管12/判2 晶体管10/判3 放大器S参数14/判4 功放类别12/判5 振荡器12/判6 混频器12；脚本末段另出 3 张图）
python em_harrington_ch07_perturbational.py # Harrington ch7：含 46 处断言（简并分裂2.236068+基变换1.3e-15+对角元残差λ|V12|、误差斜率2.002/3.001/2.001、瑞利商dF=-8.2e-10 vs dG=7.07、同心球xa0=2.7437072700+4组εr精确/一阶/底本对照+ρ³系数0.992-1.000、R_rad(λ/2)=73.080Ω+底本Z_in=-j188.37Ω、Pocklington Ω/m量纲+Z_s→0发散、膜片Δk_c=+13.1762 vs -0.0319（412.9×）、勘误①-⑧数值证据）
python em_taflove_ch1_electrodynamics_21c.py # Taflove ch1：含 72 处断言（判1 历史口径10/判2 CFL稳定性14/判3 数值色散14/判4 复杂度算术10/判5 宽带DFT 12/判6 Yee结构守恒12；脚本末段另出 3 张图）
```

## 章节推进计划（Paul《Introduction to Electromagnetic Compatibility》2nd ed.）

| 序 | 章节 | 状态 |
|----|------|------|
| 01–02 | EMC 问题框架（三要素/电尺寸）+ 法规限值体系（FCC/CISPR/MIL/车辆） | ✅ |
| 03 | 频域与频谱分析（傅里叶变换、梯形脉冲频谱包络、带宽-上升时间） | ✅ |
| 04 | 传输线（特性阻抗、反射、串扰基础） | ✅ |
| 05 | 非理想器件（电容/电感/电阻高频模型、铁氧体、趋肤效应） | ✅ |
| 06 | 传导发射（CM/DM 分解、LISN 测量、滤波器插入损耗） | ✅ |
| 07 | 天线（赫兹偶极子、半波偶极子、天线系数、Friis） | ✅ |
| 08 | 辐射发射（CM/DM 分解、差模回路面、共模导线、抗扰模型、转移阻抗） | ✅ |
| 09 | 串扰（电容性/电感性耦合、三线传输线、NEXT/FEXT） | ✅ |
| 10 | 屏蔽（屏蔽效能、趋肤深度、孔缝泄漏） | ✅ |
| 11 | 系统设计（接地、去耦、叠层、布线间距） | ✅（2026-12-13 收官） |

**Paul《Introduction to Electromagnetic Compatibility》全 11 章已于 2026-12-13 读完**（2026-12-04 起，10 轮，累计底本勘误 27 处均带数值证据）。

## 章节推进计划（Harrington《Time-Harmonic Electromagnetic Fields》）

| 序 | 章节 | 状态 |
|----|------|------|
| 01 | 基本概念（六基本量、麦氏方程、本构、广义电流、复功率、Debye） | ✅（2026-12-15，4 处底本勘误） |
| 02 | 波动学引论（亥姆霍兹方程、有耗介质、反射与Fresnel、传输线、波导、偶极子辐射） | ✅（2026-12-16，4 处底本勘误 + 5 项判决） |
| 03 | 定理与概念（对偶、唯一性、等效原理、互易、矩量法地基） | ✅（2026-12-17，5 处底本勘误 + 6 项判决） |
| 04 | 平面波函数（分离变量/波导模/色散/tee结/带状线） | ✅（2026-12-18，6 处底本勘误 + 6 项判决） |
| 05 | 柱面波函数（Cylindrical Wave Functions） | ✅（2026-12-19，6 处底本勘误 + 6 项判决 + 附加判决 1 组） |
| 06 | 球面波函数（Spherical Wave Functions） | ✅（2026-12-20，12 处底本勘误 + 7 项判决） |
| 07 | 微扰法（Perturbational Methods） | ✅（2026-12-21，8 处底本勘误 + 7 项判决） |
| 08 | 微波网络（Microwave Networks） | ✅（2026-12-22，7 处底本勘误 + 6 项判决） |

后续轨道：Harrington 全书 → Taflove FDTD → Jin FEM → Pozar/梁昌洪 微波工程。

> 底本探测（2026-12-22）：`study_notes/harrington/notes/` 精洗版与双语全书版均到 **ch08 为止**（无 ch09），据此转书，不虚构章节标题。
## 章节推进计划（Pozar《Microwave Engineering》4e，自 2026-12-23 起）
| 序 | 章节 | 状态 |
|----|------|------|
| 05 | 阻抗匹配与调谐（L 型/单枝节/双枝节/λ4 变换器/渐变线） | ✅（2026-12-23，5 处底本勘误 + 5 项判决） |
| 06 | 微波谐振器（RLC 品质因数/传输线谐振器/矩形与圆腔/介质腔/铁氧体/耦合） | ✅（2026-12-24，5 处底本勘误 + 6 项判决） |
| 07 | 功分器、定向耦合器与滤波器（T型/电阻分器/Wilkinson/支线/环形混合/平行耦合线/Lange） | ✅（2026-12-25，9 处底本勘误 + 6 项判决） |
| 08 | 微波滤波器（周期结构/镜像参数/插入损耗法/频率变换/Richard 变换/阶跃阻抗/耦合线与腔体） | ✅（2026-12-26，5 处底本勘误 + 3 口径注记 + 6 项判决） |
| 09 | 铁氧体器件（Polder 张量/圆极化本征模/法拉第旋转/隔离器/结式环行器/移相器/YIG） | ✅（2026-12-27，5 处底本勘误 + 2 口径注记 + 6 项判决） |
| 10 | 微波放大器设计（稳定性 K-Δ 与 μ/稳定圆/三增益与单向化 U/MAG-MSG/等增益圆与共轭匹配 B1-C1/宽带与多级/噪声系数与恒定噪声圆/Friis） | ✅（2026-12-28，6 处底本勘误 + 3 口径注记 + 6 项判决） |
| 11 | 振荡器与混频器（反馈模型 Barkhausen 与起振/两端口振荡条件/负阻振荡器与 Colpitts/介质谐振振荡器与 Leeson 相噪/变容调谐/二极管混频 Bessel 精确解/IM3-IP3-SFDR） | ✅（2026-12-29，6 处底本勘误 + 3 口径注记 + 6 项判决） |
| 12 | 微波系统概论（4e 第14章：天线与 G/T/无线通信链路预算与误码率/雷达方程与脉冲多普勒/辐射计/大气雨衰两射线电离层传播/微波加热输能生物效应） | ✅（2026-12-30，6 处底本勘误 + 3 口径注记 + 6 项判决） |
| 13 | 噪声与非线性失真（4e 第10章：热噪声与噪声温度/Friis 级联与噪声量度/二端口噪声参数与等噪声圆/幂级数压缩谐波/双音互调与 IIP3/级联 IIP3 与交调/DR 与 SFDR 与 ADC） | ✅（2026-12-31，3 处底本勘误 + 3 口径注记 + 6 项判决） |
| 14 | 有源射频与微波器件（pn 结与变容管/MESFET-BJT-HBT 与 fT/放大器 S 参数与稳定与同时共轭匹配/功放 A/B/C/E/F 类效率/振荡器 Barkhausen 与 Leeson 相噪/混频器与变频损耗） | ✅（2027-01-01，1 处底本勘误 + 4 口径注记 + 6 项判决） |
底本为 `study_notes/pozar/notes/pozarch05_impedance_matching.md`（4222 字符摘编体，无推导链），公式按待验命题处理；ch6 底本 `pozarch06_microwave_resonators.md`（11703 字符 / 16730 B，同为摘编体，其自带「量纲检查已通过」审计记录只保证量纲、不保证数值）。 ch7 底本 `pozarch07_power_dividers_couplers.md`（13654 B / 445 行，§7.1–§7.8 + Example 7.1–7.7 + 关键公式与检查表，同为摘编体；其自带「所有无耗 S 矩阵 det=1」审计记录被本轮判 6 以两路/三路 T 的 −1、Wilkinson 的 0 直接推翻）。 ch8 底本 `pozarch08_filter_design.md`（20538 B / 664 行，§8.1–§8.7 + 表 8.3/8.4 + 例题，同为摘编体；本轮以表值造阶梯、用电路直解核算，判 3 判出两张 g 表本身无误（Butterworth 逐点 rel ≤8e-16、Chebyshev ≤1.87e-4），病灶全在公式侧：阶数式、定 k 截止、J 逆变器与 Z0e 两式）。 ch9 底本 `pozarch09_ferrite_devices.md`（19025 B / 564 行，§9.1–§9.6 + 量纲检查总表 10 条全标 ✅，但该表只查符号量纲、漏掉系数错 79.59 倍；本轮以张量代数恒等式与贝塞尔根为判据）。 ch10 底本 `pozarch10_microwave_amplifiers.md`（23925 B / 791 行，§10.1–§10.7.10，是全书唯一含完整推导的一章（§10.7.3 的 Y→Γ 四步）；本轮改走「波量直算 P_avs/P_in/P_L/P_avn」来互证三条增益闭式，例题 §10.7.6 的 K、|Δ|、NF、G_A、G_T 六个数字全部与所给 S 参数不闭合，已列为勘误 1–3）。 ch11 底本 `pozarch11_oscillators_mixers.md`（14191 B / 546 行，§11.1–§11.6 + 30 条编号公式，摘编体；本轮以 ABCD 链、群时延 τg=2Q/ω0、scipy Bessel i0/i1、时域 FFT（可通约频点消泄漏）等独立路径互证，判出起振 α 符号、稳定度缺因子 2、OM≡0、Colpitts 负阻量纲错 10^11 倍、Q0 与 tanδ 倒置、IM3 频率算术错 6 处勘误）。 ch12 底本 `pozarch12_microwave_systems.md`（12735 B / 395 行，对应 4e 第 14 章 "Introduction to Microwave Systems"，§14.1–§14.6 + Key Formulas 表，摘编体；本轮以数值积分/erfc 精确值/brentq 反解/ITU-R P.838-0 与 P.838-3 原文两版本对照为独立判据，判出 M-QAM 缺 log₂M（50.25 倍）、等离子体频率系数差 ~10⁵、雷达积分式量纲缺 f_r、NEP 量纲 J 非 W/√Hz、QPSK 式 2 倍于自述口径、雨衰表 30 GHz 行两版本都对不上共 6 处勘误，另记两射线 1/R⁴ 需 Γ=−1、雨衰频率标度 1.162–2.049、大气峰值按 ITU-R P.676 口径采信 3 条口径注记）。 ch13 底本 `pozarch13_noise_nonlinear.md`（14220 B / 379 行，对应 4e 第 10 章 "Noise & Nonlinear Distortion"，§10.1–§10.3 + Key Formulas 表，摘编体；本轮以解析泰勒展开对可通约频点时域 FFT（N=2^16、Δf=1 Hz 消泄漏）、Y 参数形式对 Γ 参数形式 200 点网格、dB 域对线性域双口径为独立判据，判出 §10.1.3 例题「F_total≈F1+0.25 dB」双口径均不符（正确 2.0435 dB）、§10.2.4 双音 IM2 系数缺因子 2（FFT 实测 a2V0² 非 a2V0²/2）、§10.2.7 交调系数缺因子 2（3a3/(2a1) 非 3a3/(4a1)）共 3 处勘误，另记量子极限 hf/kT=0.0497、典型值表整体上舍入、ADC 每 bit 6.0206 dB 取整共 3 条口径注记）。 ch14 底本 `pozarch14_active_rf_devices.md`（7945 B / 190 行，对应 4e 第 14 章 "Active RF and Microwave Devices"，§14.1–§14.5，双语浓缩摘编体；本轮以 pn 结指数 I-V 中心差分、类 C 电流脉冲解析式、2000 负载网格 + 4000 随机匹配点扫描、可通约频点时域 FFT 为独立判据，判出 §14.3「Class C: η ≤ 90% for conduction angle → 0」方向写反 1 处勘误（实际 θ→0 时 η→100%，η=90% 出现在导通角 118.01°），另记 V_T 取整 25.852→26 mV、f_T 近似忽略 C_gd（偏差 5.0%）、f_T 典型值为文献移动值、类 A 50% 需变压器耦合（电阻负载仅 25%）共 4 条口径注记）。

**Pozar《Microwave Engineering》4e 正文 ch5–ch14 已于 2027-01-01 全覆盖收官**（10 轮，底本探测确认无 ch15），Pozar 段累计底本勘误 51 处均带数值证据。

## 章节推进计划（Taflove《Computational Electrodynamics: The Finite-Difference Time-Domain Method》3rd ed.，自 2027-01-02 起）

| 序 | 章节 | 状态 |
|----|------|------|
| 01 | 进入21世纪的电动力学（Electrodynamics Entering the 21st Century，FDTD 方法论导引） | ✅（2027-01-02，0 处底本勘误 + 3 口径注记 + 6 项判决） |

底本为 `study_notes/taflove/notes/taflove_ch1_notes.md`（8197 B / 196 行，定性综述章、无推导链；判决策略改为「自写一维/二维 Yee FDTD 仿真器，把底本每条工程性断言还原成可运行物理实验」——CFL 边界实测发散增长率与理论互证、色散「10–20 点/λ」用解析色散关系与离散本征模相位斜率互证、复杂度 O(N³)/O(N log N)/O(N^{4/3}) 算术复核、宽带特性用 DFT/Parseval/时移定理验证、Yee 守恒性机器精度实测；3 个候选勘误全部降级为口径注记：N1「140 年」为 2005 成书年代口径、N2 动态范围典型值 vs 浮点上限、N3 SAR 1.6 W/kg 为美国 FCC 口径）。底本探测确认 ch1–ch20 在库。

## 质量标准（对齐 textbook-digitizer 审计）

每轮：笔记 ≥5KB、LaTeX `$`/`$$` 配对、代码 `exit 0`、图 ≥1 张、头部注明 Source。
分级：🟢 A ≥15KB+代码+≥2图 · 🟡 B 5–15KB · 🟠 C 稀疏 · 🔴 D <5KB 返工。

## 主要参考来源

- Paul, Clayton R.《Introduction to Electromagnetic Compatibility》2nd ed., Wiley 2006（精读底本为本仓库 `study_notes/paul_emc/notes/` 完整精洗版笔记）
- Harrington, Roger F.《Time-Harmonic Electromagnetic Fields》, IEEE Press（精读底本为本仓库 `study_notes/harrington/notes/` 精洗版与双语全书版；ch1 精洗版止于 §1-5，§1-6～§1-11 以双语全书版为准；ch2 以双语全书版为准，其中 §2-8 在双语版缺失，标题序号自 §2-7 跳至 §2-9；ch3 以双语全书版为准，其中 §3-4（叠加原理）与 §3-9（反应概念）在双语版缺失，标题序号自 §3-3 跳至 §3-5、自 §3-8 跳至 §3-10；ch4 以精洗版为准，文本截至 §4-8 带状线相速度公式，横向场符号按 e^{jωt} 口径；ch5 以精洗版为准，§5-5/§5-6/§5-7 存在双反斜杠 LaTeX 转写伪影（引用时已还原），§5-4 未做数值验证；Hankel 辐射方向按 e^{jωt} 口径相位斜率判据重定；ch6 以精洗版为准（pp.299–380），双反斜杠伪影引用时已还原，§6-3 英文版与中文版散射场结构自相矛盾（英文版 a_n 式分子≡分母、a/b 交叉），光学定理与后向散射均按 e^{jωt} 口径带负号重推；ch7 以精洗版为准（pp.401–500，15742 B / 9 小节），双反斜杠伪影遍布全章（§7-7/§7-9 尤甚），§7-3 标题为「非简并微扰」却承载波导膜片应用式、§7-7 标题为「S 参数变分原理」却在开头插入腔体微扰式（引用按实际所在小节标注）；腔体微扰一阶式按偶极极化率 3/(εr+2) 与负号重推，正弦偶极子 R_rad 按远场坡印廷积分 η0k²/(16π)∫sin³θ|Int|²dθ 复算；ch8 以精洗版为准（12224 B / 6 小节 §8-1…§8-6），为「英文要点+中文要点+公式块」摘编体、无推导链，公式按待验命题处理：S 参数按 a=V⁺/√Z0 功率波与共节点电路直接解互校、魔T按「匹配/无耗/互易/臂隔离」四约束重定、膜片两式按「窗口全开趋零 + 单调」两条硬约束修正自变量（πd/2a、πd/2b）与量纲、缝隙一节的「谐振即匹配」改按 G/Y0 与耦合份额 4g/(2+g)² 重算）
- Taflove, Allen & Hagness, Susan C.《Computational Electrodynamics: The Finite-Difference Time-Domain Method》3rd ed., Artech House 2005（精读底本为本仓库 `study_notes/taflove/notes/` 精洗版笔记，ch1–ch20 在库；ch1 为定性导引章，判决以自写 Yee FDTD 仿真器复现其工程性断言）
- CISPR 16-1-2（LISN 规范）、FCC Part 15 Subpart B、MIL-STD-461E、IEC 61000-4 系列、CISPR 12/25、SAE J551/J1113（标准限值与测试方法描述以教材转述为准）

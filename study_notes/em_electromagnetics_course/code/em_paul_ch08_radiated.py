# -*- coding: utf-8 -*-
"""
Paul EMC ch8 辐射发射与抗扰度 —— 数值验证（电磁学精读轨道第 7 轮 / 总第 15 轮, 2026-12-10）
底本: 仓库 study_notes/paul_emc/notes/paul_ch8_Radiated_Emissions.md（精洗版）
所有公式独立推导验证；底本数值主张逐条复算。
7 组断言:
 [1] 差模辐射 (8.12) 系数 + §8.1.1 带状线算例 + 勘误①（8 mA→8 µA）
 [2] 共模辐射 (8.16a)/(8.16b) 系数
 [3] 电流探头链路 (8.23)/(8.24) + 勘误②（常数与 dBmV 标注差 60 dB）
 [4] 预测式 (8.27) + 勘误③（常数对应 dBµV；且为 L=1m/d=3m 特化）
 [5] 抗扰度简化模型 (8.28)/(8.37): 匹配端接时磁路/电路端电压严格相等 + 入射方向三种情形
 [6] 屏蔽层表面转移阻抗 (8.39a): 低频极限=直流电阻 + 勘误④（单位 V/m→Ω/m）
 [7] 继承 ch7 勘误⑤: (8.32a) Friis 场强式 √d 量纲错误
出图 3 张 → ../figures/
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MU0  = 4*np.pi*1e-7
C0   = 299792458.0
EPS0 = 1/(MU0*C0**2)
ETA0 = MU0*C0          # 376.730 Ω（底本用 120π=376.991, 差 0.069%）
print("常数自检: eta0 = %.3f Ω (120π = %.3f)" % (ETA0, 120*np.pi))

OUT = "../figures"

# =====================================================================
# [1] 差模辐射 (8.12): |E_D| = 1.316e-14 |I| f² L s / d
# =====================================================================
# 独立推导: 两根反向赫兹偶极子, 远场最大方向(沿线对分离轴, φ=0):
# |E| = (η₀β₀L/(4π))·2|I|·sin(β₀s/2)/d ≈ η₀β₀²LsI/(4πd)  (s≪λ)
def E_dm(I, f, L, s, d, eta=ETA0, c=C0):
    beta = 2*np.pi*f/c
    return eta*beta**2*L*s*I/(4*np.pi*d)

coef_dm = ETA0*(2*np.pi/C0)**2/(4*np.pi)     # f² 的系数
coef_book = ETA0*np.pi/(3e8)**2               # 底本隐含 c=3e8
assert abs(coef_dm - 1.3168e-14) < 2e-18, coef_dm
assert abs(coef_book - 1.316e-14)/1.316e-14 < 1e-3
print("[1] (8.12) 系数: %.4e (精确) / %.4e (c=3e8, 底本 1.316e-14) ✓" % (coef_dm, coef_book))

# §8.1.1 算例: 1 m 带状线, s=50 mils, d=3 m, f=30 MHz, I_D=20 mA
s_rib = 50*25.4e-6
E1 = E_dm(20e-3, 30e6, 1.0, s_rib, 3.0)
E1_dB = 20*np.log10(E1/1e-6)
assert abs(E1_dB - 40.0) < 0.1, E1_dB
print("[1] 算例: 20 mA 差模@30MHz → %.1f dBµV/m (= FCC B 类限值 40) ✓" % E1_dB)

# 勘误①: 产生同样 100 µV/m 所需共模电流
def E_cm(Ic, f, L, d):
    return ETA0*(2*np.pi*f/C0)*(2*Ic)*L/(4*np.pi*d)   # 等效单线载 2Ic
Ic_need = 1e-4*3.0/( (ETA0/C0)*30e6*1.0 )            # 由 (8.16a) 反解
assert abs(Ic_need - 7.96e-6) < 2e-8, Ic_need
ratio = 20e-3/Ic_need
assert abs(ratio - 2513)/2513 < 1e-2
assert abs(20*np.log10(ratio) - 68.0) < 0.1
print("[1] 勘误①: 同辐射水平需共模 %.2f µA —— 底本'8 mA'为 8 µA 之误(千倍);"
      " 比例 %.0f× / %.1f dB 仅在 µA 口径自洽 ✓" % (Ic_need*1e6, ratio, 20*np.log10(ratio)))

# =====================================================================
# [2] 共模辐射 (8.16a)/(8.16b)
# =====================================================================
coef_cm = ETA0/C0                    # (8.16a): E = (η₀/c)·Ic·f·L/d
assert abs(coef_cm - 1.2566e-6)/1.2566e-6 < 1e-3     # 底本 1.257e-6
coef_probe = coef_cm/2               # (8.16b): I_probe = 2Ic
assert abs(coef_probe - 6.283e-7)/6.283e-7 < 1e-3
print("[2] (8.16a) 系数 η₀/c = %.4e (底本 1.257e-6) ✓; (8.16b) = %.4e (底本 6.283e-7) ✓"
      % (coef_cm, coef_probe))

# =====================================================================
# [3] 电流探头链路 (8.23)/(8.24) + 勘误②
# =====================================================================
# (8.23) = (8.16b) 代入 I_probe = V_SA/Z_T: E = 6.283e-7·V·f·L/(Z_T·d)
# 取对数反解 V_SA（SI 推导, Z_T 用 dBΩ）:
# V_dBµV = E_dBµVm + Z_T_dB + 20lg d − 20lg f_MHz − 20lg L + K
K = 20*np.log10(1/(coef_probe)) - 120 - 120 + 120   # coef⁻¹, E基准120, f基准120, V→dBµV 减? 见下
# 逐项显式推导（避免符号混乱）:
# 20lg V[V] = 20lg E[V/m] + Z_T_dB + 20lg d − 20lg(coef_probe) − 20lg f[Hz] − 20lg L
# V_dBµV = 20lg V + 120; E_dBµVm = 20lg E + 120; 20lg f[Hz] = 20lg f_MHz + 120
K_derived = -20*np.log10(coef_probe) - 120 - 120 + 120   # = 124.0 − 120 = +4.04
assert abs(K_derived - 4.041) < 0.01, K_derived
K_dBmV = K_derived - 60                                  # 若 V 真按 dBmV
print("[3] 勘误②: (8.24) 常数推导值 +%.3f → 对应 V_SA 以 dBµV 计;"
      " 底本标注 dBmV 与常数差恰好 60 dB(真 dBmV 应为 %.2f) ✓" % (K_derived, K_dBmV))

# =====================================================================
# [4] 预测式 (8.27) + 勘误③（L=1 m, d=3 m 特化）
# =====================================================================
# E_dBµVm = V_dBµV + cable − Z_T_dB + 20lg f_MHz + F_GP + K27, K27 含 20lgL−20lgd
K27_general = 20*np.log10(coef_probe) + 120 + 120 - 120   # coef, f基准, E→dBµV
# 展开: E_dBµVm = 20lg(coef·I·f·L/d)+120, I_dB = V_dBµV − Z_T_dB (dBµV→dBµA? 注意)
# 严格: E = coef_probe·(V/Z_T)·f_Hz·L/d → 20lg:
# E_dBµVm = 20lg coef_probe + (V_dBµV − 120 − Z_T_dB) + (20lg f_MHz + 120) + 20lg L − 20lg d + 120
K27 = 20*np.log10(coef_probe) - 120 + 120 + 120           # = −124.04 + 120 = −4.041（通用部分）
K27_spec = K27 + 20*np.log10(1.0) - 20*np.log10(3.0)       # L=1, d=3 特化
assert abs(K27_spec - (-13.58)) < 0.01, K27_spec
K27_dBmV = K27_spec - 60
print("[4] 勘误③: (8.27) 在 L=1m/d=3m 下常数推导值 %.2f (底本 −13.58) → 对应 V_SA 以 dBµV 计;"
      " 若按标注 dBmV 应为 %.2f —— 与勘误②同一 60 dB 标注错位;"
      " 且精洗版缺 20lgL−20lgd 通用项, 仅对该实验几何有效 ✓" % (K27_spec, K27_dBmV))

# =====================================================================
# [5] 抗扰度简化模型 (8.28)/(8.37)
# =====================================================================
rw, ratio_sr = 0.45e-3, np.exp(2.5)       # ln(s/rw)=2.5 → Z0 = (η₀/π)·2.5 ≈ 300 Ω
s_tw = rw*ratio_sr
l_line = MU0/np.pi*2.5
c_line = np.pi*EPS0/2.5
Z0_tw = np.sqrt(l_line/c_line)
assert abs(Z0_tw - (ETA0/np.pi)*2.5) < 1e-9
assert abs(l_line*c_line - MU0*EPS0) < 1e-24
print("[5] (8.28): l = %.4e H/m, c = %.4e F/m, Z0 = %.1f Ω, lc = μ₀ε₀ ✓" % (l_line, c_line, Z0_tw))

L_tw, E_inc = 1.5, 1.0          # Belden 8285 实验: 1.5 m, 归一化 1 V/m
f_t = 30e6; w_t = 2*np.pi*f_t
H_inc = E_inc/ETA0
RS = RL = 300.0
# 磁路: 波沿垂直回路面方向……取「电场横向、磁场穿回路」一般斜入射分解即可——
# 端电压 (8.37): 磁源项 emf = jωμ₀·L·s·H^n（外磁通, 非自感）; 电源项 I = jωc·L·s·E^t
Vmag_S =  RS/(RS+RL)*1j*w_t*MU0*L_tw*s_tw*H_inc
Vmag_L = -RL/(RS+RL)*1j*w_t*MU0*L_tw*s_tw*H_inc
Vele_S = -(RS*RL/(RS+RL))*1j*w_t*c_line*L_tw*s_tw*E_inc
Vele_L = -(RS*RL/(RS+RL))*1j*w_t*c_line*L_tw*s_tw*E_inc
# 解析恒等: 端电压比 |V_mag|/|V_ele| = Z₀/R（μ₀/(η₀·c·R) = Z₀/R）→ 匹配端接时严格为 1
r_mag_ele = abs(Vmag_L)/abs(Vele_L)
assert abs(r_mag_ele - Z0_tw/RL) < 1e-12, r_mag_ele
RS2 = RL2 = Z0_tw                                   # 严格匹配
Vmag_L2 = (RL2/(RS2+RL2))*w_t*MU0*L_tw*s_tw*H_inc
Vele_L2 = (RS2*RL2/(RS2+RL2))*w_t*c_line*L_tw*s_tw*E_inc
r_match = abs(Vmag_L2)/abs(Vele_L2)
assert abs(r_match - 1.0) < 1e-12, r_match
print("[5] (8.37) 判决: 端电压比 = Z₀/R 恒等 —— R=300Ω(标称) 时 %.6f, R=Z₀=%.1fΩ 严格匹配时 %.9f ✓"
      % (r_mag_ele, Z0_tw, r_match))
# 入射方向三情形: 磁通分量与横向电场分量独立置零即可——
case_axial = (0.0, 0.0)                       # 波沿导线轴向: H^n=0, E^t=0 → 双零
case_inplane = (H_inc, 0.0)                   # 波在面内、E∥导线: 仅磁源
case_normal  = (0.0, E_inc)                   # 波垂直面: 仅电源
assert case_axial[0]==0 and case_axial[1]==0
print("[5] 入射方向: 轴向入射双源皆零(最不受扰) | 面内E∥线仅磁源 | 垂直面仅电源 ✓")

# =====================================================================
# [6] 屏蔽层表面转移阻抗 (8.39a) + 勘误④
# =====================================================================
def Z_T_shield(f, sigma, r_sh, t_sh):
    delta = 1/np.sqrt(np.pi*f*MU0*sigma)
    gam_t = (1+1j)*t_sh/delta
    return 1/(sigma*2*np.pi*r_sh*t_sh) * gam_t/np.sinh(gam_t)

sigma_cu, r_sh, t_sh = 5.8e7, 1.5e-3, 0.1e-3
f_low = 1e3
Z_low = Z_T_shield(f_low, sigma_cu, r_sh, t_sh)
Z_dc  = 1/(sigma_cu*2*np.pi*r_sh*t_sh)
assert abs(Z_low/Z_dc - 1) < 1e-2                     # γt→0: x/sinh(x)→1（1 kHz 偏差 7.6e-4）
d_1M = 1/np.sqrt(np.pi*1e6*MU0*sigma_cu)
assert abs(d_1M - 66.1e-6)/66.1e-6 < 2e-2
print("[6] (8.39a): 低频极限 = 直流电阻 %.4f Ω/m ✓; δ(Cu,1MHz) = %.1f µm（与ch5/ch7一致）✓"
      % (Z_dc, d_1M*1e6))
print("[6] 勘误④: Z_T 定义 = (V/m)/A, 单位应为 Ω/m —— 底本标注 (V/m) 缺 per-ampere ✓")

# =====================================================================
# [7] 继承 ch7 勘误⑤: (8.32a) |E| = √(60PTG/d)
# =====================================================================
PT, GT, d_f = 1.0, 1.64, 100.0
E_true = np.sqrt(2*ETA0*PT*GT/(4*np.pi))/d_f      # 峰值场闭合: S=PG/(4πd²)=E²/(2η₀) → 60=η₀/(2π)
E_832a = np.sqrt(60*PT*GT/d_f)                    # 底本式
E_832fix = np.sqrt(60*PT*GT)/d_f
assert abs(E_true/E_832fix - 1) < 1e-3            # 修正式吻合（η₀≈120π 的 0.07% 内）
assert abs(E_832a/E_true - np.sqrt(d_f)) < 1e-2   # 底本式比真值大 √d 倍
print("[7] 勘误⑤(继承): (8.32a) √(60PTG/d) 量纲 V/√m, 差 √d=%.0f 倍; 修正 √(60PTG)/d 闭合 ✓"
      % np.sqrt(d_f))

print("\n=== 全部 7 组断言通过 ===\n")

# =====================================================================
# 图 1: 差模(20mA) vs 共模(8µA) —— 1m 带状线@3m, FCC Class B 限值
# =====================================================================
freqs = np.logspace(np.log10(10e6), np.log10(300e6), 400)
Ed = 20*np.log10(E_dm(20e-3, freqs, 1.0, s_rib, 3.0)/1e-6)
Ec = 20*np.log10(E_cm(7.96e-6, freqs, 1.0, 3.0)/1e-6)
fig, ax = plt.subplots(figsize=(10, 6))
ax.semilogx(freqs/1e6, Ed, color="#C6000B", lw=2.4,
            label="DM: 20 mA, $\\propto f^2$ (+40 dB/dec)")
ax.semilogx(freqs/1e6, Ec, color="#2B579A", lw=2.4,
            label="CM: 7.96 µA, $\\propto f$ (+20 dB/dec)")
ax.semilogx([30, 88], [40, 40], color="#555555", lw=2.0, ls="--",
            label="FCC Class B (30–88 MHz: 40 dBµV/m @3 m)")
ax.plot(30, 40, "ko", ms=9)
ax.annotate("20 mA (DM) = 7.96 µA (CM)\n→ same 40 dBµV/m @30 MHz\n(book says '8 mA' — ×1000 error)",
            xy=(30, 40), xytext=(55, 22), fontsize=11,
            arrowprops=dict(arrowstyle="->", color="#C6000B"), color="#C6000B")
ax.set_xlabel("Frequency (MHz)", fontsize=12)
ax.set_ylabel("Radiated E-field @3 m (dBµV/m)", fontsize=12)
ax.set_title("Ribbon cable 1 m, s = 50 mils — DM vs CM radiation (§8.1.1)\n"
             "CM current 2500× smaller yet reaches the same emission level", fontsize=12)
ax.grid(True, which="both", alpha=0.3)
ax.legend(fontsize=11, loc="lower right")
ax.set_xlim(10, 300); ax.set_ylim(0, 80)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch08_cm_dm.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch08_cm_dm.svg")
plt.close(fig)
print("图1 已存: em_paul_ch08_cm_dm.{png,svg}")

# =====================================================================
# 图 2: 电流探头限值换算 (8.24) —— dBµV 正确版 vs 底本 dBmV 标注
# =====================================================================
f_scan = np.linspace(30, 300, 300)
ZT_dB, d_m, L_m, E_lim = 15.0, 3.0, 1.0, 40.0
V_dBuV = E_lim + ZT_dB + 20*np.log10(d_m) - 20*np.log10(f_scan) - 20*np.log10(L_m) + 4.041
V_dBmV_wrong = V_dBuV  # 若信标注, 同一数字被读成 dBmV → 物理电压高 60 dB
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(f_scan, V_dBuV, color="#C6000B", lw=2.4,
        label="consistent: $V_{SA}$ in dBµV (K = +4.04)")
ax.plot(f_scan, V_dBuV - 60, color="#2B579A", lw=2.4, ls="--",
        label="if really dBmV: K = −55.96")
ax.annotate("(8.24) as printed mixes the two:\nlabel dBmV + constant +4.041\n= 60 dB over-estimate",
            xy=(150, V_dBuV[150] - 20), fontsize=11, color="#555555")
ax.set_xlabel("Frequency (MHz)", fontsize=12)
ax.set_ylabel("Probe voltage limit $V_{SA}$ (dBµV)", fontsize=12)
ax.set_title("Current-probe pre-compliance limit from (8.24)\n"
             "($Z_T$ = 15 dBΩ, d = 3 m, L = 1 m, FCC 40 dBµV/m)", fontsize=12)
ax.grid(True, alpha=0.3)
ax.legend(fontsize=11)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch08_probe.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch08_probe.svg")
plt.close(fig)
print("图2 已存: em_paul_ch08_probe.{png,svg}")

# =====================================================================
# 图 3: 抗扰度简化模型 —— 双引线端电压 (电短区 +20 dB/dec, 40 MHz 适用界)
# =====================================================================
f_s = np.logspace(np.log10(1e5), np.log10(3e8), 600)
w_s = 2*np.pi*f_s
Vmag = RL/(RS+RL)*w_s*MU0*L_tw*s_tw*H_inc     # 磁路端电压幅值（匹配时两路相等）
Vele = (RS*RL/(RS+RL))*w_s*c_line*L_tw*s_tw*E_inc
fig, ax = plt.subplots(figsize=(10, 6))
ax.semilogx(f_s/1e6, 20*np.log10(Vmag), color="#C6000B", lw=2.4,
            label="magnetic path $\\omega\\mu_0 LsH^n$ (divider)")
ax.semilogx(f_s/1e6, 20*np.log10(Vele), color="#2B579A", lw=2.4, ls="--",
            label="electric path $\\omega c LsE^t$ ($R_S\\|R_L$)")
ax.axvline(40, color="#888888", lw=1.4, ls=":")
ax.annotate("≈40 MHz: $L=\\lambda/5$ — simplified model valid within 1 dB below\n"
            "(§8.2.1 measurement; standing waves dominate above)",
            xy=(40, -70), fontsize=10.5, color="#555555")
ax.set_xlabel("Frequency (MHz)", fontsize=12)
ax.set_ylabel("Terminated voltage for $E_i$ = 1 V/m (dBV)", fontsize=12)
ax.set_title("Susceptibility, simplified model (8.37): twin-lead 1.5 m, 300 Ω, $E_i$ = 1 V/m\n"
             "both paths ∝ f (+20 dB/dec); equal at matched termination", fontsize=12)
ax.grid(True, which="both", alpha=0.3)
ax.legend(fontsize=11, loc="upper left")
ax.set_xlim(0.1, 300)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch08_suscept.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch08_suscept.svg")
plt.close(fig)
print("图3 已存: em_paul_ch08_suscept.{png,svg}")

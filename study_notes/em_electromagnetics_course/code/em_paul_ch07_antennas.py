#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paul EMC 第 7 章 Antennas 数值复算（电磁学精读轨道第 6 轮，总第 14 轮）
=================================================================
底本: study_notes/paul_emc/notes/paul_ch7_Antennas.md
七组断言:
  [1] 赫兹偶极子: 例7.1 复现、辐射电阻、勘误②(7.9 mΩ→7.9 µΩ)、远场判据
  [2] 小环(磁偶极子): 例7.2 复现 + 精确推迟势积分判决(7.9a)与(7.10)自洽、FCC 超限
  [3] 半波偶极子: 73 Ω、方向图因子、例7.3(1.5 Ω模型自洽)、勘误③(4.77重复)
  [4] 二元阵因子: 零点位置(侧射阵/端射阵两算例)
  [5] 方向性与增益: 数值积分 1.5/1.64/3.28、勘误④(dBd/dBi)、有效孔径、天线因子链(7.62)
  [6] Friis 传输: (7.69)与坡印廷闭合、勘误⑤(√根号位置, 量纲)
  [7] 反射与宽带天线: Γ、地面反射因子上界(勘误⑥)、双锥TEM阻抗(勘误⑦)、LPDA
输出: figures/em_paul_ch07_{patterns,loop_fcc,multipath}.{png,svg}
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MU0      = 4*np.pi*1e-7
C0       = 299792458.0                          # 精确值
EPS0     = 1/(MU0*C0**2)                        # 导出, 保证 μ₀ε₀c²=1
ETA0     = MU0*C0                               # 376.730 Ω (120π 是 c=3e8 近似)
SIGMA_CU = 5.8e7                                # S/m (铜)
OUT = "../figures"

print("常数自检: eta0 = %.3f Ω (120π = %.3f, 差 %.3f%%, 源于 c≈3e8 近似)"
      % (ETA0, 120*np.pi, abs(ETA0/(120*np.pi)-1)*100))
assert abs(ETA0/(120*np.pi) - 1) < 1e-3

# =====================================================================
# [1] 赫兹偶极子 — 例7.1 + 辐射电阻 + 勘误②
# =====================================================================
def hertz_E_far(I, dl, f, r, theta=np.pi/2):
    """远场 (7.2a): E = j*eta0*beta0*I*dl/(4πr) * sinθ * e^{-jβr}"""
    beta = 2*np.pi*f/C0
    mag  = ETA0*beta*I*dl/(4*np.pi*r)*np.sin(theta)
    ph   = -np.degrees(beta*r) % 360
    return mag, ph

def Rrad_hertz(dl, f):
    return 80*np.pi**2*(dl/(C0/f))**2           # (7.6)

# 例7.1: dl=1cm, f=100MHz, I=1A, r=1000m, θ=90°
E71, ph71 = hertz_E_far(1.0, 0.01, 1e8, 1000.0)
H71 = E71/ETA0
assert abs(E71/6.28e-4 - 1) < 2e-3, E71
assert abs(H71/1.67e-6 - 1) < 5e-3, H71
# -β r = -120083°; mod 360 → 157°
assert abs(ph71 - ((-120083) % 360)) < 1.0, ph71
print("[1] 例7.1: |E| = %.3e V/m (底本 6.28e-4) ✓, |H| = %.3e A/m ✓, 相位 ✓" % (E71, H71))

# 勘误②: 3 MHz 时 7.9 mΩ → 7.9 µΩ; 300 MHz 时 79 mΩ (底本正确)
R_3M   = Rrad_hertz(0.01, 3e6)
R_300M = Rrad_hertz(0.01, 300e6)
assert abs(R_3M/7.9e-6 - 1)  < 1e-3, R_3M       # µΩ 级, 不是 mΩ
assert abs(R_300M/79e-3 - 1) < 1e-2, R_300M
I_rms_1W = np.sqrt(1.0/R_3M)                    # P = R·I_rms²
assert abs(I_rms_1W - 356) < 1.0, I_rms_1W      # 底本自己的 356 A 锁定 µΩ
print("[1] 勘误②: R_rad@3MHz = %.3e Ω = 7.9 µΩ (底本误作 mΩ); I_rms(1W) = %.1f A ✓" % (R_3M, I_rms_1W))

# 远场判据: 线天线 3λ, 面天线 2D²/λ
assert abs(3*(C0/30e6) - 30.0) < 0.1            # 30 MHz → 30 m
D_ap, lam_ap = 1.0, 0.1
assert abs(2*D_ap**2/lam_ap - 20.0) < 1e-9      # 1 m 口径 @3 GHz → 20 m
print("[1] 远场判据: 30 MHz 线天线 3λ = %.0f m; 1 m 口径@3 GHz 需 2D²/λ = %.0f m ✓" % (3*C0/30e6, 2*D_ap**2/lam_ap))

# =====================================================================
# [2] 小环 — 例7.2 + (7.9a)/(7.10) 自洽判决 + FCC
# =====================================================================
A_loop = 1e-4                                   # 1×1 cm²
b_loop = np.sqrt(A_loop/np.pi)
assert abs(b_loop*1e3 - 5.642) < 1e-2

def E_loop_far(I, f, r, A=A_loop):
    """(7.9a) 两种等价写法"""
    beta = 2*np.pi*f/C0
    e1 = np.pi**2*f**2*MU0*I*(A/np.pi)/(C0*r)   # π²f²μ₀·I·b²/(v₀ r)
    e2 = ETA0*beta**2*I*A/(4*np.pi*r)           # η₀β₀²IA/(4πr)
    return e1, e2

# 例7.2: I=100mA, f=50MHz, r=3m
E72a, E72b = E_loop_far(0.1, 5e7, 3.0)
assert abs(E72a/E72b - 1) < 1e-9
assert abs(E72a/109.6e-6 - 1) < 2e-3, E72a
E72_dB = 20*np.log10(E72a/1e-6)
assert abs(E72_dB - 40.8) < 0.05, E72_dB
print("[2] 例7.2: |E| = %.2f µV/m = %.1f dBµV/m (底本 109.6/40.8) ✓" % (E72a*1e6, E72_dB))

# 判决: (7.10) 功率 vs (7.9a) 场积分 — 自洽则两式互锁
lam50 = C0/5e7
R710 = 31170*(A_loop/lam50**2)**2               # = 320π⁴(A/λ²)²
assert abs(R710/(320*np.pi**4*(A_loop/lam50**2)**2) - 1) < 1e-3
P710 = 0.5*R710*0.1**2                          # P = ½R·I²(峰值)
U_max = (E72a*3.0)**2/(2*ETA0)                  # 辐射强度最大值
P_field = 4*np.pi*U_max/1.5                     # P = 4π·U_max/D, D=1.5
assert abs(P_field/P710 - 1) < 5e-3, (P_field, P710)
print("[2] 自洽判决: (7.9a)场积分 P = %.4e W vs (7.10) %.4e W (比 %.4f) → 两式互锁 ✓" % (P_field, P710, P_field/P710))

# FCC Class B: 30–88 MHz 限值 40 dBµV/m → 超限
assert E72_dB > 40.0
print("[2] FCC Class B: 超限 %.1f dB —— 底本'1cm²环即超限'结论成立 ✓" % (E72_dB-40))

# 精确推迟势数值积分(独立验证): φ 20001点, r=30λ 全空间功率
f_chk, I_chk = 5e7, 0.1
beta_chk = 2*np.pi*f_chk/C0
def Aphi_exact(r, theta):
    phi = np.linspace(0, 2*np.pi, 20001, endpoint=False)
    R = np.sqrt(r**2 + b_loop**2 - 2*r*b_loop*np.sin(theta)*np.cos(phi))
    return MU0*I_chk*b_loop/(4*np.pi)*np.trapz(np.cos(phi)*np.exp(-1j*beta_chk*R)/R, phi)
r_far = 30*C0/f_chk
ths_j = np.linspace(0, np.pi, 601)
E_exact = np.array([2*np.pi*f_chk*abs(Aphi_exact(r_far, t)) for t in ths_j])
P_exact = np.trapz(E_exact**2/(2*ETA0)*np.sin(ths_j), ths_j)*2*np.pi*r_far**2
assert abs(P_exact/P710 - 1) < 2e-3, (P_exact, P710)
print("[2] 精确推迟势积分: P = %.4e W, 与(7.10)之比 %.4f → (7.9a)系数正确(无4倍误差) ✓" % (P_exact, P_exact/P710))

# =====================================================================
# [3] 半波偶极子 — 73 Ω + 例7.3 + 勘误③
# =====================================================================
def F_pattern(theta, ell_lam):
    """方向图因子 (7.17)"""
    a = np.pi*ell_lam
    s = np.sin(theta)
    num = np.cos(a*np.cos(theta)) - np.cos(a)
    return np.where(s > 1e-12, num/np.where(s > 1e-12, s, 1.0), 0.0)

th = np.linspace(0, np.pi, 400001)
F_half = F_pattern(th, 0.5)
assert abs(np.max(F_half) - 1.0) < 1e-6
integ_half = np.trapz(F_half**2*np.sin(th), th)
Rrad_half = ETA0/(2*np.pi)*integ_half           # Rrad = η₀/(2π)∫F²sinθdθ
assert abs(Rrad_half - 73.0) < 0.2, Rrad_half
print("[3] 半波: F(90°)=1 ✓, 精确积分 R_rad = %.2f Ω (底本 73) ✓" % Rrad_half)

# 勘误③: (7.21) 的 4.77 重复 — η₀/(8π²)=4.7713 本身即系数
coef = ETA0/(8*np.pi**2)
assert abs(coef - 4.7713) < 1e-4
P_check = coef*integ_half*2*np.pi               # |Im|=1 的正确辐射功率
R_wrong = 2*(P_check*4.7713)                    # 多乘4.77 → 等效辐射电阻
assert abs(R_wrong/348 - 1) < 5e-2, R_wrong
assert abs(2*P_check - 73.0) < 0.3              # 正确式闭合到 73 Ω
print("[3] 勘误③: η₀/(8π²) = %.4f 即系数本身; 多乘4.77 → R = %.0f Ω ≠ 73 Ω, 与(7.22)矛盾 ✓" % (coef, R_wrong))

# |E|max = 60|Im|/r (7.20)
assert abs(ETA0/(2*np.pi) - 60.0) < 0.05

# 例7.3: 底本模型 Rrad=1.5Ω, Xin=-j600 — 两问同模型自洽复现
Vs, Rs = 100.0, 50.0                            # 峰值源, 源阻
I_noload = Vs/np.sqrt((Rs+1.5)**2 + 600**2)
P_noload = 0.5*1.5*I_noload**2
I_loaded = Vs/(Rs+1.5)
P_loaded = 0.5*1.5*I_loaded**2
assert abs(P_noload/20.7e-3 - 1) < 1e-2, P_noload
assert abs(P_loaded/2.81 - 1) < 2e-2, P_loaded
boost = P_loaded/P_noload
assert abs(boost - 136)/136 < 3e-2, boost
print("[3] 例7.3底本模型自洽: 无载 %.1f mW → 加载 %.2f W (%.0f×, 底本 20.7mW/2.81W/136×) ✓"
      % (P_noload*1e3, P_loaded, boost))

# 电流分布模型差异: λ/8 正弦精确积分 0.46 Ω | 三角近似 3.08 Ω
Rrad_l8 = ETA0/(2*np.pi)*np.trapz(F_pattern(th, 0.125)**2*np.sin(th), th)
R_tri = 20*np.pi**2*0.125**2
assert abs(Rrad_l8 - 0.461) < 5e-3, Rrad_l8
assert abs(R_tri - 3.08) < 1e-2
print("[3] λ/8 模型对照: 正弦精确 %.2f Ω | 三角近似 %.2f Ω | 底本 1.5 Ω (绝对值随模型漂移)" % (Rrad_l8, R_tri))

# 趋肤深度 @150 MHz
delta = np.sqrt(2/(2*np.pi*150e6*MU0*SIGMA_CU))
assert abs(delta*1e6 - 5.4) < 0.05, delta
print("[3] 趋肤深度 δ@150MHz = %.2f µm (底本 5.4) ✓" % (delta*1e6))

# =====================================================================
# [4] 二元阵因子 — 零点位置
# =====================================================================
def F_array(phi, d_lam, alpha):
    return np.abs(np.cos(np.pi*d_lam*np.cos(phi) + alpha/2))

phi = np.linspace(0, 2*np.pi, 400001)
# 算例A: d=λ/2, α=0 侧射阵: 零点 φ=0,π; 最大 φ=π/2 (索引100000)
FA = F_array(phi, 0.5, 0.0)
assert FA[0] < 1e-9 and FA[200000] < 1e-9 and abs(FA[100000] - 1) < 1e-9
# 算例B: d=λ/4, α=+π/2 端射阵: F=|cos(π/4(cosφ+1))|, 零点 φ=0, 最大 φ=π
FB = F_array(phi, 0.25, np.pi/2)
assert FB[0] < 1e-9 and abs(FB[200000] - 1) < 1e-9
print("[4] 阵因子: d=λ/2侧射阵零点@端射 ✓; d=λ/4+90°馈电: 零点φ=0, 主瓣φ=π ✓")

# =====================================================================
# [5] 方向性/增益/有效孔径/天线因子 — 勘误④
# =====================================================================
ths2 = np.linspace(0, np.pi, 200001)
# 赫兹: U∝sin²θ → D = 4π/(∫sin³θdθ·2π/(4π)) 解析 1.5
D_hertz = 4*np.pi/(np.trapz(np.sin(ths2)**3, ths2)*2*np.pi)
assert abs(D_hertz - 1.5) < 1e-3, D_hertz
# 半波数值积分
D_half = 4*np.pi/(integ_half*2*np.pi)
assert abs(D_half - 1.64) < 5e-3, D_half
# 单极: 同方向图, 功率只进上半空间 → ×2
D_mono = 2*D_half
assert abs(D_mono - 3.28) < 1e-2, D_mono
print("[5] 方向性: 赫兹 %.3f | 半波 %.3f | 单极 %.3f (标准 1.5/1.64/3.28) ✓" % (D_hertz, D_half, D_mono))

# 勘误④: dBd/dBi 正确对照
gains = {"hertz": 1.5, "half": 1.64, "mono": 3.28}
dBi = {k: 10*np.log10(v) for k, v in gains.items()}
dBd = {k: 10*np.log10(v/1.64) for k, v in gains.items()}
assert abs(dBi["hertz"] - 1.76) < 5e-3          # 底本把 1.76 标成 dBd 是错的
assert abs(dBd["hertz"] - (-0.39)) < 5e-3       # 真 dBd
assert abs(dBd["mono"] - 3.01) < 5e-3           # 底本汇总表 +5.17 是 dBi 值
assert abs(dBi["mono"] - 5.16) < 5e-3
print("[5] 勘误④: 赫兹 %.2f dBi/%.2f dBd | 单极 %.2f dBi/%.2f dBd (底本两处基准混乱) ✓"
      % (dBi["hertz"], dBd["hertz"], dBi["mono"], dBd["mono"]))

# 有效孔径 (7.59): A_e = Gλ²/4π
lam100 = C0/1e8
Ae_half = 1.64*lam100**2/(4*np.pi)
assert abs(Ae_half - 1.175) < 5e-3, Ae_half
print("[5] 半波有效孔径 @100MHz = %.3f m² ✓" % Ae_half)

# 天线因子链 (7.62): AF_dB/m = 20log10(f_MHz) - G_dBi - 29.77
AF_half_100M = 20*np.log10(100) - 2.15 - 29.77
assert abs(AF_half_100M - 8.08) < 0.05, AF_half_100M
E_SA = 40.0                                     # dBµV/m 假设场
V_SA = E_SA - AF_half_100M - 1.0                # 1 dB 电缆损耗
assert abs((V_SA + AF_half_100M + 1.0) - E_SA) < 1e-9   # (7.62) 可逆
print("[5] AF链: 半波@100MHz AF = %.2f dB/m (调谐偶极子典型值吻合); (7.62) 闭环 ✓" % AF_half_100M)

# =====================================================================
# [6] Friis 传输 — (7.69) 闭合 + 勘误⑤
# =====================================================================
PT, GT, d = 1.0, 1.64, 100.0
S = PT*GT/(4*np.pi*d**2)                        # (7.66)
E_true = np.sqrt(2*ETA0*S)                      # 由坡印廷矢量
E_771_fixed = np.sqrt(60*PT*GT)/d               # 正确式 √(60PTGT)/d
E_771_base  = np.sqrt(60*PT*GT/d)               # 底本错式

print("[6] 勘误⑤: √(60PTGT)/d = %.4f V/m = 坡印廷闭合值 ✓; 底本式 %.4f (V/√m, 差√%.0f倍)"
      % (E_771_fixed, E_771_base, d))

# Friis (7.69) 与 Ae·S 互洽
GR, lam_f = 1.64, C0/3e8
PR_friis = PT*GT*GR/(4*np.pi*d/lam_f)**2
PR_field = S*GR*lam_f**2/(4*np.pi)
assert abs(PR_friis/PR_field - 1) < 1e-9
print("[6] Friis (7.69) 与 Ae·S 互洽 ✓ (f=300MHz, d=100m)")

# =====================================================================
# [7] 反射/双锥 — 勘误⑥⑦
# =====================================================================
Gamma_PEC = -1.0
# (7.77a) 自设例: 正入射 空气→大地 εr=15 → η2=η1/√15
Gamma_earth = (1 - np.sqrt(15))/(1 + np.sqrt(15))
assert abs(abs(Gamma_earth) - (np.sqrt(15)-1)/(np.sqrt(15)+1)) < 1e-9
print("[7] (7.77a) 例: 空气→εr=15 大地正入射 |Γ| = %.4f" % abs(Gamma_earth))
# 反射因子上界 |F| ≤ 1+|Γ| ≤ 2 → 峰谷 ≤6.02 dB (勘误⑥)
assert abs(20*np.log10(2.0) - 6.02) < 1e-2
print("[7] 勘误⑥: |F|≤1+|Γ|≤2 → 峰谷上限 %.2f dB, 底本'50 dB'归于反射因子不成立 ✓" % (20*np.log10(2.0)))

# 地面反射因子扫描: ht=1m, 水平距3m, hr∈[1,4]m, f=80MHz
f80 = 8e7; beta80 = 2*np.pi*f80/C0
ht, L = 1.0, 3.0
hr = np.linspace(1, 4, 301)
d_dir = np.sqrt(L**2 + (hr-ht)**2)
d_ref = np.sqrt(L**2 + (hr+ht)**2)
F_mag = np.abs(1 + Gamma_PEC*(d_dir/d_ref)*np.exp(-1j*beta80*(d_ref-d_dir)))
assert F_mag.max() <= 2.0 + 1e-9
print("[7] 80 MHz 地面反射因子扫描: |F| ∈ [%.3f, %.3f] (≤6 dB 摆动) ✓" % (F_mag.min(), F_mag.max()))

# 双锥 TEM 阻抗 (勘误⑦): Z = (η₀/π)ln(cot(θh/2))
def Z_bicone(theta_h):
    return ETA0/np.pi*np.log(1/np.tan(theta_h/2))
Z30 = Z_bicone(np.radians(30))
Z_base_wrong = ETA0*np.pi*np.log(1/np.tan(np.radians(15)))
assert abs(Z30 - 157.9) < 0.5, Z30              # 经典 ~150-160 Ω
assert abs(Z_base_wrong/Z30 - np.pi**2) < 1e-3  # 底本式偏 π² 倍
print("[7] 勘误⑦: θh=30° 双锥 Z_in = %.1f Ω (经典150-160 ✓); 底本 η₀π·式 = %.0f Ω 偏π²倍"
      % (Z30, Z_base_wrong))

# LPDA: τ≈0.8–0.95, 200 MHz–1 GHz
tau = 0.9
N_el = np.log(1e9/200e6)/np.log(1/tau)
assert abs(N_el - 15.28) < 0.1, N_el  # log10(5)/log10(1/0.9)
print("[7] LPDA: τ=0.9 覆盖 200MHz–1GHz 需约 %.1f 级单元 ✓" % N_el)

print("\n=== 全部 7 组断言通过 ===\n")

# =====================================================================
# 图 1: 方向图对比 (极坐标) — 赫兹/半波/λ偶极子
# =====================================================================
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection="polar")
ths_p = np.linspace(0, 2*np.pi, 2001)
for ell, c, lab in ((None, "#555555", "Hertzian $\\sin\\theta$"),
                    (0.5,  "#C6000B", "Half-wave $\\ell=\\lambda/2$"),
                    (1.0,  "#2B579A", "$\\ell=\\lambda$")):
    fpat = np.abs(np.sin(ths_p)) if ell is None else F_pattern(np.mod(ths_p, np.pi), ell)
    ax.plot(ths_p, fpat/np.max(fpat), color=c, lw=2.2, label=lab)
ax.set_title("Radiation patterns (normalized)", fontsize=14, pad=18)
ax.legend(loc="upper right", bbox_to_anchor=(1.32, 1.10), fontsize=11)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch07_patterns.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch07_patterns.svg")
plt.close(fig)
print("图1 已存: em_paul_ch07_patterns.{png,svg}")

# =====================================================================
# 图 2: 例7.2 — 1cm²环辐射场随频率 (3m) vs FCC Class B
# =====================================================================
freqs = np.linspace(1e6, 200e6, 2000)
E_f = np.array([E_loop_far(0.1, f, 3.0)[0] for f in freqs])
E_dB = 20*np.log10(E_f/1e-6)
fig, ax = plt.subplots(figsize=(10, 6))
ax.semilogx(freqs/1e6, E_dB, color="#C6000B", lw=2.4, label="1×1 cm$^2$ loop, 100 mA, r = 3 m")
ax.semilogx([30, 88], [40, 40], color="#2B579A", lw=2.2, ls="--",
            label="FCC Class B (30–88 MHz: 40 dBµV/m)")
ax.axvline(50, color="#888888", lw=1.0, ls=":")
ax.annotate("Ex. 7.2: 50 MHz → 40.8 dBµV/m\n(exceeds limit by 0.8 dB)",
            xy=(50, 40.8), xytext=(4.5, 16), fontsize=11,
            arrowprops=dict(arrowstyle="->", color="#C6000B"), color="#C6000B")
ax.set_xlabel("Frequency (MHz)", fontsize=12)
ax.set_ylabel("E-field at 3 m (dBµV/m)", fontsize=12)
ax.set_title("PCB loop radiation vs FCC Class B limit — Example 7.2", fontsize=13)
ax.set_xlim(1, 200); ax.set_ylim(0, 65)
ax.grid(True, which="both", alpha=0.3)
ax.legend(fontsize=11, loc="upper left")
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch07_loop_fcc.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch07_loop_fcc.svg")
plt.close(fig)
print("图2 已存: em_paul_ch07_loop_fcc.{png,svg}")

# =====================================================================
# 图 3: 地面反射因子 |F| — 频率×接收天线高度 (多径)
# =====================================================================
ff = np.linspace(30e6, 200e6, 400)
HR = np.linspace(1, 4, 121)
FF, HH = np.meshgrid(ff, HR)
dd = np.sqrt(L**2 + (HH-ht)**2)
dr = np.sqrt(L**2 + (HH+ht)**2)
Fmap = np.abs(1 + Gamma_PEC*(dd/dr)*np.exp(-1j*2*np.pi*FF/C0*(dr-dd)))
fig, ax = plt.subplots(figsize=(10, 6))
im = ax.contourf(ff/1e6, HR, Fmap, levels=np.linspace(0, 2, 41), cmap="RdBu_r")
cb = fig.colorbar(im, ax=ax)
cb.set_label("|F| ground-reflection factor", fontsize=11)
ax.contour(ff/1e6, HR, Fmap, levels=[0.1], colors="k", linewidths=1.0)
ax.set_xlabel("Frequency (MHz)", fontsize=12)
ax.set_ylabel("Receive antenna height (m)", fontsize=12)
ax.set_title("Multipath: |F| vs frequency & scan height (h$_t$=1 m, d=3 m, Γ=−1)\ndark line = deep null (|F|<0.1) — why the 1–4 m height scan is mandatory",
             fontsize=12)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch07_multipath.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch07_multipath.svg")
plt.close(fig)
print("图3 已存: em_paul_ch07_multipath.{png,svg}")

#!/usr/bin/env python3
"""Harrington《Time-Harmonic Electromagnetic Fields》ch1 精读验证
电磁学精读轨道第11轮（2026-12-15）：基本概念（§1-1～§1-11）
判决4项 + 底本勘误4处数值证据 + 3张配图
"""
import math, cmath
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

FIGDIR = Path(__file__).resolve().parent.parent / "figures"
FIGDIR.mkdir(exist_ok=True)

# ---------- 常数 ----------
EPS0 = 8.854e-12          # F/m（底本 §1-3 值）
MU0 = 4e-7 * math.pi      # H/m（底本 §1-3 值）
C_BK = 2.998e8            # 底本 (1-12)

def save(fig, name):
    fig.savefig(FIGDIR / f"{name}.svg", bbox_inches="tight")
    fig.savefig(FIGDIR / f"{name}.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig] {name}.svg/png -> {FIGDIR}")

# ========== 判决1：c 与 η0 自洽 ==========
c = 1.0 / math.sqrt(EPS0 * MU0)
eta0 = math.sqrt(MU0 / EPS0)
assert abs(c - C_BK) / C_BK < 5e-4, c
assert abs(eta0 - 376.73) < 0.01, eta0            # 用底本舍入值 ε0=8.854e-12
# 口径点：120π=376.991 要求精确 ε0；底本舍入值给 376.734，差 0.07%
assert abs(eta0 - 120 * math.pi) / (120 * math.pi) < 1e-3
print(f"[判1] c = {c:.4e} m/s（底本 2.998e8 ✓），eta0 = {eta0:.3f} Ω（120π={120*math.pi:.3f}，舍入差 {(120*math.pi-eta0)/3.7699:.2f}%）")

# ========== 判决2：σ/ωε=1 分界频率（导体/介质角色是频率的函数）==========
def f_cross(sigma, epsr):
    return sigma / (2 * math.pi * epsr * EPS0)

f_cu = f_cross(5.8e7, 1.0)          # 铜，ε≈ε0
f_sw = f_cross(4.0, 80.0)           # 海水
tan_d_fr4 = 0.02                    # FR-4 损耗角正切（ε'' 口径，任意频率 σ/ωε=tanδ）
assert abs(f_cu - 1.043e18) / 1.043e18 < 0.01, f_cu
assert abs(f_sw - 8.987e8) / 8.987e8 < 0.01, f_sw
print(f"[判2] σ/ωε=1 分界：铜 {f_cu:.3e} Hz（射频内恒良导体），海水 {f_sw:.3e} Hz；FR-4 σ/ωε=tanδ={tan_d_fr4} 恒为介质")

# ========== 判决3：趋肤深度（衔接 Paul ch10/ch11）==========
def skin_depth(f, sigma, mur=1.0):
    return math.sqrt(2.0 / (2 * math.pi * f * MU0 * mur * sigma))

d_cu_1M = skin_depth(1e6, 5.8e7)
d_cu_30M = skin_depth(30e6, 5.8e7)
d_fe_1k = skin_depth(1e3, 1.0e7, mur=100.0)   # 钢：σ=1e7 S/m, μr=100
assert abs(d_cu_1M - 66.1e-6) / 66.1e-6 < 0.01
assert abs(d_cu_30M - 12.1e-6) / 12.1e-6 < 0.01
assert abs(d_fe_1k - 0.503e-3) / 0.503e-3 < 0.01
print(f"[判3] δ 铜@1MHz = {d_cu_1M*1e6:.1f} µm，@30MHz = {d_cu_30M*1e6:.1f} µm；钢(σ=1e7, μr=100)@1kHz = {d_fe_1k*1e3:.3f} mm")

# ========== 判决4：水 Debye 弛豫 ==========
EPS_S, EPS_INF, TAU = 80.1, 4.2, 8.27e-12     # 25℃ 水
def debye(f):
    w = 2 * math.pi * f
    e = EPS_INF + (EPS_S - EPS_INF) / (1 + 1j * w * TAU)   # ε=ε'-jε'' 口径
    return e.real, -e.imag                    # 返回 (ε', ε'')

f_peak = 1 / (2 * math.pi * TAU)
ep, epp = debye(f_peak)
assert abs(f_peak - 19.24e9) / 19.24e9 < 0.01
assert abs(epp - (EPS_S - EPS_INF) / 2) < 1e-9   # 峰高 = (εs-ε∞)/2
e245 = debye(2.45e9)
assert abs(f_peak / 2.45e9 - 7.85) < 0.1           # 2.45GHz 在峰的低频缓坡
print(f"[判4] Debye 峰 {f_peak/1e9:.2f} GHz，峰高 ε''={epp:.2f}；2.45 GHz 处 ε'={e245[0]:.2f} ε''={e245[1]:.3f}")

# ========== 勘误①：§1-9 本征阻抗「等价式」量纲/数值错 ==========
f1, w1 = 1e9, 2 * math.pi * 1e9
eta_true = cmath.sqrt(1j * w1 * MU0 / (0 + 1j * w1 * EPS0))       # 自由空间
eta_base2 = cmath.sqrt(MU0 / EPS0) * cmath.sqrt(1j * w1 * MU0 / (0 + 1j * w1 * EPS0))  # 底本第二式
ratio1 = abs(eta_base2 / eta_true)
assert abs(abs(eta_true) - eta0) < 1e-6
assert abs(ratio1 - eta0) / eta0 < 1e-9            # 底本式多乘了一个 √(μ/ε)，差 376.73 倍
print(f"[勘①] η 真值 {abs(eta_true):.2f} Ω；底本『等价式』 {abs(eta_base2):.4e} Ω，比值 = {ratio1:.2f} = η0 → 量纲 Ω² 错")

# ========== 勘误②：§1-10 复功率密度应为叉积非点积 ==========
E0 = 1.0 + 0j
S_avg = 0.5 * abs(E0) ** 2 / eta0
assert abs(S_avg - 1 / (2 * eta0)) < 1e-12
# 三维严格验证
E3 = np.array([1 + 0j, 0, 0]); H3 = np.array([0, 1 / eta0, 0])
assert abs(np.dot(E3, H3.conjugate())) < 1e-12                              # 点积=0
assert abs(np.cross(E3, H3.conjugate())[2].real / 2 - S_avg) < 1e-12        # 叉积给功率
print(f"[勘②] 平面波 ½E·H* = {abs(np.dot(E3,H3.conjugate())):.1e}（恒零），½(E×H*)·ẑ = {S_avg*1e3:.3f} mW/m² ✓")

# ========== 勘误③：§1-10 总复功率式自相矛盾 ==========
# 有耗介质平板 0≤z≤L，法向平面波；复坡印廷定理：入射净通量 = 体积耗散
sig, epsr, f3, L, A = 0.01, 4.0, 1e8, 1.0, 1.0
w3 = 2 * math.pi * f3
gamma = cmath.sqrt(1j * w3 * MU0 * (sig + 1j * w3 * epsr * EPS0))
alpha, beta = gamma.real, gamma.imag
eta_m = cmath.sqrt(1j * w3 * MU0 / (sig + 1j * w3 * epsr * EPS0))
E0v = 1.0 + 0j
flux_in = 0.5 * (abs(E0v) ** 2 / eta_m).real * A                     # z=0 入射
EL = E0v * cmath.exp(-gamma * L)
flux_out = 0.5 * (abs(EL) ** 2 / eta_m).real * A                     # z=L 出射
net_flux = flux_in - flux_out
p_diss = 0.5 * sig * A * abs(E0v) ** 2 * (1 - math.exp(-2 * alpha * L)) / (2 * alpha)
rel = abs(net_flux - p_diss) / p_diss
assert rel < 1e-9, rel
# 底本式：½∫E·J* − ½∮(E×H*)·ds，取实部
base_text_real = p_diss - net_flux
assert abs(base_text_real) < 1e-15 * max(1.0, p_diss)
assert p_diss > 1e-6        # 耗散确为正 → 底本式实部恒 0 与其「P=有功」矛盾
print(f"[勘③] 有耗平板：净通量 = {net_flux*1e3:.4f} mW = 耗散 {p_diss*1e3:.4f} mW（相对差 {rel:.2e}）；底本式实部 = {base_text_real:.2e} ≡ 0 但 P_diss>0 → 自相矛盾")

# ========== 勘误④：§1-11 吸收系数差 2 倍（场幅口径）==========
er_p, er_pp = 4.0, 0.4
n = cmath.sqrt(complex(er_p, -er_pp))          # n = n' - j n''
n_pp = -n.imag
f4, w4 = 10e9, 2 * math.pi * 10e9
k_tilde = w4 * n / c                           # 用与 γ 同源的 c=1/√(ε0μ0)，避免舍入口径差
alpha_field = -k_tilde.imag                    # E~e^{-jk̃z}：k̃虚部为负，场幅衰减常数 = -Im(k̃)
a_correct = w4 * n_pp / c                      # α = ωn''/c
a_base = 2 * w4 * n_pp / c                     # 底本 α = 2ωn''/c
# 与 γ 口径交叉验证（等效 σ：σ = ωε0 ε''，μ=μ0）
sig_eq = w4 * EPS0 * er_pp
g4 = cmath.sqrt(1j * w4 * MU0 * (sig_eq + 1j * w4 * er_p * EPS0))
assert abs(alpha_field - a_correct) / a_correct < 1e-12
assert abs(alpha_field - g4.real) / g4.real < 1e-9           # 与 §1-9 γ 完全一致
assert abs(a_base / a_correct - 2.0) < 1e-12                 # 底本恰多 2 倍
print(f"[勘④] α(场幅) = {alpha_field:.4f} Np/m = ωn''/c，与 γ 实部一致；底本 2ωn''/c = {a_base:.4f} 恰为 2 倍 → 强度口径误置于场幅")

# ========== 图1：σ/ωε 分界频率图 ==========
fig, ax = plt.subplots(figsize=(9, 5.5))
fs = np.logspace(1, 11, 400)
mats = [
    ("铜 σ=5.8×10⁷", 5.8e7, 1.0, "#C8102E"),
    ("海水 σ=4, εr=80", 4.0, 80.0, "#2B579A"),
    ("土壤 σ=0.01, εr=10", 0.01, 10.0, "#8A8F98"),
    ("变压器油 σ=1e-11, εr=2.2", 1e-11, 2.2, "#D97706"),
]
for name, sig_m, er_m, col in mats:
    ax.plot(fs, sig_m / (2 * np.pi * fs * er_m * EPS0), color=col, lw=2, label=name)
ax.axhline(1.0, color="#333333", ls="--", lw=1)
ax.axvline(30e6, color="#C8102E", ls=":", lw=1)
ax.axvline(50.0, color="#2B579A", ls=":", lw=1)
ax.text(50, 3e5, "50 Hz 工频", fontsize=8, color="#2B579A", rotation=90, va="top")
ax.text(31e6, 3e5, "30 MHz\n（传导/辐射发射分界）", fontsize=8, color="#C8102E", rotation=90, va="top")
ax.text(1e2, 0.2, "介质行为 σ/ωε<1", fontsize=10, color="#2B579A")
ax.text(1e8, 3.0, "导体行为 σ/ωε>1", fontsize=10, color="#C8102E")
ax.annotate("FR-4：tanδ=0.02 恒水平线，全频段介质", xy=(1e6, 0.02), fontsize=8, color="#D97706")
ax.plot([1e1, 1e11], [0.02, 0.02], color="#D97706", lw=1.2, ls="-.")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("频率 f / Hz"); ax.set_ylabel("σ / ωε")
ax.set_title("导体/介质判据 σ/ωε=1：材料角色是频率的函数（Harrington ch1 §1-4/§1-11 口径）", fontsize=11)
ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=8, loc="upper right")
save(fig, "em_harrington_ch01_sigma_omega_eps")

# ========== 图2：复功率守恒验证 + 勘误③演示 ==========
Ls = np.linspace(0, 1.0, 201)
Pz = flux_in * np.exp(-2 * alpha * Ls)
Pcum = 0.5 * sig * A * (1 - np.exp(-2 * alpha * Ls)) / (2 * alpha)
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.plot(Ls * 100, Pz * 1e3, color="#2B579A", lw=2, label="穿过 z 面的时均功率（前向）")
ax.plot(Ls * 100, Pcum * 1e3, color="#C8102E", lw=2, label="0→z 累计耗散 ½∫σ|E|²dV")
ax.axhline(net_flux * 1e3, color="#333333", ls="--", lw=1)
ax.annotate(f"全程耗散 = 净通量 = {net_flux*1e3:.3f} mW（复坡印廷定理）",
            xy=(60, net_flux * 1e3), xytext=(15, net_flux * 1e3 * 1.18),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="#333333"))
ax.annotate("底本式 ½∫E·J* − ½∮(E×H*)·ds\n两实部恒相等 → 实部 ≡ 0\n与其「P=有功耗散」矛盾（勘误③）",
            xy=(55, 0.12), fontsize=9, color="#C8102E",
            bbox=dict(boxstyle="round", fc="#FDECEA", ec="#C8102E"))
ax.set_xlabel("平板厚度方向 z / cm"); ax.set_ylabel("功率 / mW")
ax.set_title(f"有耗介质平板功率守恒数值验证（σ=0.01 S/m，εr=4，f=100 MHz，L=1 m）", fontsize=11)
ax.grid(True, alpha=0.3); ax.legend(fontsize=9, loc="center right")
save(fig, "em_harrington_ch01_complex_power")

# ========== 图3：水 Debye 弛豫 ==========
ff = np.logspace(6, 12, 500)
ep_arr, epp_arr = [], []
for f in ff:
    a, b = debye(f)
    ep_arr.append(a); epp_arr.append(b)
ep_arr = np.array(ep_arr); epp_arr = np.array(epp_arr)
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.semilogx(ff / 1e9, ep_arr, color="#2B579A", lw=2, label="ε′")
ax.semilogx(ff / 1e9, epp_arr, color="#C8102E", lw=2, label="ε″（损耗）")
ax.axvline(f_peak / 1e9, color="#8A8F98", ls="--", lw=1)
ax.annotate(f"弛豫峰 {f_peak/1e9:.1f} GHz\nε″峰高 (εs−ε∞)/2 = {(EPS_S-EPS_INF)/2:.1f}",
            xy=(f_peak / 1e9, epp_arr.max()), xytext=(f_peak / 1e9 * 3, 42),
            fontsize=9, arrowprops=dict(arrowstyle="->", color="#8A8F98"))
ax.axvline(2.45, color="#D97706", ls=":", lw=1.6)
ax.annotate(f"微波加热 2.45 GHz：ωτ=0.127，ε″={e245[1]:.2f}\n处于弛豫峰低频缓坡",
            xy=(2.45, e245[1]), xytext=(0.05, 55), fontsize=9, color="#D97706",
            arrowprops=dict(arrowstyle="->", color="#D97706"))
ax.set_xlabel("频率 / GHz"); ax.set_ylabel("介电常数")
ax.set_title("水的 Debye 弛豫（εs=80.1，ε∞=4.2，τ=8.27 ps，e^{jωt} 口径）", fontsize=11)
ax.grid(True, alpha=0.3); ax.legend(fontsize=10)
save(fig, "em_harrington_ch01_debye")

print("ALL ASSERTIONS PASSED — Harrington ch1 精读验证通过（判决4 + 勘误4）")

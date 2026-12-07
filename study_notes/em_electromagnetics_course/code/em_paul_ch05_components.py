#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EM_paul_ch05 非理想器件验证代码（电磁学轨道第 4 轮，2026-12-07）

依据：Paul《Introduction to Electromagnetic Compatibility》2nd ed. ch5
底本：study_notes/paul_emc/notes/paul_ch5_Nonideal_Components.md（完整精洗版，30.4KB）

7 组断言：
[1] 导线趋肤：复算底本例题 5.1（20 AWG 铜 @200 MHz：δ、r_hf、内感）+ 转折频率
[2] 平行双线：ℓ_e、c、Z_C 公式 + 复算复习题 5.1（250 mils 间距）
[3] 电阻模型（5.13）：电路法与公式法一致、DC→R、f1 与 f0 特征频率、相移三段
[4] 电容模型：SRF 复算（470 pF→62 MHz、0.1 µF→4.25 MHz）+ 习题 5.6 电流分流
[5] 电感模型（5.22）：1.2 µH + 1.7 pF → SRF≈110 MHz，阻抗峰位置（底本 mH 系讹误，见注释）
[6] 共模扼流圈：CM/DM 分解可逆、Z_CM=jω(L+M)、Z_DM=jω(L−M)、L=M → DM 零阻抗
[7] 磁珠复磁导率：Z = ωμ₀μ″K + jωμ₀μ′K 分解恒等式
输出 3 张图到 ../figures/（PNG+SVG）。
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = str(Path(__file__).resolve().parent.parent / "figures")
Path(OUT).mkdir(parents=True, exist_ok=True)

mu0 = 4e-7 * np.pi
eps0 = 8.8541878128e-12
sigma_cu = 5.8e7
MIL = 2.54e-5  # m

def skin_depth(f, sigma=sigma_cu):
    return 1.0 / np.sqrt(np.pi * f * mu0 * sigma)

# ---------- [1] 导线趋肤：复算底本例题 5.1 ----------
f1x, rw = 200e6, 16 * MIL  # 20 AWG
delta = skin_depth(f1x)
r_dc = 1.0 / (sigma_cu * np.pi * rw**2)
r_hf = rw / (2 * delta) * r_dc            # = 1/(σ·2π·rw·δ)
r_hf_alt = 1.0 / (sigma_cu * 2 * np.pi * rw * delta)
li_dc = mu0 / (8 * np.pi)                 # 50 nH/m
li_hf = (2 * delta / rw) * li_dc
assert abs(r_hf - r_hf_alt) / r_hf < 1e-12, "r_hf 两式一致"
assert abs(delta / MIL - 0.184) < 0.002, f"δ={delta/MIL:.3f} mils (底本 0.184)"
assert abs(r_hf - 1.44) < 0.02, f"r_hf={r_hf:.3f} Ω/m (底本 1.44)"
assert abs(li_hf - 1.15e-9) < 0.02e-9, f"ℓ_i,hf={li_hf*1e9:.3f} nH/m (底本 1.15)"
assert abs(li_dc - 50e-9) < 1e-12, "ℓ_i,dc = 50 nH/m"
f_trans = 1.0 / (np.pi * mu0 * sigma_cu * (rw / 2) ** 2)  # δ = rw/2 转折
print(f"[1] 例题5.1复算: δ={delta/MIL:.3f} mils, r_hf={r_hf:.3f} Ω/m, ℓ_i,hf={li_hf*1e9:.3f} nH/m "
      f"(底本 0.184/1.44/1.15); 趋肤转折频率 {f_trans/1e3:.1f} kHz  PASS")

# ---------- [2] 平行双线 + 复习题 5.1 ----------
def two_wire_params(s, r_w):
    g = np.log(s / r_w)
    l_e = mu0 / np.pi * g          # H/m
    c = np.pi * eps0 / g           # F/m
    return l_e, c, g

s250 = 250 * MIL
l_e, c_, g = two_wire_params(s250, rw)
l_e_nHin = l_e * 1e9 * 0.0254
c_pFin = c_ * 1e12 * 0.0254
eta0 = np.sqrt(mu0 / eps0)              # 376.730 Ω, 精确波阻抗
Z_C = 120 * g                            # 教材近似式
Z_C_exact = (eta0 / np.pi) * g           # 精确式 = √(ℓ/c)
assert abs(l_e_nHin - 27.9) < 0.3, f"ℓ_e={l_e_nHin:.2f} nH/in (底本 27.9)"
assert abs(c_pFin - 0.257) < 0.005, f"c={c_pFin:.3f} pF/in (底本 0.257)"
assert abs(Z_C_exact - np.sqrt(l_e / c_)) / Z_C_exact < 1e-9, "精确 Z_C=(η0/π)ln 与 √(ℓ/c) 一致"
assert abs(Z_C - Z_C_exact) / Z_C_exact < 1e-3, "教材 120ln 是 (η0/π)ln 的四舍五入"
# 外感约为内感 10 倍（50 mils 间距典型结论）
l_e50, _, _ = two_wire_params(50 * MIL, rw)
ratio = l_e50 * 0.0254 * 1e9 / (li_dc * 0.0254 * 1e9)
assert ratio > 8, f"外感/内感={ratio:.1f} (底本称约10倍)"
print(f"[2] 复习题5.1复算: ℓ_e={l_e_nHin:.2f} nH/in, c={c_pFin:.3f} pF/in, Z_C={Z_C:.1f}Ω; "
      f"50mils间距外感/内感={ratio:.1f}  PASS")

# ---------- [3] 电阻模型 ----------
R, Cpar, Llead = 1.05e3, 1.2e-12, 14e-9  # 底本实测拟合参数
def z_resistor_circuit(w):
    zc = 1.0 / (1j * w * Cpar)
    return (R * zc) / (R + zc) + 1j * w * Llead
def z_resistor_formula(w):
    # 底本式(5.13)：分子虚部印作 jω/(RC)，量纲为 1/s² 而非 Ω/s（排版讹误）；
    # 按 R∥C 串 L 通分应为 jωL/(RC)，此处用修正式
    num = Llead * (1 / (Llead * Cpar) - w**2) + 1j * w * Llead / (R * Cpar)
    den = 1j * w + 1 / (R * Cpar)
    return num / den
wtest = 2 * np.pi * np.logspace(5, 10, 40)
assert np.max(np.abs(z_resistor_circuit(wtest) - z_resistor_formula(wtest))
              / np.abs(z_resistor_circuit(wtest))) < 1e-9, "电路法≡公式(5.13)"
assert abs(abs(z_resistor_circuit(2 * np.pi * 1.0)) - R) / R < 1e-6, "DC(1Hz)→R"
f1 = 1 / (2 * np.pi * R * Cpar)
f0 = 1 / (2 * np.pi * np.sqrt(Llead * Cpar))
assert abs(f1 - 126e6) < 10e6, f"f1={f1/1e6:.1f} MHz (底本约120)"
assert abs(f0 - 1.227e9) < 0.05e9, f"f0={f0/1e9:.3f} GHz"
phi_lo = np.angle(z_resistor_circuit(2 * np.pi * 1e6), deg=True)
phi_hi = np.angle(z_resistor_circuit(2 * np.pi * 20e9), deg=True)
assert abs(phi_lo) < 5, "低频相移≈0°"
assert phi_hi > 80, "高频相移→+90°（感性）"
print(f"[3] 电阻模型: 电路法≡式(5.13); f1={f1/1e6:.1f} MHz (底本~120), f0={f0/1e9:.2f} GHz; "
      f"低/高频相移 {phi_lo:+.1f}°/{phi_hi:+.1f}°  PASS")

# ---------- [4] 电容模型 + 习题 5.6 ----------
def srf(L, C):
    return 1.0 / (2 * np.pi * np.sqrt(L * C))
assert abs(srf(Llead, 470e-12) / 1e6 - 62.0) < 0.5, "470pF SRF≈62 MHz"
assert abs(srf(Llead, 0.1e-6) / 1e6 - 4.25) < 0.05, "0.1µF SRF≈4.25 MHz"
# 习题 5.6：1 kΩ 负载分流 90%，100 MHz → Z_CAP ≤ 111 Ω → C ≥ 14.3 pF
Zload, frac, f_div = 1000.0, 0.9, 100e6
z_cap_req = Zload * (1 - frac) / frac
c_req = 1 / (2 * np.pi * f_div * z_cap_req)
assert abs(z_cap_req - 111.1) < 0.2, f"Z_CAP={z_cap_req:.1f}Ω (底本 111)"
assert abs(c_req * 1e12 - 14.3) < 0.2, f"C={c_req*1e12:.1f} pF (底本 14.3)"
# 大电容在 100 MHz 反而更高阻抗（已过 SRF 变感性）
def z_cap(f, C, Rs=0.1, L=Llead):
    w = 2 * np.pi * f
    return abs(Rs + 1j * w * L + 1 / (1j * w * C))
z100 = z_cap(100e6, 100e-12)
z10000 = z_cap(100e6, 10000e-12)
assert z10000 > z100, "10000pF 在100MHz阻抗应高于100pF（感性区）"
print(f"[4] SRF: 470pF→{srf(Llead,470e-12)/1e6:.1f} MHz, 0.1µF→{srf(Llead,0.1e-6)/1e6:.2f} MHz; "
      f"习题5.6: Z_CAP={z_cap_req:.1f}Ω→C={c_req*1e12:.1f}pF; "
      f"@100MHz: 100pF={z100:.1f}Ω vs 10000pF={z10000:.1f}Ω（大电容反而更高）  PASS")

# ---------- [5] 电感模型（5.22）----------
# 底本印作"1.2 mH, SRF≈110 MHz, C_par≈1.7 pF"——三者不自洽：
# 1.2mH+1.7pF 只得 3.5 MHz；且 1.7 fF 级寄生电容物理上不成立。
# 取 SRF=110 MHz 与 C_par=1.7 pF 为实测事实 → L=1/((2πf0)²C)=1.23 µH，
# 底本"10 mH→40 MHz"比例在 µH 口径下同样自洽（√(1.2/10)·110=38.6≈40）。
L1, Cpar_L, Rpar = 1.2e-6, 1.7e-12, 5.0
def z_inductor(w, L=L1, C=Cpar_L, Rp=Rpar):
    return Rp * (1 + 1j * w * L / Rp) / (1 - w**2 * L * C + 1j * w * Rp * C)
f0_L = 1 / (2 * np.pi * np.sqrt(L1 * Cpar_L))
assert abs(f0_L / 1e6 - 110) < 8, f"1.2µH+1.7pF SRF={f0_L/1e6:.1f} MHz (底本约110)"
fsweep = np.logspace(4, 9.3, 2000)
zmag = np.abs(z_inductor(2 * np.pi * fsweep))
f_peak = fsweep[np.argmax(zmag)]
assert abs(f_peak - f0_L) / f0_L < 0.05, "阻抗峰位置=SRF"
assert zmag.max() > Rpar * 10, "谐振峰远高于低频阻值"
print(f"[5] 电感模型: 1.2µH SRF={f0_L/1e6:.1f} MHz (底本~110), 阻抗峰 {zmag.max()/1e3:.1f} kΩ @{f_peak/1e6:.1f} MHz  PASS")

# ---------- [6] 共模扼流圈 ----------
I1, I2 = 2.0 + 0.001j, -2.0 + 0.003j  # 差模2A + 小共模
Ic = 0.5 * (I1 + I2)
Id = 0.5 * (I1 - I2)
assert abs((Ic + Id) - I1) < 1e-12 and abs((Ic - Id) - I2) < 1e-12, "CM/DM 分解可逆"
Lw, Mw, w = 10e-6, 9.8e-6, 2 * np.pi * 30e6
Zcm = 1j * w * (Lw + Mw)
Zdm = 1j * w * (Lw - Mw)
assert abs(abs(Zcm / Zdm) - (Lw + Mw) / (Lw - Mw)) < 1e-9, "Z_CM/Z_DM=(L+M)/(L−M)"
Zdm_ideal = 1j * w * (Lw - Lw)
assert Zdm_ideal == 0, "L=M 时差模零阻抗"
print(f"[6] 共模扼流圈: |I_CM|={abs(Ic)*1e3:.1f} mA vs |I_DM|={abs(Id):.2f} A; "
      f"30MHz 阻抗比 |Z_CM|/|Z_DM|={(Lw+Mw)/(Lw-Mw):.0f}:1; L=M → Z_DM=0  PASS")

# ---------- [7] 磁珠复磁导率 ----------
K = 2.5e-4  # 几何因子：取使 |Z| 在 100 MHz 为数十欧（典型磁珠量级）
mu_p, mu_pp = 400.0, 300.0  # μ′、μ″
w7 = 2 * np.pi * 100e6
Z_bead = 1j * w7 * mu0 * (mu_p - 1j * mu_pp) * K
R_eff = w7 * mu0 * mu_pp * K
L_eff = mu0 * mu_p * K
assert abs(Z_bead.real - R_eff) < 1e-15, "Re(Z)=ωμ₀μ″K（损耗电阻）"
assert abs(Z_bead.imag - w7 * L_eff) < 1e-12, "Im(Z)=ωμ₀μ′K（电感）"
print(f"[7] 磁珠: Z({R_eff:.1f} + j{w7*L_eff:.1f}) Ω @100MHz, μ″={mu_pp} 贡献损耗电阻  PASS")

# ================= 图 1：电阻器阻抗（底本实测拟合参数） =================
f = np.logspace(6, 10.3, 3000)
wA = 2 * np.pi * f
Zc = z_resistor_circuit(wA)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7), dpi=140, sharex=True)
ax1.semilogx(f / 1e6, 20 * np.log10(np.abs(Zc)), color="#1f77b4", lw=1.8)
ax1.axvline(f1 / 1e6, color="#ff7f0e", ls="--", lw=1)
ax1.axvline(f0 / 1e9 * 1e3, color="#d62728", ls="--", lw=1)
ax1.annotate(f"f₁={f1/1e6:.0f} MHz\nC_par 短路 R", (f1 / 1e6, 55), fontsize=9,
             xytext=(f1 / 1e6 * 0.28, 42), arrowprops=dict(arrowstyle="->", lw=0.8))
ax1.annotate(f"f₀={f0/1e9:.2f} GHz\n并联谐振", (f0 / 1e6, 68), fontsize=9,
             xytext=(f0 / 1e6 * 0.3, 72), arrowprops=dict(arrowstyle="->", lw=0.8))
ax1.axhline(20 * np.log10(R), color="k", ls=":", lw=0.8, alpha=0.6)
ax1.text(1.2, 20 * np.log10(R) + 2, "20log₁₀R", fontsize=8)
ax1.set_ylabel("|Z| (dBΩ)")
ax1.set_title("1.05 kΩ 电阻的高频阻抗（R=1.05kΩ、C_par=1.2pF、L_lead=14nH，Paul ch5 实测拟合）")
ax1.grid(alpha=0.3, which="both")
ax2.semilogx(f / 1e6, np.angle(Zc, deg=True), color="#2ca02c", lw=1.8)
ax2.axhline(-90, color="gray", ls=":", lw=0.7)
ax2.axhline(90, color="gray", ls=":", lw=0.7)
ax2.set_ylabel("相位 (°)")
ax2.set_xlabel("频率 (MHz)")
ax2.set_ylim(-100, 100)
ax2.grid(alpha=0.3, which="both")
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch05_resistor.png", dpi=140)
fig.savefig(f"{OUT}/em_paul_ch05_resistor.svg")
plt.close(fig)

# ================= 图 2：电容 SRF —— 加大容值适得其反 =================
f2 = np.logspace(5, 9, 2000)
fig, ax = plt.subplots(figsize=(9, 5.4), dpi=140)
caps = [(100e-12, 0.1, "#1f77b4", "C=100 pF"),
        (470e-12, 0.1, "#2ca02c", "C=470 pF"),
        (0.1e-6, 0.5, "#d62728", "C=0.1 µF")]
for C, Rs, col, lab in caps:
    z = np.abs(Rs + 1j * 2 * np.pi * f2 * Llead + 1 / (1j * 2 * np.pi * f2 * C))
    ax.loglog(f2 / 1e6, z, color=col, lw=1.8,
              label=f"{lab}，SRF≈{srf(Llead, C)/1e6:.1f} MHz")
ax.axvline(100.0, color="k", ls=":", lw=1)
ax.text(104, 0.7, "100 MHz", fontsize=9)
ax.annotate("大电容过 SRF 后变感性，\n100 MHz 处阻抗反而更高", (55, 13), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.8), xytext=(1.5, 30))
ax.set_xlabel("频率 (MHz)")
ax.set_ylabel("|Z| (Ω)")
ax.set_title("去耦电容的自谐振：L_lead=14 nH 下，加大容值把 SRF 推向低频（Paul ch5 §5.5）")
ax.grid(alpha=0.3, which="both")
ax.legend(fontsize=9, loc="upper right")
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch05_cap_srf.png", dpi=140)
fig.savefig(f"{OUT}/em_paul_ch05_cap_srf.svg")
plt.close(fig)

# ================= 图 3：电感自谐振（1.2 µH，C_par=1.7 pF） =================
f3 = np.logspace(3, 9, 2000)
zL = np.abs(z_inductor(2 * np.pi * f3))
phiL = np.angle(z_inductor(2 * np.pi * f3), deg=True)
fig, (axa, axb) = plt.subplots(2, 1, figsize=(9, 7), dpi=140, sharex=True)
axa.loglog(f3 / 1e6, zL, color="#d62728", lw=1.8)
axa.axvline(f0_L / 1e6, color="k", ls="--", lw=1)
axa.annotate(f"SRF≈{f0_L/1e6:.0f} MHz（底本实测~110）\n之上呈容性", (f0_L / 1e6 * 1.05, zmag.max() * 0.7),
             fontsize=9)
axa.set_ylabel("|Z| (Ω)")
axa.set_title("1.2 µH 电感的自谐振：C_par=1.7 pF（Paul ch5 §5.6 实测；底本 mH 系讹误，见笔记勘误）")
axa.grid(alpha=0.3, which="both")
axb.semilogx(f3 / 1e6, phiL, color="#1f77b4", lw=1.8)
axb.axvline(f0_L / 1e6, color="k", ls="--", lw=1)
axb.set_ylabel("相位 (°)")
axb.set_xlabel("频率 (MHz)")
axb.set_ylim(-100, 100)
axb.grid(alpha=0.3, which="both")
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch05_inductor.png", dpi=140)
fig.savefig(f"{OUT}/em_paul_ch05_inductor.svg")
plt.close(fig)

print(f"ALL CHECKS PASSED · figures -> {OUT}")

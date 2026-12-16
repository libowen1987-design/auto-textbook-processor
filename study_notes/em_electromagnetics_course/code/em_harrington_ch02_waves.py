#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harrington《Time-Harmonic Electromagnetic Fields》ch2 波动学引论 —— 判决与勘误数值验证
底本: study_notes/harrington 双语全本 ch2 段（§2-1～§2-11；§2-8 缺失已标注）
口径: ε0 = 8.854e-12 F/m（底本舍入值，与 ch1 一致），μ0 = 4πe-7 H/m
判决 4 项 + 勘误 4 处数值证据，另产 3 张配图。
"""
import math
import cmath

import numpy as np
from scipy.integrate import quad
from scipy.special import sici

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------- 常数（底本口径） ----------------
EPS0 = 8.854e-12
MU0 = 4.0e-7 * math.pi
C_BK = 1.0 / math.sqrt(EPS0 * MU0)      # 2.99792e8 m/s
ETA0 = math.sqrt(MU0 / EPS0)             # 376.734 Ω
print(f"[口径] c = {C_BK:.5e} m/s, eta0 = {ETA0:.3f} Ω")

import os
FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")


def save(fig, name):
    fig.savefig(os.path.join(FIGDIR, name + ".svg"))
    fig.savefig(os.path.join(FIGDIR, name + ".png"), dpi=150)
    plt.close(fig)
    print("  saved", name)


# 中文字体：沙箱内用 DejaVu + 英文标注（与 ch1 图一致的做法）
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

# ============================================================
# 判决 1：§2-4 有耗介质 α/β 闭式 == 直接复数开方 γ = √(jωμ(σ+jωε))
# ============================================================
def gamma_exact(f, sigma, epsr, mur=1.0):
    w = 2.0 * math.pi * f
    return cmath.sqrt(1j * w * MU0 * mur * (sigma + 1j * w * epsr * EPS0))


def alpha_beta_closed(f, sigma, epsr, mur=1.0):
    """底本 §2-4 的闭式 α、β"""
    w = 2.0 * math.pi * f
    t = sigma / (w * epsr * EPS0)
    a = w * math.sqrt(MU0 * mur * epsr * EPS0 / 2.0 * (math.sqrt(1.0 + t * t) - 1.0))
    b = w * math.sqrt(MU0 * mur * epsr * EPS0 / 2.0 * (math.sqrt(1.0 + t * t) + 1.0))
    return a, b


cases = [
    ("vacuum@1GHz", 1e9, 0.0, 1.0),
    ("FR4@1GHz(σ=ωε·0.02)", 1e9, 2 * math.pi * 1e9 * 4.4 * EPS0 * 0.02, 4.4),
    ("seawater@1GHz", 1e9, 4.0, 81.0),
    ("copper@1GHz", 1e9, 5.8e7, 1.0),
    ("copper@50Hz", 50.0, 5.8e7, 1.0),
    ("soil@1MHz(σ=0.01,εr=10)", 1e6, 0.01, 10.0),
]
for name, f, sig, er in cases:
    g = gamma_exact(f, sig, er)
    a, b = alpha_beta_closed(f, sig, er)
    rel_a = abs(a - g.real) / abs(g.real) if g.real else 0.0
    rel_b = abs(b - g.imag) / abs(g.imag) if g.imag else 0.0
    assert rel_a < 1e-12 and rel_b < 1e-12, (name, rel_a, rel_b)
    print(f"[判1] {name}: α={g.real:.6g} Np/m, β={g.imag:.6g} rad/m, 闭式相对差 {max(rel_a, rel_b):.2e}")

# 低耗近似误差界（FR-4, tanδ=0.02）：α≈ω√(με)·tanδ/2
f1, er1, td = 1e9, 4.4, 0.02
w1 = 2 * math.pi * f1
sig1 = td * w1 * er1 * EPS0
a_exact = gamma_exact(f1, sig1, er1).real
a_appr = w1 * math.sqrt(MU0 * er1 * EPS0) * td / 2.0
rel = abs(a_appr - a_exact) / a_exact
assert rel < td * td / 4.0, rel
print(f"[判1] 低耗近似: α_exact={a_exact:.4f}, α_appr={a_appr:.4f}, 相对误差={rel:.3e} < tan²δ/4={td*td/4:.3e}")

# 良导体近似：copper@1GHz，γ ≈ (1+j)√(ωμσ/2)
g_cu = gamma_exact(1e9, 5.8e7, 1.0)
g_good = (1 + 1j) * math.sqrt(math.pi * 1e9 * MU0 * 5.8e7)
rel_cu = abs(g_cu - g_good) / abs(g_good)
assert rel_cu < 1e-9, rel_cu
print(f"[判1] 良导体近似: γ_exact={g_cu.real:.6g}+j{g_cu.imag:.6g}, 相对差={rel_cu:.2e}（δ={1.0/g_cu.real*1e6:.2f} µm）")

# ============================================================
# 判决 2：反射/透射功率守恒 + 四分之一波长匹配（用底本 §2-6 自身公式）
# ============================================================
f0 = 1e9
w0 = 2 * math.pi * f0
eta_air = ETA0
sigma_cu = 5.8e7
eta_cu = cmath.sqrt(1j * w0 * MU0 / sigma_cu)          # 铜在 1 GHz 的本征阻抗
Gamma = (eta_cu - eta_air) / (eta_cu + eta_air)
T = 2 * eta_cu / (eta_cu + eta_air)
assert abs(T - (1 + Gamma)) < 1e-12                     # 底本 (2-45) 自洽
# 功率守恒：1-|Γ|² == 透射功率密度/入射功率密度 = |T|²·Re(1/η₂*)·η₁
lhs = 1.0 - abs(Gamma) ** 2
rhs = abs(T) ** 2 * (1.0 / eta_cu.conjugate()).real * eta_air
assert abs(lhs - rhs) < 1e-10, (lhs, rhs)
print(f"[判2] air→Cu@1GHz: |Γ|={abs(Gamma):.8f}, 反射功率={abs(Gamma)**2:.6f}, "
      f"守恒残差={abs(lhs-rhs):.2e}")
print(f"      η_Cu = {eta_cu.real:.4f}+j{eta_cu.imag:.4f} Ω (=(1+j){eta_cu.real:.4f})")

# 四分之一波长匹配：η_m = √(η₁η₂)，厚度 λ_m/4 → Γ_in ≈ 0（用 §2-6 输入阻抗公式）
# 匹配层取无耗介质 μr=1，由 η=η0/√εr 定 εr=(η0/η_m)²，β=ω√(μ0ε0εr)
eta_m = cmath.sqrt(eta_air * eta_cu)
epsr_m = (ETA0 / eta_m) ** 2            # 复 εr（此处 η_m 为复数，层略有耗亦不影响结论）
beta_m = w0 * cmath.sqrt(MU0 * EPS0 * epsr_m)
Gamma_L = (eta_cu - eta_m) / (eta_cu + eta_m)
l_qw = (math.pi / 2.0) / beta_m
Zin = eta_m * (1 + Gamma_L * cmath.exp(-2j * beta_m * l_qw)) / (1 - Gamma_L * cmath.exp(-2j * beta_m * l_qw))
Gamma_in = (Zin - eta_air) / (Zin + eta_air)
assert abs(Gamma_in) < 1e-9, Gamma_in
print(f"[判2] 四分之一波长匹配: η_m={eta_m:.3f} Ω, l=λ/4={l_qw*1e3:.3f} mm, |Γ_in|={abs(Gamma_in):.2e} ≈ 0")

# ============================================================
# 判决 3：Fresnel 反射与布鲁斯特角（air→FR-4, εr=4.4 无耗）
# ============================================================
er2 = 4.4
eta2 = ETA0 / math.sqrt(er2)


def fresnel(theta_i):
    st = math.sin(theta_i)
    ct = math.cos(theta_i)
    sin_t = st / math.sqrt(er2)
    cos_t = math.sqrt(1.0 - sin_t ** 2)
    G_perp = (eta2 * ct - ETA0 * cos_t) / (eta2 * ct + ETA0 * cos_t)
    G_par = (eta2 * cos_t - ETA0 * ct) / (eta2 * cos_t + ETA0 * ct)
    return G_perp, G_par


theta_B = math.atan(math.sqrt(er2))
_, Gpar_B = fresnel(theta_B)
assert abs(Gpar_B) < 1e-12, Gpar_B
Gn_perp, Gn_par = fresnel(0.0)
Gn_exact = (eta2 - ETA0) / (eta2 + ETA0)
assert abs(Gn_perp - Gn_exact) < 1e-12 and abs(Gn_par - Gn_exact) < 1e-12
assert abs(fresnel(math.pi / 2 - 1e-9)[0] + 1.0) < 1e-6
print(f"[判3] 布鲁斯特角 θ_B = {math.degrees(theta_B):.2f}°, Γ∥(θ_B) = {abs(Gpar_B):.2e} ≈ 0")
print(f"      法向 Γ = {Gn_exact:.4f} → 单界面反射功率 {Gn_exact**2*100:.2f}%（air→FR-4）")

# ============================================================
# 判决 4：WR-90 波导（a=22.86mm, b=10.16mm）+ vp·vg = c²
# ============================================================
a_wg, b_wg = 0.02286, 0.01016
fc10 = C_BK / (2 * a_wg)
fc20 = C_BK / a_wg
fc01 = C_BK / (2 * b_wg)
assert abs(fc10 / 1e9 - 6.557) < 0.001, fc10
assert abs(fc20 / 1e9 - 13.114) < 0.002, fc20
f_op = 10e9
ratio = fc10 / f_op
lam_g = (C_BK / f_op) / math.sqrt(1 - ratio ** 2)
eta_TE = ETA0 / math.sqrt(1 - ratio ** 2)
vp = C_BK / math.sqrt(1 - ratio ** 2)
vg = C_BK * math.sqrt(1 - ratio ** 2)
assert abs(vp * vg - C_BK ** 2) / C_BK ** 2 < 1e-12
print(f"[判4] WR-90: fc(TE10)={fc10/1e9:.3f} GHz, fc(TE20)={fc20/1e9:.3f} GHz, fc(TE01)={fc01/1e9:.3f} GHz")
print(f"      @10GHz: λ_g={lam_g*1e3:.2f} mm, η_TE={eta_TE:.1f} Ω, vp·vg/c²={vp*vg/C_BK**2:.12f}")

# ============================================================
# 判决 5（原判决4扩展）：正弦电流偶极子辐射电阻数值积分
#   R_rad = η0/(2π) ∫ [cos(kl·cosθ)-cos(kl)]²/sinθ dθ（以波腹电流为参考）
# ============================================================
def dipole_rrad(kl):
    def integrand(th):
        if th < 1e-12:
            return 0.0
        f = (math.cos(kl * math.cos(th)) - math.cos(kl)) / math.sin(th)
        return f * f * math.sin(th)
    val, _ = quad(integrand, 0.0, math.pi, limit=200)
    return ETA0 / (2 * math.pi) * val


R_half = dipole_rrad(math.pi / 2)
R_full = dipole_rrad(math.pi)
assert abs(R_half - 73.13) < 0.5, R_half
assert 190.0 < R_full < 210.0, R_full
print(f"[判5] 半波振子 R_rad = {R_half:.2f} Ω (标准 73.13)；全波振子 R_rad = {R_full:.1f} Ω（底本写 90 Ω → 勘误③）")

# 方向性：赫兹偶极子 D=1.5；半波偶极子 D≈1.64（数值）
def directivity(kl):
    def integrand(th):
        if th < 1e-12:
            return 0.0
        f = (math.cos(kl * math.cos(th)) - math.cos(kl)) / math.sin(th)
        return f * f * math.sin(th)
    val, _ = quad(integrand, 0.0, math.pi, limit=200)
    ths = np.linspace(1e-3, math.pi - 1e-3, 20001)
    fv = (np.cos(kl * np.cos(ths)) - math.cos(kl)) / np.sin(ths)
    Fmax2 = float(np.max(fv ** 2))
    return 2.0 * Fmax2 / val


D_hertz = directivity(1e-3)   # kl→0 即赫兹偶极子（sinθ 方向图）
D_half = directivity(math.pi / 2)
assert abs(D_hertz - 1.5) < 1e-3, D_hertz
assert abs(D_half - 1.64) < 0.01, D_half
print(f"[判5] 方向性: 赫兹 D={D_hertz:.4f} (=1.5), 半波 D={D_half:.3f} (≈1.64)")

# ============================================================
# 勘误①：§2-9 远场公式缺 k、4π→2π —— 底本/标准之比 = 2/k（量纲为米，本身即错）
# ============================================================
k1 = w0 / C_BK
E_base_coef = ETA0 / (2 * math.pi)          # 底本: jη I0 l e^{-jkr} sinθ / (2π r)
E_std_coef = ETA0 * k1 / (4 * math.pi)      # 标准: jη k I0 l e^{-jkr} sinθ / (4π r)
ratio_e = E_base_coef / E_std_coef
assert abs(ratio_e - 2.0 / k1) < 1e-12
# 量纲检查：底本系数单位 = Ω·(无1/m因子) → V（应为 V/m）
print(f"[勘①] 底本/标准场强系数 = {ratio_e:.6f}（米！= 2/k，k={k1:.2f} rad/m）→ 缺波数 k，量纲 V 而非 V/m")

# ============================================================
# 勘误②：§2-9 R_rad = (2π/3)(Il/λ)² 应为 (2πη0/3)(l/λ)²
# ============================================================
lam1 = C_BK / f0
ll = lam1 / 10.0
R_base_txt = (2 * math.pi / 3.0) * (1.0 * ll / lam1) ** 2      # 底本（I=1A 代入）
R_correct = (2 * math.pi * ETA0 / 3.0) * (ll / lam1) ** 2      # 即 80π²(l/λ)²（80π² 需 η0=120π 精确值）
R_80pi2 = 80 * math.pi ** 2 * (ll / lam1) ** 2
assert abs(R_correct - R_80pi2) / R_80pi2 < 1e-3               # 底本舍入口径差 0.065%
assert abs(R_base_txt / R_correct - 1.0 / ETA0) < 1e-12
# 与底本自身场强（缺k版）积分对比：R = (4η0/3π)·l²（与频率无关，量纲混乱）
R_from_base_field = 4 * ETA0 / (3 * math.pi) * ll ** 2
print(f"[勘②] l=λ/10: 底本式={(2*math.pi/3):.4f}(Il/λ)²→{R_base_txt:.4f}，"
      f"正确值=80π²(l/λ)²={R_correct:.4f} Ω，差 η0 倍")
print(f"      用底本自己的(缺k)场积分 → R={(4*ETA0/(3*math.pi)):.2f}·l² = {R_from_base_field:.4f}（∝l²、无频率依赖，自相矛盾）")

# ============================================================
# 勘误③：§2-10 全波振子 "R≈90 Ω"（数值积分 ≈ 199 Ω，上面判5已证）
# ============================================================
assert R_full > 150.0
print(f"[勘③] 全波振子：底本 90 Ω，数值积分 {R_full:.1f} Ω（以波腹电流为参考的辐射电阻）")

# ============================================================
# 勘误④：§2-7 TE_mn 的 h_z 写成正弦 → 违反导体壁 Neumann 边界 ∂hz/∂n=0
# ============================================================
# TE 边界条件：壁面 ∂h_z/∂n = 0。正弦形式 ∂/∂x|_{x=0} = H0(mπ/a)cos(0)sin(nπy/b) ≠ 0
y_mid = b_wg / 2.0
dh_base = (1 * math.pi / a_wg) * math.cos(0.0) * math.sin(1 * math.pi * y_mid / b_wg)   # m=n=1 底本式在 x=0
dh_cos = -(1 * math.pi / a_wg) * math.sin(0.0) * math.cos(1 * math.pi * y_mid / b_wg)    # 余弦正确式
assert abs(dh_base) > 0.9 * (math.pi / a_wg)   # 明显非零
assert abs(dh_cos) < 1e-15
# 内部矛盾：正弦形式下 TE10（n=0 或 m 含 0）恒为 0 → 主模不存在，与同节"主模 TE10"自述矛盾
h_te10_sine = math.sin(1 * math.pi * a_wg / 2 / a_wg) * math.sin(0.0)  # sin(mπx/a)sin(nπy/b), n=0
assert abs(h_te10_sine) < 1e-15
print(f"[勘④] TE 正弦 h_z: ∂hz/∂x|wall = {dh_base:.1f} ≠ 0（违反 Neumann）；余弦式 = {dh_cos:.2e} ✓")
print("      且正弦式使 TE10 恒为零，与同节主模 TE10 自述矛盾")

# ============================================================
# 图 1：α/β 随 σ/ωε 的介质→导体全谱图（εr=1 归一到真空波数 k0）
# ============================================================
t = np.logspace(-6, 10, 800)
a_norm = np.sqrt((np.sqrt(1 + t**2) - 1) / 2.0)
b_norm = np.sqrt((np.sqrt(1 + t**2) + 1) / 2.0)
cond_asym = np.sqrt(t / 2.0)

fig, ax = plt.subplots(figsize=(9, 5.4))
ax.loglog(t, a_norm, color="#C6000B", lw=2.2, label=r"attenuation $\alpha/k_0$")
ax.loglog(t, b_norm, color="#2B579A", lw=2.2, label=r"phase $\beta/k_0$")
ax.loglog(t[t > 100], cond_asym[t > 100], color="#888888", lw=1.2, ls="--",
          label=r"good-conductor asymptote $\sqrt{\sigma/(2\omega\epsilon)}$")
ax.axvline(1.0, color="#444444", lw=1.0, ls=":")
ax.annotate(r"crossover $\sigma/\omega\epsilon = 1$", xy=(1.0, 2e-7), xytext=(6.0, 6e-6),
            fontsize=10, color="#444444",
            arrowprops=dict(arrowstyle="->", color="#444444"))
# 材料标注（@1GHz，点在 α 曲线上）：FR-4 t=0.02 → α/k0=0.01；海水 t=0.887 → 0.41；铜 t=1.04e9 → 2.28e4
marks = [
    (0.02, 0.01, "FR-4: tan δ=0.02", (4.0, 0.04)),
    (0.887, 0.410, "seawater: σ/ωε=0.89", (0.03, 3.0)),
    (1.0426e9, math.sqrt(1.0426e9 / 2.0), "Cu: σ/ωε=1.04e9", (6e7, 1.2e5)),
]
for tx, yy, lab, off in marks:
    ax.plot([tx], [yy], "o", color="#C6000B", ms=5)
    ax.annotate(lab, xy=(tx, yy), xytext=off, fontsize=9, color="#333333",
                arrowprops=dict(arrowstyle="-", color="#999999", lw=0.8))
ax.set_xlabel(r"$\sigma/(\omega\epsilon)$  (loss tangent, incl. conduction)", fontsize=11)
ax.set_ylabel(r"normalized constants  $(\alpha,\,\beta)/k_0$,  $k_0=\omega\sqrt{\mu_0\epsilon_0}$", fontsize=11)
ax.set_title("Harrington ch2 §2-4: dielectric → conductor transition (exact formulas)", fontsize=12)
ax.set_ylim(1e-8, 1e6)
ax.grid(alpha=0.3, which="both")
ax.legend(fontsize=10, loc="lower right")
save(fig, "em_harrington_ch02_alpha_beta_map")

# ============================================================
# 图 2：Fresnel 反射 + 布鲁斯特角（air→FR-4）｜PEC 前驻波
# ============================================================
thetas = np.linspace(0, math.pi / 2 - 1e-6, 500)
Gp = np.array([abs(fresnel(x)[0]) for x in thetas])
Gq = np.array([abs(fresnel(x)[1]) for x in thetas])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))
ax1.plot(np.degrees(thetas), Gp, color="#2B579A", lw=2.2, label="|Γ|, E normal to incidence plane")
ax1.plot(np.degrees(thetas), Gq, color="#C6000B", lw=2.2, label="|Γ|, E parallel to incidence plane")
ax1.axvline(math.degrees(theta_B), color="#C6000B", ls=":", lw=1.2)
ax1.annotate(f"Brewster\nθ_B={math.degrees(theta_B):.1f}°",
             xy=(math.degrees(theta_B), 0.02), xytext=(math.degrees(theta_B) - 32, 0.30),
             fontsize=9.5, color="#C6000B",
             arrowprops=dict(arrowstyle="->", color="#C6000B"))
ax1.annotate(f"normal: |Γ|={abs(Gn_exact):.3f}\n(R={Gn_exact**2*100:.1f}% power)",
             xy=(0.0, abs(Gn_exact)), xytext=(10, 0.55), fontsize=9, color="#333333")
ax1.set_xlabel("incidence angle θᵢ (deg)", fontsize=10)
ax1.set_ylabel("|Γ|", fontsize=10)
ax1.set_title("air → FR-4 (εr=4.4): Fresnel reflection", fontsize=11)
ax1.grid(alpha=0.3)
ax1.legend(fontsize=9)

# PEC 前驻波 @1GHz
lam0 = C_BK / f0
z = np.linspace(0, 2 * lam0, 600)
Esw = 2 * abs(np.sin(2 * math.pi * z / lam0))       # |1 - e^{j2βz}| = 2|sin βz|, β=2π/λ0
ax2.plot(z * 100, Esw, color="#2B579A", lw=2.2)
ax2.axhline(2.0, color="#888888", ls="--", lw=1)
ax2.annotate(r"$|E|=2|E_i|\sin\beta z$", xy=(lam0 * 0.75 * 100, 1.9), fontsize=10, color="#333333")
ax2.annotate("E=0 (PEC wall)", xy=(0, 0), xytext=(8, 0.45), fontsize=9, color="#C6000B")
ax2.annotate("first max at λ/4", xy=(lam0 / 4 * 100, 2.0), xytext=(lam0 / 4 * 100 + 4, 1.2),
             fontsize=9, color="#333333",
             arrowprops=dict(arrowstyle="->", color="#333333"))
ax2.set_xlabel("distance from PEC wall z (cm)", fontsize=10)
ax2.set_ylabel(r"$|E|/|E_i|$", fontsize=10)
ax2.set_title("standing wave in front of PEC @ 1 GHz (λ=30.0 cm)", fontsize=11)
ax2.grid(alpha=0.3)
fig.tight_layout()
save(fig, "em_harrington_ch02_reflection_brewster")

# ============================================================
# 图 3：偶极子辐射电阻 vs l/λ（数值积分）—— 反驳底本 90 Ω
# ============================================================
kls = np.linspace(0.05, 1.0, 48) * math.pi
Rr = np.array([dipole_rrad(x) for x in kls])
x_lam = kls / math.pi

fig, ax = plt.subplots(figsize=(9, 5.2))
ax.plot(x_lam, Rr, color="#2B579A", lw=2.4, label="numerical ∫ far-field (sinusoidal current)")
x_h = np.linspace(0.05, 0.3, 60)
ax.plot(x_h, 80 * math.pi**2 * x_h**2, color="#888888", ls="--", lw=1.4,
        label=r"Hertzian limit $80\pi^2(l/\lambda)^2$")
ax.plot([0.5], [R_half], "o", color="#2B579A", ms=7)
ax.annotate(f"half-wave: {R_half:.1f} Ω\n(book: 73 Ω ✓)", xy=(0.5, R_half),
            xytext=(0.52, 120), fontsize=9.5, color="#2B579A",
            arrowprops=dict(arrowstyle="->", color="#2B579A"))
ax.plot([1.0], [R_full], "o", color="#C6000B", ms=7)
ax.annotate(f"full-wave: {R_full:.0f} Ω\n(base text claims 90 Ω — erratum)",
            xy=(1.0, R_full), xytext=(0.68, 235), fontsize=9.5, color="#C6000B",
            arrowprops=dict(arrowstyle="->", color="#C6000B"))
ax.set_xlabel(r"dipole half-length  $l/\lambda$", fontsize=11)
ax.set_ylabel(r"$R_{rad}$ (Ω, referred to current maximum)", fontsize=11)
ax.set_title("Harrington ch2 §2-10 check: dipole radiation resistance", fontsize=12)
ax.set_ylim(0, 280)
ax.grid(alpha=0.3)
ax.legend(fontsize=9.5, loc="upper left")
save(fig, "em_harrington_ch02_dipole_rrad")

print("\nALL ASSERTIONS PASSED —— 判决 5 组 + 勘误 4 处数值证据全部成立")

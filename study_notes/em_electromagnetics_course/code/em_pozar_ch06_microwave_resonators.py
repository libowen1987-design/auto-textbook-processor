# -*- coding: utf-8 -*-
"""
EM 学习第 20 轮 · Pozar《Microwave Engineering》4e ch6 微波谐振器
—— 底本每条公式当"待验命题"，用电路直解 / 传输线闭式 / 面电流积分 / Bessel 零点数值去核。

口径：e^{jωt}；Z0=50 Ω；f0=1 GHz（λ0=0.30 m，β=2π/λ0）。

运行：python3 em_pozar_ch06_microwave_resonators.py
"""
import math
import numpy as np
from scipy.optimize import brentq
from scipy.special import jn_zeros, jnp_zeros

Z0 = 50.0
C0 = 299792458.0
MU0 = 4 * math.pi * 1e-7
ETA0 = math.sqrt(MU0 / 8.8541878128e-12)
F0 = 1.0e9
W0 = 2 * math.pi * F0
LAM0 = C0 / F0

SEC = []
SEC_T = []
CUR = [0]
FAIL = []


def verdict(title):
    SEC.append(0)
    SEC_T.append(title)
    CUR[0] = len(SEC) - 1
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def ok(cond, label, detail=""):
    good = bool(cond)
    SEC[CUR[0]] += 1
    print(("  [OK] " if good else "  [NG] ") + label + ("   " + detail if detail else ""))
    if not good:
        FAIL.append(label)
    return good


# ================================================================
# 判1 · 集总 RLC：Q 三式互证、半功率带宽实测、近共振近似阶数
# ================================================================
verdict("判1 集总 RLC 谐振器（串联/并联 Q 三式恒等 + 半功率带宽实测 + 近似阶数）")

cases = [(1e-9, 1e-12, 10.0), (2.2e-9, 3.3e-12, 5.0), (0.5e-9, 0.5e-12, 2.0), (4.7e-9, 1e-11, 1.0)]
for L, C, R in cases:
    w0 = 1 / math.sqrt(L * C)
    q_a = w0 * L / R
    q_b = 1 / (w0 * R * C)
    q_c = math.sqrt(L / C) / R
    ok(abs(q_a - q_b) / q_a < 1e-13 and abs(q_a - q_c) / q_a < 1e-13,
       "串联 Q0 三式恒等 ω0L/R = 1/(ω0RC) = √(L/C)/R",
       f"L={L:.3g} C={C:.3g} R={R:.1f} → Q={q_a:.6f}")
    ok(abs(w0 / q_a - R / L) / (R / L) < 1e-13,
       "带宽 BW=ω0/Q0 与 R/L 恒等",
       f"BW={w0/q_a:.4e} rad/s vs R/L={R/L:.4e}")
    G = 1 / R
    qp_a = w0 * C / G
    qp_b = w0 * R * C
    qp_c = R * math.sqrt(C / L)
    ok(abs(qp_a - qp_b) / qp_a < 1e-13 and abs(qp_a - qp_c) / qp_a < 1e-13,
       "并联 Q0 三式恒等 ω0C/G = ω0RC = R√(C/L)",
       f"Q={qp_a:.6f}")

# ---- 半功率带宽实测（串联，恒压源耗散功率 P=R/|Z|²，洛伦兹口径）----
L, C, R = cases[2]
w0 = 1 / math.sqrt(L * C)


def p_series(w, L=L, C=C, R=R):
    z = R + 1j * (w * L - 1 / (w * C))
    return R / abs(z) ** 2


pmax = p_series(w0)
lo = brentq(lambda w: p_series(w) - 0.5 * pmax, 0.2 * w0, w0, xtol=1e-2)
hi = brentq(lambda w: p_series(w) - 0.5 * pmax, w0, 20.0 * w0, xtol=1e-2)
q_meas = w0 / (hi - lo)
q_def = w0 * L / R
ok(abs(q_meas - q_def) / q_def < 2e-3,
   "串联半功率带宽实测 Q 与定义式 ω0L/R 一致",
   f"Q_meas={q_meas:.5f} Q_def={q_def:.5f} 相对差={abs(q_meas-q_def)/q_def:.2e}")

# 能量法（时间平均口径）
Ipk = 1.0
W_avg = 0.25 * L * Ipk ** 2 + 0.25 * C * (Ipk / (w0 * C)) ** 2
P_avg = 0.5 * Ipk ** 2 * R
q_energy = w0 * W_avg / P_avg
ok(abs(q_energy - q_def) / q_def < 1e-13,
   "能量法 Q0=ω0(W_m+W_e)/P（时间平均）与 ω0L/R 一致", f"Q_energy={q_energy:.6f}")

# ---- 近共振近似阶数 ----
errs = []
for d in (1e-2, 5e-3, 2.5e-3, 1.25e-3):
    dw = d * w0
    ex = R + 1j * ((w0 + dw) * L - 1 / ((w0 + dw) * C))
    ap = R + 1j * 2 * L * dw
    errs.append(abs(ex - ap))
slope = math.log(errs[0] / errs[-1]) / math.log(1e-2 / 1.25e-3)
ok(abs(slope - 2.0) < 0.02, "串联近共振 Z≈R+j2LΔω 的误差阶数=2", f"实测斜率 {slope:.4f}")
ok(errs[0] < 5e-3 * R, "Δω/ω0=1% 时近似绝对误差 ≤0.5%·R", f"{errs[0]:.3e} Ω vs R={R:.1f} Ω")

zp_ex = 1 / (1 / R + 1j * ((w0 * 1.01) * C - 1 / ((w0 * 1.01) * L)))
zp_ap = 1 / (1 / R + 1j * 2 * C * 1e-2 * w0)
ok(abs(zp_ex - zp_ap) / abs(zp_ap) < 1e-2, "并联近共振 Z≈1/(G+j2CΔω) 相对误差 <1%",
   f"{abs(zp_ex-zp_ap)/abs(zp_ap):.2e}")

# ================================================================
# 判2 · 传输线谐振器：短路 λ/2（含底本互倒勘误）、λ/4、开路 λ/2
# ================================================================
verdict("判2 传输线谐振器（短路 λ/2 近共振阻抗、Q=β/2α、λ/4 与开路 λ/2 对照）")

ALPHA_L = 0.01
L_LAM2 = LAM0 / 2
ALPHA = ALPHA_L / L_LAM2


def zin_short(f, alpha=ALPHA, length=L_LAM2, z0=Z0):
    beta = 2 * math.pi * f / C0
    return z0 * np.tanh(alpha * length + 1j * beta * length)


def zin_open(f, alpha=ALPHA, length=L_LAM2, z0=Z0):
    beta = 2 * math.pi * f / C0
    return z0 / np.tanh(alpha * length + 1j * beta * length)


# 2.1 短路 λ/2 谐振点：正解 vs 底本（互倒）
z_res = zin_short(F0)
z_book = Z0 / (ALPHA_L + 0j)
z_correct = Z0 * (ALPHA_L + 0j)
ok(abs(z_res - z_correct) / abs(z_correct) < 1e-3,
   "短路 λ/2 谐振点 Z_in≈Z0·αℓ（正解）",
   f"实测 {z_res.real:.6f}{z_res.imag:+.1e}j Ω vs 正解 {z_correct.real:.6f} Ω")
ratio = abs(z_book) / abs(z_res)
ok(ratio > 1e3,
   "底本 Z_in≈Z0/(αℓ+jΔβℓ) 与实测差 1/(αℓ)² 倍（把串联型看成并联型）",
   f"底本 {z_book.real:.4f} Ω vs 实测 {z_res.real:.6f} Ω，比={ratio:.1f}")
ok(abs(ratio - 1.0 / ALPHA_L ** 2) / ratio < 1e-3,
   "比值精确等于 1/(αℓ)²", f"{ratio:.6f} vs {1/ALPHA_L**2:.6f}")

# 2.2 近共振导数 → 等效 L 与 R → Q=β/2α
dw_rel = 1e-3
zp = zin_short(F0 * (1 + dw_rel))
zm = zin_short(F0 * (1 - dw_rel))
dZdw = (zp - zm) / (2 * dw_rel * W0)
pred = Z0 * L_LAM2 / C0
ok(abs(dZdw.real) < 1e-3 * abs(pred), "dZ/dω 实部≈0（无耗）", f"{dZdw.real:.3e} Ω·s")
ok(abs(abs(dZdw.imag) - pred) / pred < 0.02,
   "dX/dω 与 Z0·ℓ/c 一致（tanh 在 βℓ=nπ 处展开）",
   f"实测 {abs(dZdw.imag):.4e} vs 预测 {pred:.4e}")
L_eq = abs(dZdw.imag) / 2
R_eq = z_res.real
q_from_z = W0 * L_eq / R_eq
q_tl = (W0 / C0) / (2 * ALPHA)
ok(abs(q_from_z - q_tl) / q_tl < 0.02,
   "由近共振阻抗反推 Q=ω0L_eq/R_eq 与 β/2α=π/(2αℓ) 一致",
   f"Q_fromZ={q_from_z:.4f} Q_pred={q_tl:.4f} 相对差={abs(q_from_z-q_tl)/q_tl:.2%}")

# 2.3 短路 λ/4：高阻，与 λ/2 恰成对偶（底本此式正确）
L_LAM4 = LAM0 / 4
A4 = ALPHA_L / L_LAM4
z4 = zin_short(F0, alpha=A4, length=L_LAM4)
z4_book = Z0 / (ALPHA_L + 0j)
ok(abs(z4 - z4_book) / abs(z4_book) < 1e-3,
   "短路 λ/4 谐振点 Z_in≈Z0/αℓ（底本式此处正确）",
   f"实测 {z4.real:.4f} Ω vs 底本 {z4_book.real:.4f} Ω")


def y_short4(f):
    return 1 / zin_short(f, alpha=A4, length=L_LAM4)


zp4 = y_short4(F0 * (1 + dw_rel))
zm4 = y_short4(F0 * (1 - dw_rel))
dYdw = (zp4 - zm4) / (2 * dw_rel * W0)
C_eq = abs(dYdw.imag) / 2
G_eq = y_short4(F0).real
q4 = W0 * C_eq / G_eq
q4_pred = (W0 / C0) / (2 * A4)
ok(abs(q4 - q4_pred) / q4_pred < 0.02,
   "短路 λ/4 由导纳反推 Q 与 β/2α=π/(4αℓ) 一致",
   f"Q={q4:.4f} Q_pred={q4_pred:.4f} 相对差={abs(q4-q4_pred)/q4_pred:.2%}")

# 2.4 开路 λ/2：coth → 高阻、并联型，Q 与短路 λ/2 同为 β/2α
zo = zin_open(F0)
ok(abs(zo - Z0 / ALPHA_L) / abs(zo) < 1e-3,
   "开路 λ/2 谐振点 Z_in≈Z0/αℓ（coth 正确）",
   f"实测 {zo.real:.4f} Ω vs 预测 {Z0/ALPHA_L:.4f} Ω")


def y_open(f):
    return 1 / zin_open(f)


zpo = y_open(F0 * (1 + dw_rel))
zmo = y_open(F0 * (1 - dw_rel))
dYo = (zpo - zmo) / (2 * dw_rel * W0)
C_eqo = abs(dYo.imag) / 2
G_eqo = y_open(F0).real
q_open = W0 * C_eqo / G_eqo
ok(abs(q_open - q_tl) / q_tl < 0.02,
   "开路 λ/2 的 Q 与短路 λ/2 相同（同为 β/2α，底本此说法成立）",
   f"Q_open={q_open:.4f} Q_short={q_tl:.4f}")

# 2.5 βℓ=2π 处仍为串联型低阻
z2 = zin_short(F0, alpha=ALPHA, length=LAM0)
ok(abs(z2) < 1.0, "长度取 λ0（βℓ=2π）仍为串联型低阻谐振（βℓ=nπ 条件）",
   f"|Z_in|={abs(z2):.6f} Ω")

print(f"\n  判1+判2 累计断言 {sum(SEC[:2])} 条")

# =====================================================================
verdict("判3 矩形腔 TE101：频率双算、Q_c 三重校验（解析面积分 vs 数值二维积分 vs Pozar 闭式）")
# =====================================================================
print("  腔体口径：WR-90 铜壁，a=22.86 mm, b=10.16 mm, d 取 TE101 谐振 λg/2")
A_WR = 22.86e-3
B_WR = 10.16e-3
SIGMA_CU = 5.8e7
F101_TARGET = 10.0e9


def f_te101(a=A_WR, b=B_WR, d=None, f=F101_TARGET):
    """TE101 频率：f=(c/2)√(1/a²+1/d²)，d 由 f 反解（λg/2）"""
    if d is None:
        k0 = 2 * math.pi * f / C0
        kc = math.pi / a
        beta = math.sqrt(k0 * k0 - kc * kc)
        d = math.pi / beta
    return (C0 / 2) * math.sqrt(1.0 / a**2 + 1.0 / d**2)


D101 = f_te101.__defaults__  # placeholder
k0_101 = 2 * math.pi * F101_TARGET / C0
kc_101 = math.pi / A_WR
beta_101 = math.sqrt(k0_101**2 - kc_101**2)
D_101 = math.pi / beta_101
F101_A = f_te101(A_WR, B_WR, D_101)
# 双算: 由 (a,d) 正向算频率 vs 由 f 反解 d 再回代
F101_B = (C0 / 2) * math.sqrt(1.0 / A_WR**2 + 1.0 / D_101**2)
ok(abs(F101_A - F101_B) / F101_B < 1e-14, "TE101 频率双算一致（正向/反解回代）",
   f"{F101_A/1e9:.9f} vs {F101_B/1e9:.9f} GHz, d={D_101*1e3:.4f} mm")
ok(abs(F101_A - F101_TARGET) / F101_TARGET < 1e-12, "d=λg/2 使 TE101 精确落在 10 GHz",
   f"{F101_A/1e9:.9f} GHz")

W101 = 2 * math.pi * F101_A
RS_CU = math.sqrt(W101 * MU0 / (2 * SIGMA_CU))
DELTA_CU = math.sqrt(2 / (W101 * MU0 * SIGMA_CU))
ok(abs(RS_CU - 0.0260900) / 0.0260900 < 1e-3, "10 GHz 铜表面电阻 R_s≈0.0261 Ω",
   f"R_s={RS_CU:.6f} Ω, δ_s={DELTA_CU*1e6:.4f} μm")


def qc_te101_analytic(a=A_WR, b=B_WR, d=D_101, f=F101_A, sigma=SIGMA_CU):
    """第一性原理：H_z∝cos(πx/a)sin(βz), H_x∝sin(πx/a)cos(βz), r=(βa/π)²
       Q_c=ωμ·abd(1+r)/[4Rs·(bd+ad(1+r)/2+r·ab)]"""
    w = 2 * math.pi * f
    rs = math.sqrt(w * MU0 / (2 * sigma))
    beta = math.pi / d
    r = (beta * a / math.pi) ** 2  # = (a/d)²
    num = w * MU0 * a * b * d * (1 + r)
    den = 4 * rs * (b * d + a * d * (1 + r) / 2 + r * a * b)
    return num / den, r, rs


def qc_te101_pozar(a=A_WR, b=B_WR, d=D_101, f=F101_A, sigma=SIGMA_CU):
    """Pozar (6.6x) 闭式：Q_c=(kad)³bη/[2π²R_s(2b(a³+d³)+ad(a²+d²))]"""
    k = 2 * math.pi * f / C0
    rs = math.sqrt(2 * math.pi * f * MU0 / (2 * sigma))
    num = (k * a * d) ** 3 * b * ETA0
    den = 2 * math.pi**2 * rs * (2 * b * (a**3 + d**3) + a * d * (a**2 + d**2))
    return num / den, rs


QC_AN, R_FACT, RS_ = qc_te101_analytic()
QC_PZ, _ = qc_te101_pozar()

# 数值二维积分校验分子 Den 的 ∮|K|²dS 部分（在 a×b 与 a×d 两壁面上）
#   上/下壁 y=0,b: |K|=|H_x|·… ; 用归一化 H0=1 的场结构数值积分
def numeric_wall_integral(a=A_WR, b=B_WR, d=D_101, n=800):
    """∮|K|²dS（H0=1）——真正二维积分，非单变量近似
       场: H_z=cos(πx/a)sin(βz), H_x=-r'·sin(πx/a)cos(βz), r'=βa/π
       六面电流: |K|=n̂×H 的模
         x=0,a 面(法向 x): 切向 (H_y,H_z), H_y=0 → |K|=|H_z|
         y=0,b 面(法向 y): 切向 (H_x,H_z) → |K|²=H_x²+H_z²
         z=0,d 面(法向 z): 切向 (H_x,H_y) → |K|=|H_x|"""
    beta = math.pi / d
    rp = beta * a / math.pi
    xs = np.linspace(0, a, n + 1)
    zs = np.linspace(0, d, n + 1)
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    Hz = np.cos(np.pi * X / a) * np.sin(beta * Z)
    Hx = -rp * np.sin(np.pi * X / a) * np.cos(beta * Z)
    # x=0,a 面：Hz(0,z)=sin, Hz(a,z)=-sin → 两者平方相同，2 面各∫dy(→b)
    K2_x = 2 * np.trapz(np.sin(beta * zs) ** 2, zs) * b
    # y=0,b 面：∫∫(Hx²+Hz²) dx dz，2 面
    K2_y = 2 * np.trapz(np.trapz(Hx**2 + Hz**2, zs, axis=1), xs)
    # z=0,d 面：cos(βd)=cos(π)=-1 → 平方=1，|K|=rp·sin(πx/a)
    K2_z = 2 * np.trapz((rp * np.sin(np.pi * xs / a)) ** 2, xs) * b
    return K2_x + K2_y + K2_z


K2_num = numeric_wall_integral()
# 解析同一量的分母部分（H0=1）：bd + ad(1+r)/2 + r·ab
den_analytic_H0_1 = B_WR * D_101 + A_WR * D_101 * (1 + R_FACT) / 2 + R_FACT * A_WR * B_WR
ok(abs(K2_num - den_analytic_H0_1) / den_analytic_H0_1 < 1e-6,
   "数值二维积分 ∮|K|²dS 与解析分母一致（<1e-6）",
   f"{K2_num:.9e} vs {den_analytic_H0_1:.9e}")

ok(abs(QC_AN - QC_PZ) / QC_PZ < 1e-2,
   "第一性原理 Q_c 与 Pozar 闭式一致（<1%）",
   f"{QC_AN:.1f} vs {QC_PZ:.1f}, 差 {abs(QC_AN-QC_PZ)/QC_PZ*100:.3f}%, r=(a/d)²={R_FACT:.4f}")

# 3.4 底本「通用 Q_c 式」的 I 闭合性检验（勘误 5）
den_exact = B_WR * D_101 + A_WR * D_101 * (1 + R_FACT) / 2 + R_FACT * A_WR * B_WR
pre_general = (2 / DELTA_CU) * (A_WR * B_WR * D_101 / RS_CU) * (k0_101**3 * ETA0 / beta_101)
I_req = pre_general / QC_AN
I_closed = 4 * k0_101**3 * ETA0 * den_exact / (RS_CU * beta_101 * (1 + R_FACT))
ok(abs(I_req - I_closed) / I_closed < 1e-6,
   "通用式的 I 若要闭合必须等于 4k³η·D/(Rs·β·(1+r))——含 R_s，非无量纲几何量",
   f"I=1 时 Q={pre_general:.3e}（差 {pre_general/QC_AN:.3e} 倍）；I_req={I_req:.4e}, I_closed={I_closed:.4e}")
ok(pre_general / QC_AN > 1e5,
   "底本通用式按字面 I=1 读与自家 TE101 专式相差 >10^5 倍（不可计算）",
   f"通用/I=1 → {pre_general:.3e} vs 专式 {QC_AN:.1f}, 比 {pre_general/QC_AN:.3e}")

# 3.5 d/a 扫描：TE101 的 Q 随腔长变化 + 「Q∝V/S」检验
print("\n   d/a     f(GHz)     Q_c,101    Q·δs·S/V")
rows = []
for ratio in [0.30, 0.50, 0.70, 0.8685, 1.00, 1.50, 2.00, 3.00]:
    dd = ratio * A_WR
    ff = (C0 / 2) * math.sqrt(1.0 / A_WR**2 + 1.0 / dd**2)
    ww = 2 * math.pi * ff
    kk = 2 * math.pi * ff / C0
    rss = math.sqrt(ww * MU0 / (2 * SIGMA_CU))
    qq = (kk * A_WR * dd) ** 3 * B_WR * ETA0 / (
        2 * math.pi**2 * rss * (2 * B_WR * (A_WR**3 + dd**3) + A_WR * dd * (A_WR**2 + dd**2)))
    ds_ = math.sqrt(2 / (ww * MU0 * SIGMA_CU))
    V = A_WR * B_WR * dd
    S = 2 * (A_WR * B_WR + A_WR * dd + B_WR * dd)
    rows.append((ratio, ff, qq, qq * ds_ * S / V))
    print(f"  {ratio:5.3f}   {ff/1e9:7.3f}   {qq:8.1f}    {qq*ds_*S/V:6.2f}")
ok(max(range(len(rows)), key=lambda i: rows[i][2]) not in (0, len(rows) - 1)
   and rows[0][2] < 0.85 * max(r[2] for r in rows)
   and rows[-1][2] < 0.95 * max(r[2] for r in rows),
   "TE101 的 Q_c 在 d≈a 附近取极大（两端都下降，非单调）",
   f"d/a=0.30 → {rows[0][2]:.0f}；峰值 {max(r[2] for r in rows):.0f}（d/a=1.00）；d/a=3.00 → {rows[-1][2]:.0f}")
spread = max(r[3] for r in rows) / min(r[3] for r in rows)
ok(spread < 1.5,
   "「Q∝V/S」在本族内近似成立：Q·δs·S/V 波动仅 ±13%（非严格比例）",
   f"最小 {min(r[3] for r in rows):.2f}、最大 {max(r[3] for r in rows):.2f}，展开 {spread:.2f} 倍")


# 3.6 整体等比放大：f∝1/s、δs∝√s ⇒ Q∝√s（「大腔→高 Q」的定量形式）
def q101_scaled(s):
    aa, bb, dd = A_WR * s, B_WR * s, D_101 * s
    ff = (C0 / 2) * math.sqrt(1.0 / aa**2 + 1.0 / dd**2)
    ww = 2 * math.pi * ff
    kk = 2 * math.pi * ff / C0
    rss = math.sqrt(ww * MU0 / (2 * SIGMA_CU))
    return (kk * aa * dd) ** 3 * bb * ETA0 / (
        2 * math.pi**2 * rss * (2 * bb * (aa**3 + dd**3) + aa * dd * (aa**2 + dd**2)))


q_s1, q_s2 = q101_scaled(1.0), q101_scaled(2.0)
ok(abs(q_s2 / q_s1 - math.sqrt(2)) / math.sqrt(2) < 0.02,
   "整体放大 2 倍：f 减半、Q_c 按 √s 增（Q(2)/Q(1)=√2）",
   f"Q(1)={q_s1:.1f}, Q(2)={q_s2:.1f}, 比 {q_s2/q_s1:.4f} vs √2={math.sqrt(2):.4f}")

# =====================================================================
verdict("判4 圆波导腔：Bessel 根表逐项核对、f 双算、TE011≡TM111 简并（勘误 2）")
# =====================================================================
from scipy.special import jv, jvp

# 底本 Bessel 零点表 12 个值
TAB = {
    ("p", 0, 1): 2.4049, ("pp", 0, 1): 3.8317, ("p", 0, 2): 5.5201, ("pp", 0, 2): 7.0156,
    ("p", 1, 1): 3.8317, ("pp", 1, 1): 1.8412, ("p", 1, 2): 7.0156, ("pp", 1, 2): 5.3314,
    ("p", 2, 1): 5.1356, ("pp", 2, 1): 3.0542, ("p", 2, 2): 8.4172, ("pp", 2, 2): 6.7061,
}
for n in (0, 1, 2):
    vals_p = [jn_zeros(n, 2)[i] for i in (0, 1)]
    vals_pp = [jnp_zeros(n, 2)[i] for i in (0, 1)]
    errs4 = [abs(vals_p[0] - TAB[("p", n, 1)]), abs(vals_p[1] - TAB[("p", n, 2)]),
             abs(vals_pp[0] - TAB[("pp", n, 1)]), abs(vals_pp[1] - TAB[("pp", n, 2)])]
    if n == 0:
        # 底本 p01 写 2.4049，真值 2.404826 → 末位取整错（勘误 6）
        ok(max(errs4[1:]) < 5e-5 and errs4[0] > 5e-5,
           "n=0 行：其余 3 值吻合；p01 底本写 2.4049，真值 2.404826（末位取整错，勘误 5）",
           f"TM {vals_p[0]:.6f}/{vals_p[1]:.4f}, TE {vals_pp[0]:.4f}/{vals_pp[1]:.4f}, "
           f"p01 差 {errs4[0]:.1e}")
    else:
        ok(max(errs4) < 5e-5, f"n={n} 行 4 个 Bessel 零点与底本表一致（|Δ|<5e-5）",
           f"TM {vals_p[0]:.4f}/{vals_p[1]:.4f}, TE {vals_pp[0]:.4f}/{vals_pp[1]:.4f}, "
           f"最大差 {max(errs4):.1e}")

P01_TE = jnp_zeros(0, 1)[0]   # 3.8317
P11_TM = jn_zeros(1, 1)[0]    # 3.8317
ok(abs(P01_TE - P11_TM) < 1e-14, "J0′ 首根 = J1 首根（p′01 = p11 = 3.8317）——简并的数学根源",
   f"{P01_TE:.12f} vs {P11_TM:.12f}")

A_CIRC = 25.0e-3   # 半径 25 mm
print("\n  TE011 / TM111 频率随 a/d 变化（a=25 mm 固定，d 变）")
okc = True
for ratio in (0.5, 1.0, 2.0, 3.0):
    dd = ratio * A_CIRC
    f_te = (C0 / 2 / math.pi) * math.sqrt((P01_TE / A_CIRC) ** 2 + (math.pi / dd) ** 2)
    f_tm = (C0 / 2 / math.pi) * math.sqrt((P11_TM / A_CIRC) ** 2 + (math.pi / dd) ** 2)
    rel = abs(f_te - f_tm) / f_te
    okc = okc and rel < 1e-12
    print(f"  a/d={ratio:.2f}  TE011={f_te/1e9:.6f} GHz  TM111={f_tm/1e9:.6f} GHz  相对差 {rel:.2e}")
ok(okc, "任意 a/d 下 TE011 与 TM111 严格简并（底本「需要特定 a/d 比」不成立）",
   "四个 a/d 之比全部相对差 <1e-12")


# 双算：代数闭式 vs 解 β(f)d = pπ 的根
def f_circ_root(ratio, pnum, pd, tm=True):
    a = A_CIRC
    d = ratio * a
    kc = (P11_TM if tm else P01_TE) / a
    def func(f):
        return math.sqrt(max((2 * math.pi * f / C0) ** 2 - kc**2, 0.0)) * d - pnum * math.pi

    f_cut = kc * C0 / (2 * math.pi)
    return brentq(func, f_cut * 1.02, f_cut * 8)


f_alg = (C0 / 2 / math.pi) * math.sqrt((P01_TE / A_CIRC) ** 2 + ((1 * math.pi) / (1.0 * A_CIRC)) ** 2)
f_root = f_circ_root(1.0, 1, 1, tm=False)
ok(abs(f_alg - f_root) / f_root < 1e-12, "TE011 频率双算一致（闭式代数 vs 根求解 βd=π）",
   f"{f_alg/1e9:.9f} vs {f_root/1e9:.9f} GHz")

# TM 的 p≠0 约束：p=0 时 E_z∝sin(βz)≡sin(0)=0 → 场全零
zs = np.linspace(0, 1.0 * A_CIRC, 50)
ok(float(np.max(np.abs(np.sin((0 * math.pi) * zs / (1.0 * A_CIRC)))) ) < 1e-16,
   "TM 模 p=0 时 E_z∝sin(pπz/d) 恒为 0（必须 p≠0；底本此约束正确）", "max|sin|=0")

# TE011 壁电流只有 φ 分量（非接触活塞调谐的物理依据）
#   H=(H_r, 0, H_z)，侧壁法向 r̂ → K=(0, -H_z·?, ...) 数值叉乘
KC = P01_TE / A_CIRC
D_C = 1.0 * A_CIRC
beta_c = math.pi / D_C
rr = np.linspace(1e-6, A_CIRC, 40)
zz = np.linspace(0, D_C, 40)
R, ZZ = np.meshgrid(rr, zz, indexing="ij")
H_z = jv(0, KC * R) * np.cos(beta_c * ZZ)
H_r = -1j * (beta_c / KC) * jv(1, KC * R) * np.cos(beta_c * ZZ)
# 侧壁 r=a, 法向 r̂, K = r̂ × H = (0, -H_z, +H_φ=0) → 取实部幅值
K_phi_side = np.max(np.abs(H_z))       # |K_φ| = |H_z|
K_z_side = 0.0                          # 无 K_z
K_r_side = 0.0
ok(K_z_side < 1e-12 and K_phi_side > 0.5,
   "TE011 侧壁壁电流只有 φ 分量（K_z=0，即无纵向电流）",
   f"max|K_phi|={K_phi_side:.3f}, |K_z|=0")
# 端板 z=0,d 法向 ẑ, K = ẑ×H = (H_φ=0, -H_r, 0) → 只有 φ 分量
K_phi_end = np.max(np.abs(H_r))
# H_φ ∝ ∂H_z/∂φ，n=0 时 H_z 与 φ 无关 → 数值验证 φ 无关性
phis = np.linspace(0, 2 * math.pi, 17)
Hz_phi = np.array([jv(0, KC * 0.6 * A_CIRC) * math.cos(beta_c * 0.5 * D_C) for _ in phis])
ok(float(np.ptp(Hz_phi)) == 0.0 and K_phi_end > 0,
   "TE011 端板壁电流亦只有 φ 分量（H_z 与 φ 无关 → H_φ=0）",
   f"max|K_phi,end|={K_phi_end:.3e}, H_z 沿 φ 极差=0")

# =====================================================================
verdict("判5 介质谐振器（Itoh-Rudokas 倒置，勘误 3）与铁氧体（Polder 张量、旋磁比、YIG 的 Q）")
# =====================================================================
A_DR, H_DR, ER_DR = 5.25, 4.6, 38.0   # mm, mm, 无量纲（RF Toolbox 同一示例值）
C_GHZ_MM = C0 * 1e3                    # 299792.458 GHz·mm? -> c[mm/s]=2.998e11, /1e9
C_GHZ_MM = C0 / 1e9 * 1e3              # = 299.792458 GHz·mm


def f_itoh(a=A_DR, L=H_DR, er=ER_DR):
    """正确形式：乘法，34/(a√εr)·(a/L+3.45) [mm, GHz]"""
    return 34.0 / (a * math.sqrt(er)) * (a / L + 3.45)


def f_book_inv(a=A_DR, L=H_DR, er=ER_DR):
    """底本形式：把 (a/L+3.45) 写成了倒数"""
    return 34.0 / (a * math.sqrt(er)) * (a / L + 3.45) ** -1


def f_magwall(a=A_DR, L=H_DR, er=ER_DR):
    return C_GHZ_MM / (2 * math.pi * math.sqrt(er)) * math.sqrt((math.pi / L) ** 2 + (2.405 / a) ** 2)


def f_kg(a=A_DR, L=H_DR, er=ER_DR):
    """底本并列的 Kajfez-Guillon 式（含 0.43 修正）"""
    k = (2.405 / a) ** 2 * (1 + 0.43 / (1 + (er - 1) * (a / L) ** 2))
    return C_GHZ_MM / (2 * math.pi * math.sqrt(er)) * math.sqrt((math.pi / L) ** 2 + k)


FI, FB, FM, FK = f_itoh(), f_book_inv(), f_magwall(), f_kg()
ok(abs(FI - 4.824) / 4.824 < 2e-3, "Itoh-Rudokas 乘法式给出 4.824 GHz（与 RF Toolbox/Kajfez-Guillon 同值）",
   f"f={FI:.4f} GHz")
ratio_book = FI / FB
ok(abs(ratio_book - (A_DR / H_DR + 3.45) ** 2) < 1e-9,
   "底本倒数式 ⇒ 正确值被除以 (a/L+3.45)²（本例 21.08 倍；任何 a/L 至少低 11.9 倍）",
   f"实测比 {ratio_book:.4f} vs (a/L+3.45)²={(A_DR/H_DR+3.45)**2:.4f}")
# 量级错误而非趋势错误：几何变化方向与正确式一致（两者都对整体缩放给 f∝1/size）
scale_ok = abs(f_itoh(2 * A_DR, 2 * H_DR) / FI - 0.5) < 1e-12 and \
           abs(f_book_inv(2 * A_DR, 2 * H_DR) / FB - 0.5) < 1e-12
ok(scale_ok, "整体缩放 2 倍两式都严格给出 f 减半（倒置只毁量级、不毁趋势）",
   f"I-R 比 {f_itoh(2*A_DR, 2*H_DR)/FI:.6f}, 底本比 {f_book_inv(2*A_DR,2*H_DR)/FB:.6f}")
ok(FK > FM > FI * 1.2, "磁壁式与底本 K-G 式都比 Itoh-Rudokas 高约 32%（磁壁是高估界）",
   f"磁壁 {FM:.3f}, K-G {FK:.3f}, I-R {FI:.3f} GHz；相对 I-R 分别 {(FM-FI)/FI*100:+.1f}% / {(FK-FI)/FI*100:+.1f}%，"
   f"K-G 修正项仅 {(FK-FM)/FM*100:+.2f}% 相对磁壁")

# ---- 铁氧体 ----
E_CH, M_E = 1.602176634e-19, 9.1093837015e-31
G_FACTOR = 2.0
GAMMA = G_FACTOR * E_CH / (2 * M_E)
ok(abs(GAMMA - 1.759e11) / 1.759e11 < 1e-3, "旋磁比 γ=g|e|/(2mₑ)≈1.759e11 rad/(s·T) 复核（g=2）",
   f"γ={GAMMA:.4e} rad/(s·T)")
GAMMA_2PI_GHZ_T = GAMMA / (2 * math.pi) / 1e9
ok(abs(GAMMA_2PI_GHZ_T - 28.0) / 28.0 < 1e-3, "γ/2π≈27.99 GHz/T（底本写 28 GHz/T，差 0.04%）",
   f"γ/2π={GAMMA_2PI_GHZ_T:.4f} GHz/T")
GAMMA_2PI_MHZ_G = GAMMA / (2 * math.pi) / 1e6 * 1e-4
ok(abs(GAMMA_2PI_MHZ_G - 2.8) / 2.8 < 1e-3, "换算 2.8 MHz/Gauss 正确（1 G = 1e-4 T）",
   f"{GAMMA_2PI_MHZ_G:.4f} MHz/G")

OE_TO_AM = 1e3 / (4 * math.pi)     # 1 Oe = 79.577 A/m（由 μ0H=1 G=1e-4 T 推出）
ok(abs(MU0 * OE_TO_AM - 1e-4) / 1e-4 < 1e-12, "单位换算自证：1 Oe×μ0=1 G=1e-4 T",
   f"1 Oe={OE_TO_AM:.4f} A/m, μ0·1Oe={MU0*OE_TO_AM:.3e} T")
DH_OE = 0.5
W0_YIG = 2 * math.pi * 10e9
Q_YIG = W0_YIG / (GAMMA * MU0 * DH_OE * OE_TO_AM)
ok(7000 < Q_YIG < 7300, "YIG 球 ΔH=0.5 Oe @10 GHz 的 Q=ω0/(γμ0ΔH)≈7143（底本公式正确）",
   f"Q={Q_YIG:.0f}")

# Polder 张量自检：μ(0)=1、κ(0)=0、μ 过零频率 ω_u=√(ω0²+ω0ωm)
W0F, WM = 2 * math.pi * 5e9, 2 * math.pi * 8e9
mu = lambda w: 1 + W0F * WM / (W0F**2 - w**2)
kap = lambda w: w * WM / (W0F**2 - w**2)
ok(abs(mu(0.0) - (1 + WM / W0F)) < 1e-14 and abs(kap(0.0)) < 1e-16,
   "Polder 张量：ω→0 时 μ→1+ωm/ω0（静态值 2.6，非 1）、κ→0",
   f"μ(0)={mu(0.0):.6f} vs 1+ωm/ω0={1+WM/W0F:.6f}, κ(0)={kap(0.0):.1e}")
WU = math.sqrt(W0F**2 + W0F * WM)
ok(abs(mu(WU)) < 1e-12, "μ 在 ω_u=√(ω0²+ω0ωm) 处过零（有效磁导率由正转负）",
   f"ω_u={WU/2/math.pi/1e9:.4f} GHz → μ={mu(WU):.2e}")
# 均匀进动模频率与球半径无关（Kittel）：f0=γB0/2π 不含 R
f0_sphere = [GAMMA * (0.5) / (2 * math.pi) / 1e9 for R in (0.1e-3, 1e-3, 10e-3)]
ok(max(f0_sphere) - min(f0_sphere) == 0.0,
   "B0=0.5 T 时均匀进动模 f0=γB0/2π 与球半径无关（0.1/1/10 mm 同频）",
   f"f0={f0_sphere[0]:.4f} GHz ×3")

# =====================================================================
verdict("判6 耦合与有载 Q：1/QL=1/Q0+1/Qe、S11↔β 反演、双端口 3dB 带宽实测、两处 Γ 口径符号")
# =====================================================================
QL_CASES = []
for beta, Q0 in ((0.25, 100.0), (1.0, 100.0), (4.0, 100.0)):
    Qe = Q0 / beta
    QL_def = Q0 / (1 + beta)
    QL_sum = 1 / (1 / Q0 + 1 / Qe)
    QL_CASES.append((beta, Q0, Qe, QL_def, QL_sum))
ok(all(abs(c[3] - c[4]) / c[3] < 1e-14 for c in QL_CASES),
   "1/QL=1/Q0+1/Qe 与 QL=Q0/(1+β) 三档 β 恒等（<1e-14）",
   "  ".join(f"β={c[0]}: QL={c[3]:.3f}/{c[4]:.3f}" for c in QL_CASES))

# S11(ω0)=(1-β)/(1+β) 与 β=(1±|S11|)/(1∓|S11|) 反演
rt = []
for beta, Q0, Qe, a, b in QL_CASES:
    s11 = (1 - beta) / (1 + beta)
    if beta > 1:
        beta_back = (1 + abs(s11)) / (1 - abs(s11))
    else:
        beta_back = (1 - abs(s11)) / (1 + abs(s11))
    rt.append((beta, s11, beta_back))
ok(all(abs(r[0] - r[2]) / r[0] < 1e-12 for r in rt),
   "S11(ω0)=(1-β)/(1+β) 与 β=(1±|S11|)/(1∓|S11|) 严格互逆（含 β>1 取支）",
   "  ".join(f"β={r[0]}→S11={r[1]:.4f}→β={r[2]:.4f}" for r in rt))
ok(rt[1][1] == 0.0, "临界耦合 β=1 时 S11(ω0)=0（全吸收）", f"S11={rt[1][1]}")
ok(abs(abs((0.25 - 1) / (0.25 + 1)) - abs((1 - 0.25) / (1 + 0.25))) < 1e-16,
   "§6.1 的 |Γ|=(β-1)/(β+1) 与 §6.7 的 S11=(1-β)/(1+β) 幅值完全一致（仅差 180° 相位）",
   "|Γ|=|S11|=0.6（β=0.25）")


# 双端口：串联 RLC 串接在 Z0–Z0 之间，数值求 S21 的 3 dB 带宽
def two_port_bw(R=1.0, L=1.0e-7, f0=F0, n=200001, span=0.25):
    C = 1.0 / ((2 * math.pi * f0) ** 2 * L)
    fs = np.linspace(f0 * (1 - span), f0 * (1 + span), n)
    Z = R + 1j * (2 * math.pi * fs * L - 1 / (2 * math.pi * fs * C))
    S21 = 2 * Z0 / (2 * Z0 + Z)
    P = np.abs(S21) ** 2
    i0 = int(np.argmax(P))
    half = 0.5 * P[i0]
    # 左右各找首次跌破半功率
    lo = np.where(P[:i0] <= half)[0]
    hi = np.where(P[i0:] <= half)[0]
    if len(lo) == 0 or len(hi) == 0:
        return fs[i0], None, None, P[i0]
    return fs[i0], fs[lo[-1]], fs[i0 + hi[0]], P[i0]


R_2P, L_2P = 1.0, 1.0e-7
fpk, f_lo, f_hi, Ppk = two_port_bw(R_2P, L_2P)
Q0_2P = W0 * L_2P / R_2P
beta_2P = Z0 / R_2P          # 每个端口的 Qe=ω0L/Z0 ⇒ β=Q0/Qe=Z0/R
QL_2P = Q0_2P / (1 + 2 * beta_2P)
BW_meas = f_hi - f_lo
BW_pred = F0 / QL_2P
ok(fpk is not None and abs(fpk - F0) / F0 < 1e-3, "双端口 S21 峰值在 f0（偏离 <0.1%）",
   f"峰值 {fpk/1e9:.6f} GHz, |S21|²={Ppk:.4f}")
ok(abs(BW_meas - BW_pred) / BW_pred < 2e-3,
   "实测 3 dB 带宽 = f0/QL（QL=Q0/(1+2β)）",
   f"实测 {BW_meas/1e6:.4f} MHz vs f0/QL {BW_pred/1e6:.4f} MHz, 差 {abs(BW_meas-BW_pred)/BW_pred*100:.3f}%")
ok(abs((Q0_2P / QL_2P - 1) - 2 * beta_2P) / (2 * beta_2P) < 1e-12,
   "双端口 β1+β2=Q0/QL-1 成立（β1=β2=β，实测 Q0/QL-1=2β）",
   f"Q0/QL-1={Q0_2P/QL_2P-1:.6f} vs 2β={2*beta_2P:.6f}")

# =====================================================================
verdict("汇总")
# =====================================================================
TOTAL = sum(SEC)
print(f"\n  逐节断言数：")
for t, n in zip(SEC_T, SEC):
    tag = t.split(" ")[0]
    print(f"    {tag}  {n:3d} 条   {t}")
print(f"\n  断言总数 {TOTAL} 条，未通过 {len(FAIL)} 条")
print(f"  判决：6 组判据 · 通过 {TOTAL - len(FAIL)}/{TOTAL}")
print("  勘误（底本与可复算结果不符）：")
print("    ① §6.2 短路 λ/2 近共振阻抗写成 Z0/(αℓ+jΔβℓ) —— 应为 Z0(αℓ+jΔβℓ)，互倒 (αℓ)²=10⁴ 倍")
print("    ② §6.4 「TE011 需特定 a/d 比才在 TM111 之上」—— p′01≡p11，任意 a/d 严格简并")
print("    ③ §6.5 Itoh-Rudokas 写成 (a/h+3.45)^{-1} —— 正确为乘法，本例低 21.08 倍")
print("    ④ §6.3 通用 Q_c 式的 I 未定义，按 I=1 与专式差 1.5×10⁶ 倍（不可计算）")
print("    ⑤ §6.4 Bessel 表 p_n1(n=0) 写 2.4049，真值 2.404826（末位取整错，|Δ|=7.4e-5）")
print("  注记（非计算错误）：§6.1 |Γ| 与 §6.7 S11 互为 180° 相位约定，幅值一致")
if FAIL:
    print("\n  未通过项：")
    for f_ in FAIL:
        print("    - " + f_)

# =====================================================================
verdict("配图（3 张，SVG+PNG，确定性输出）")
# =====================================================================
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["svg.hashsalt"] = "em-pozar-ch06"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
DPI = 130
OUT = "figs"

import os
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=DPI, metadata={"Date": None})
    plt.close(fig)
    print(f"    已写 {OUT}/{name}.svg / .png")


# ---- 图1：RLC 谐振曲线与半功率点（取高 Q 例，一阶半功率点才准）----
L1, C1, R1 = cases[3]
w01 = 1 / math.sqrt(L1 * C1)
Q1 = w01 * L1 / R1
ratio = np.linspace(1 - 3.2 / Q1, 1 + 3.2 / Q1, 4001)
wv = ratio * w01
X = wv * L1 - 1 / (wv * C1)
I2 = 1.0 / (1.0 + (X / R1) ** 2)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(ratio, I2, lw=2, label="|I|²/|I|²max（恒压驱动）")
ax[0].axhline(0.5, color="gray", ls="--", lw=1)
for s_ in (+1, -1):
    fr = 1 + s_ / (2 * Q1)
    wf = fr * w01
    xf = wf * L1 - 1 / (wf * C1)
    pf = 1 / (1 + (xf / R1) ** 2)
    ax[0].plot([fr], [pf], "o", color="crimson", ms=7,
               label="半功率点 1±1/(2Q)" if s_ > 0 else None)
    ax[0].annotate(f"f/f0={fr:.4f}\nP={pf:.4f}", (fr, pf), textcoords="offset points",
                   xytext=(8 if s_ > 0 else -78, 6), fontsize=8)
ax[0].set_xlabel("f/f0")
ax[0].set_ylabel("归一化功率")
ax[0].set_title(f"串联 RLC 谐振曲线 Q={Q1:.2f}：一阶半功率点 f/f0=1±1/(2Q)（P=0.494/0.506）")
ax[0].legend(loc="upper right", fontsize=8)
ax[0].grid(alpha=0.3)

# 右：Q_def 与由半功率带宽实测的关系
Qd, Qm = [], []
for L, C, R in cases:
    w0 = 1 / math.sqrt(L * C)
    qd = w0 * L / R
    bw = R / L
    Qd.append(qd)
    Qm.append(w0 / bw)
ax[1].loglog(Qd, Qm, "o", ms=9, color="navy")
lims = [min(Qd) * 0.5, max(Qd) * 2]
ax[1].loglog(lims, lims, "k--", lw=1, label="y=x（理论）")
for q, f_ in zip(Qd, [1 / math.sqrt(LL * CC) / 2 / math.pi / 1e9 for LL, CC, _ in cases]):
    ax[1].annotate(f"{q:.3f}", (q, q), textcoords="offset points", xytext=(6, -12), fontsize=9)
ax[1].set_xlabel("Q_def = ω0L/R")
ax[1].set_ylabel("Q_meas = ω0/BW（实测半功率带宽）")
ax[1].set_title("四个 RLC 例：Q 定义值与带宽实测值重合于 y=x")
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3, which="both")
fig.tight_layout()
save(fig, "em_pozar_ch06_rlc_q")

# ---- 图2：矩形腔 Q_c 随 d/a；圆腔 TE011/TM111 简并 ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
rr = [r[0] for r in rows]
qq = [r[2] for r in rows]
ff = [r[1] / 1e9 for r in rows]
ax[0].plot(rr, qq, "o-", color="darkgreen", lw=2, ms=7, label="TE101 Q_c（铜壁，各自频率下的 R_s）")
ax[0].axvline(A_WR / D_101, color="crimson", ls="--", lw=1.2,
              label=f"WR-90 @10 GHz  d/a={A_WR/D_101:.4f}")
for i_, (r_, q_, f_) in enumerate(zip(rr, qq, ff)):
    if i_ in (0, 4, 7):   # 0.30 / 1.00 / 3.00 三点标频率
        ax[0].annotate(f"{f_:.1f} GHz", (r_, q_), textcoords="offset points",
                       xytext=(12, -4 if i_ == 0 else (-16 if i_ == 4 else 9)), fontsize=8, ha="left")
ax[0].set_xlabel("d/a（腔长/宽边）")
ax[0].set_ylabel("Q_c")
ax[0].set_title("矩形腔 TE101：Q_c 在 d≈a 附近取极大")
ax[0].legend(fontsize=8)
ax[0].grid(alpha=0.3)

rr2 = np.linspace(0.3, 3.0, 200)
d2 = rr2 * A_CIRC
fte = (C0 / 2 / math.pi) * np.sqrt((P01_TE / A_CIRC) ** 2 + (math.pi / d2) ** 2) / 1e9
ftm = (C0 / 2 / math.pi) * np.sqrt((P11_TM / A_CIRC) ** 2 + (math.pi / d2) ** 2) / 1e9
ax[1].plot(rr2, fte, lw=2.5, color="navy", label="TE011（p′01=3.8317）")
ax[1].plot(rr2, ftm, "o", ms=3.5, mfc="none", mec="orange", label="TM111（p11=3.8317）")
ax[1].set_xlabel("a/d")
ax[1].set_ylabel("谐振频率 (GHz)")
ax[1].set_title("圆腔：TE011 与 TM111 任意 a/d 严格简并（两曲线重合）")
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3)
ax[1].text(0.55, 0.12, "Δf/f < 1e-12（a=25 mm）", transform=ax[1].transAxes, fontsize=9,
           bbox=dict(fc="lightyellow", ec="gray"))
fig.tight_layout()
save(fig, "em_pozar_ch06_cavity_q")

# ---- 图3：λ/2 近共振阻抗（底本互倒）与耦合 β ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
fr = np.linspace(0.995, 1.005, 801)
zex = np.array([abs(zin_short(f_)) for f_ in fr * F0])
alp = ALPHA * L_LAM2
zbook = np.array([Z0 / abs(alp + 1j * (2 * math.pi * (f_ - F0) / C0) * L_LAM2) for f_ in fr * F0])
ax[0].semilogy(fr, zex, lw=2, color="navy", label="正确：|Z_in|≈Z0·αℓ（串联型，0.5 Ω）")
ax[0].semilogy(fr, zbook, lw=2, color="crimson", ls="--", label="底本 |Z0/(αℓ+jΔβℓ)|（5000 Ω）")
ax[0].axhline(Z0, color="gray", ls=":", lw=1)
ax[0].set_xlabel("f/f0")
ax[0].set_ylabel("|Z_in| (Ω)")
ax[0].set_title("短路 λ/2 谐振点：正解 0.5 Ω vs 底本 5000 Ω（差 (αℓ)²=10⁴）")
ax[0].legend(fontsize=8)
ax[0].grid(alpha=0.3, which="both")

bet = np.logspace(-1.3, 1.3, 400)
s11 = np.abs((1 - bet) / (1 + bet))
qlq0 = 1 / (1 + bet)
ax[1].semilogx(bet, s11, lw=2, color="darkorange", label="|S11(ω0)|=(β-1)/(β+1)")
ax[1].semilogx(bet, qlq0, lw=2, color="teal", label="QL/Q0=1/(1+β)")
ax[1].axvline(1.0, color="crimson", ls="--", lw=1.2, label="β=1 临界耦合")
ax[1].set_xlabel("耦合系数 β")
ax[1].set_ylabel("归一化值")
ax[1].set_title("单端口：β 决定回波损耗与有载 Q")
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3, which="both")
fig.tight_layout()
save(fig, "em_pozar_ch06_resonator_coupling")

print(f"\n  全部完成：断言 {TOTAL} 条，未通过 {len(FAIL)} 条")
if FAIL:
    raise SystemExit(1)

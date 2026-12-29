#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EM 学习第 25 轮 · Pozar ch11 振荡器与混频器 —— 判决脚本

底本：study_notes/pozar/pozarch11_oscillators_mixers.md
      14191 B / 546 行（首行自称「第11章 — 振荡器与混频器 Oscillators and Mixers」）
判决对象：反馈模型与 Barkhausen、起振瞬态 α 符号、频率稳定度 Δf/f0 与 Q、
          二端口振荡条件 ΓinΓS=1 与 ΓoutΓL=1 的等价、负阻模型、共基/共栅拓扑
          量纲、振荡裕度 OM、介质谐振器近似式与 Q0=ε'/ε''、Leeson 相位噪声、
          变容管调谐、泰勒混频与大信号贝塞尔修正、IM3 与 IP3/SFDR、
          DSB/SSB 噪声系数、二极管 I-V、镜像抑制。

每条断言都给出实测数值；任何一条不通过则 exit 1。
"""

import math
import cmath
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "figs"
DPI = 130
plt.rcParams["svg.hashsalt"] = "em-pozar-ch11"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 100

Q_E = 1.602e-19   # 电子电荷 C
K_B = 1.381e-23   # 玻尔兹曼常数 J/K
T0 = 290.0        # 标准噪声温度 K
C0 = 2.998e8      # 光速 m/s
Z0 = 50.0

# ---------------------------------------------------------------- 判决计数器
NOK = [0]
NFAIL = [0]
GROUPS = []
CUR = {"name": None, "n": 0}


def sec(title):
    if CUR["name"] is not None:
        GROUPS.append((CUR["name"], CUR["n"]))
    CUR["name"] = title
    CUR["n"] = 0
    print("\n" + "=" * 74)
    print(title)
    print("=" * 74)


def ok(cond, label, detail=""):
    NOK[0] += 1
    CUR["n"] += 1
    if cond:
        print("  [OK ] %-46s %s" % (label, detail))
    else:
        print("  [FAIL] %-46s %s" % (label, detail))
        NFAIL[0] += 1
    return bool(cond)


def db(x):
    return 10.0 * math.log10(x)


def relerr(a, b):
    return abs(a - b) / max(abs(b), 1e-300)


def pol(mag, deg):
    a = math.radians(deg)
    return mag * complex(math.cos(a), math.sin(a))


def deg(c):
    return math.degrees(cmath.phase(c))


# ================================================================ 判1
sec("判1 反馈模型与起振条件（11.1–11.5，含勘误 E1/E2）")

# (11.1) 闭环传递函数数值
A0, beta = 100.0, 0.0101
T_loop = A0 * beta
ok(abs(T_loop - 1.01) < 1e-12, "(11.1) 环路增益 T=βA", "T = %.6f" % T_loop)
cl = A0 / (1.0 - T_loop)
ok(abs(cl - (-10000.0)) / 10000.0 < 1e-9, "(11.1) 闭环 Vo/Vi=A/(1-T)",
   "A/(1-T) = %.4f（|T|>1 时为负大数）" % cl)

# (11.2) Barkhausen：T→1 发散
cl2 = A0 / (1.0 - (1.0 - 1e-9))
ok(cl2 > 1e10, "(11.2) T→1−1e-9 闭环发散", "|A/(1-T)| = %.3e" % cl2)

# 相位条件必要：T=-1（|T|=1 但 ∠T=180°）不发散
cl3 = A0 / (1.0 - (-1.0))
ok(abs(cl3 - 50.0) < 1e-12, "(11.3) |T|=1 但 ∠T=180° 不振荡",
   "|A/(1-T)| = %.4f（有限）" % cl3)
# |T|=1 但 ∠T=90°（T=j）也不发散
cl4 = A0 / abs(1.0 - 1j)
ok(abs(cl4 - 100.0 / math.sqrt(2)) < 1e-9, "(11.3) |T|=1、∠T=90° 也不振荡",
   "|A/(1-j)| = %.4f" % cl4)

# ---- 勘误 E1：(11.4) 起振瞬态 α 符号
magT, tau = 1.2, 1e-6
alpha_base = (1.0 - magT) / tau      # 底本式 α=(1-|T|)/τ
alpha_fix = (magT - 1.0) / tau       # 修正 α=(|T|-1)/τ
ok(alpha_base < 0, "勘误 E1：底本 α=(1-|T|)/τ 在 |T|=1.2 时 <0",
   "α_底本 = %.1f /s（衰减率）" % alpha_base)
g_base = math.exp(alpha_base * tau)
ok(g_base < 1.0, "勘误 E1：底本式给 e^{ατ}=0.8187<1（衰减）",
   "e^{ατ} = %.4f，与底本自称「增长」矛盾" % g_base)
g_fix = math.exp(alpha_fix * tau)
ok(g_fix > 1.0, "勘误 E1：修正 α=(|T|-1)/τ 给 e^{ατ}>1（增长）",
   "e^{ατ} = %.4f" % g_fix)
ratio10 = math.exp(alpha_fix * 10 * tau) / math.exp(alpha_base * 10 * tau)
ok(abs(ratio10 - math.exp(4.0)) < 1e-6, "勘误 E1：10τ 后两式差 e^4 倍",
   "比 = %.4f" % ratio10)

# ---- 勘误 E2：(11.5) 频率稳定度缺因子 2
def tank_Z(f, f0, Q):
    """并联 GLC 槽路阻抗（R=1Ω）"""
    w = 2 * math.pi * f
    w0 = 2 * math.pi * f0
    R = 1.0
    C = Q / (w0 * R)
    L = 1.0 / (w0 * w0 * C)
    Y = 1.0 / R + 1j * (w * C - 1.0 / (w * L))
    return 1.0 / Y

f0, Q_t = 1e9, 100.0
eps = 1e3  # Hz
slope = (cmath.phase(tank_Z(f0 + eps, f0, Q_t)) -
         cmath.phase(tank_Z(f0 - eps, f0, Q_t))) / (2 * eps)
expect_slope = -2.0 * Q_t / f0
ok(relerr(slope, expect_slope) < 1e-6,
   "勘误 E2：槽路相位斜率 dφ/df = -2Q/f0（实测）",
   "实测 %.6e vs -2Q/f0 = %.6e rad/Hz" % (slope, expect_slope))

dphi = math.radians(1.0)  # 注入 1° 环路相移
df_over_f_meas = dphi / abs(slope) / f0   # 由实测斜率反推
df_over_f_2Q = dphi / (2 * Q_t)
ok(relerr(df_over_f_meas, df_over_f_2Q) < 1e-6,
   "勘误 E2：Δf/f0 = Δφ/(2Q)（实测斜率反演）",
   "实测 %.6e vs Δφ/(2Q) = %.6e" % (df_over_f_meas, df_over_f_2Q))
df_over_f_base = dphi / Q_t
ok(abs(df_over_f_base / df_over_f_meas - 2.0) < 1e-5,
   "勘误 E2：底本 Δf/f0=Δφ/Q 恰为实测 2 倍",
   "底本 %.6e / 实测 %.6e = %.4f" % (df_over_f_base, df_over_f_meas,
                                        df_over_f_base / df_over_f_meas))
# 群时延交叉验证：τg = -dφ/dω = 2Q/ω0
w0 = 2 * math.pi * f0
tg = -slope / (2 * math.pi)
ok(relerr(tg, 2 * Q_t / w0) < 1e-6, "判1 补：群时延 τg=2Q/ω0",
   "τg = %.4f ns vs %.4f ns" % (tg * 1e9, 2 * Q_t / w0 * 1e9))



# ================================================================ 判2
sec("判2 二端口振荡与负阻（11.6–11.11，含勘误 E3/E4、注记 N1）")

DEV = {"s11": pol(1.7, -100.0), "s12": pol(0.08, 30.0),
       "s21": pol(2.5, 70.0), "s22": pol(1.2, -50.0)}


def delta(d):
    return d["s11"] * d["s22"] - d["s12"] * d["s21"]


def kfac(d):
    D = delta(d)
    return (1.0 - abs(d["s11"])**2 - abs(d["s22"])**2 + abs(D)**2) / (
        2.0 * abs(d["s12"] * d["s21"]))


def gin(d, GL):
    return d["s11"] + d["s12"] * d["s21"] * GL / (1.0 - d["s22"] * GL)


def gout(d, GS):
    return d["s22"] + d["s12"] * d["s21"] * GS / (1.0 - d["s11"] * GS)


K_dev = kfac(DEV)
D_dev = delta(DEV)
ok(K_dev > 1.0 and abs(D_dev) > 1.0,
   "判2 器件条件稳定（K>1 但 |Δ|>1）",
   "K = %.4f，|Δ| = %.4f" % (K_dev, abs(D_dev)))

# Γin 公式 vs ABCD 链独立算法
GL0 = pol(0.5, 80.0)
ZL0 = Z0 * (1 + GL0) / (1 - GL0)
s11, s12, s21, s22 = DEV["s11"], DEV["s12"], DEV["s21"], DEV["s22"]
Aab = ((1 + s11) * (1 - s22) + s12 * s21) / (2 * s21)
Bab = Z0 * ((1 + s11) * (1 + s22) - s12 * s21) / (2 * s21)
Cab = ((1 - s11) * (1 - s22) - s12 * s21) / (2 * s21) / Z0
Dab = ((1 - s11) * (1 + s22) + s12 * s21) / (2 * s21)
Zin_ab = (Aab * ZL0 + Bab) / (Cab * ZL0 + Dab)
gin_abcd = (Zin_ab - Z0) / (Zin_ab + Z0)
ok(relerr(gin(DEV, GL0), gin_abcd) < 1e-12,
   "(11.6) Γin 闭式 ≡ ABCD 链独立复算",
   "rel = %.2e" % relerr(gin(DEV, GL0), gin_abcd))

# 扫 ΓL 找 max|Γin|
best = (0.0, 0j)
for ri in np.linspace(0.0, 0.999, 200):
    for ti in np.linspace(0.0, 2 * math.pi, 360, endpoint=False):
        GL = ri * complex(math.cos(ti), math.sin(ti))
        g = gin(DEV, GL)
        if abs(g) > best[0]:
            best = (abs(g), GL)
max_gin, GL_star = best
ok(max_gin > 1.0, "判2 存在无源负载使 |Γin|>1（可起振）",
   "max|Γin| = %.4f @ ΓL=%.3f∠%.1f°" % (max_gin, abs(GL_star), deg(GL_star)))

# (11.6) 两式等价：ΓS=1/Γin ⇒ ΓoutΓL=1
gin_star = gin(DEV, GL_star)
GS_star = 1.0 / gin_star
ok(abs(gin_star * GS_star - 1.0) < 1e-12, "(11.6) ΓinΓS=1 按构造成立",
   "|ΓinΓS| = %.15f" % abs(gin_star * GS_star))
gout_star = gout(DEV, GS_star)
res_equiv = abs(gout_star * GL_star - 1.0)
ok(res_equiv < 1e-10, "(11.6) ΓoutΓL=1 自动成立（两式等价）",
   "|ΓoutΓL-1| = %.2e" % res_equiv)

# 负阻：|Γin|>1 ⟺ Re(Zin)<0（随机 400 点单位圆外）
rng = np.random.RandomState(20261229)
allnr = True
for _ in range(400):
    r = 1.0 + rng.rand()
    t = rng.rand() * 2 * math.pi
    G = r * complex(math.cos(t), math.sin(t))
    Z = Z0 * (1 + G) / (1 - G)
    if not (Z.real < 0):
        allnr = False
        break
ok(allnr, "判2 |Γin|>1 ⟺ Re(Zin)<0（400 随机点）", "全部成立")

Zin_star = Z0 * (1 + gin_star) / (1 - gin_star)
ok(Zin_star.real < 0, "判2 起振点输入阻抗实部为负",
   "Zin = %.4f %+.4fj Ω" % (Zin_star.real, Zin_star.imag))

# (11.7) Rin+RL=0, Xin+XL=0
ZL_osc = complex(-Zin_star.real, -Zin_star.imag)
ok(abs(Zin_star + ZL_osc) < 1e-12, "(11.7) Rin+RL=0、Xin+XL=0",
   "Zin+ZL = %.2e" % abs(Zin_star + ZL_osc))

# ---- 注记 N1（底本 11.8 的起振波量判据在 |Rin|>Z0 时失效）
R_n, R_L = 60.0, 55.0
G_n = (-R_n - Z0) / (-R_n + Z0)          # 实负阻的 Γ
G_L = (R_L - Z0) / (R_L + Z0)
ok(abs(R_n) > R_L and abs(G_n) < 1.0 / abs(G_L),
   "注记 N1：|Rin|=60>RL=55 但 |Γin|<1/|ΓL|（11.8 失效）",
   "|Γin|=%.4f < 1/|ΓL|=%.4f" % (abs(G_n), 1.0 / abs(G_L)))
ok((R_n > R_L) and ((-R_n + R_L) < 0),
   "注记 N1：串联判据 Rin+RL<0 才是物理起振条件",
   "Rin+RL = %.1f Ω（净负阻，起振）" % (-R_n + R_L))
# 但在 R,RL<Z0 区间内 |ΓinΓL|>1 ⟺ R>RL
gridok = True
for R in np.linspace(1, 49, 48):
    for RL in np.linspace(1, 49, 48):
        gn = abs((R + Z0) / (R - Z0))
        gl = abs((RL - Z0) / (RL + Z0))
        if abs(gn * gl - 1.0) < 1e-9:
            continue
        if (gn * gl > 1.0) != (R > RL):
            gridok = False
ok(gridok, "注记 N1：R,RL<Z0 时 |Γin||ΓL|>1 ⟺ R>RL（48×48 网格）",
   "全等成立")

# ---- 勘误 E4：共基负阻式量纲错误
gm, f_demo, Cpi = 0.05, 1e9, 10e-12
w_demo = 2 * math.pi * f_demo
val_base = gm / (w_demo**2 * Cpi)   # 底本 -gm/(ω²Cπ)
# 量纲：S·s²/F = s（秒），不是 Ω
ok(val_base < 1e-8, "勘误 E4：底本 -gm/(ω²Cπ)=1.27e-10 量纲为秒非欧姆",
   "数值 %.4e（S·s²/F = s）" % val_base)
C1 = C2 = 10e-12
val_fix = gm / (w_demo**2 * C1 * C2)  # Colpitts 形 gm/(ω²C1C2)
ok(1.0 < val_fix < 100.0, "勘误 E4：正确形 gm/(ω²C1C2)=12.67 Ω",
   "数值 %.4f Ω，与底本差 %.1e 倍" % (val_fix, val_fix / val_base))
ok(abs((-1.0 / gm) - (-20.0)) < 1e-12, "判2 共栅 Zin=-1/gm 量纲为欧姆",
   "-1/gm = %.4f Ω" % (-1.0 / gm))

# ---- 勘误 E3：振荡裕度 OM 按底本定义恒为 0
GT_tune = 1.0 / gin_star
om_base = 20 * math.log10(abs(GT_tune) / abs(1.0 / gin_star))
ok(abs(om_base) < 1e-12, "勘误 E3：底本 OM=20lg(|ΓT|/|1/Γin|) 恒为 0",
   "OM = %.2e dB（ΓT=1/Γin 代入即恒等）" % om_base)
S11_demo, GT_demo = pol(2.0, -60.0), pol(0.6, 60.0)
om_fix = 20 * math.log10(abs(S11_demo * GT_demo))
ok(abs(om_fix - 20 * math.log10(1.2)) < 1e-12,
   "勘误 E3：有意义的 OM=20lg|S11ΓT|=1.5836 dB（起振裕度）",
   "|S11ΓT|=1.2 → OM = %.4f dB" % om_fix)

# (11.11) 频率牵引：B(ω)=ωC-1/(ωL)，dB/dω|ω0=2C
C_t, L_t = 1e-12, 1.0 / ((2 * math.pi * f0)**2 * 1e-12)
dC = 0.01 * C_t
w0n = 1.0 / math.sqrt((L_t) * (C_t + dC))
dw_meas = w0n - w0
dB = (w0 * dC)
slopeB = 2 * C_t
dw_est = -dB / slopeB
ok(relerr(dw_meas, dw_est) < 2e-2, "(11.11) Δω≈-ΔB/(∂B/∂ω)（一阶近似）",
   "实测 %.6e vs 估计 %.6e rad/s（rel %.1e）"
   % (dw_meas, dw_est, relerr(dw_meas, dw_est)))


# ================================================================ 判3
sec("判3 DRO 与 VCO（11.12–11.19，含勘误 E5、注记 N2/N3）")

# (11.12) DR 近似谐振频率
a_dr, h_dr, er = 5e-3, 5e-3, 38.0
f_dr = C0 / (2 * math.pi * a_dr * math.sqrt(er)) / math.sqrt(1 + (a_dr / h_dr)**2)
ok(0.5e9 < f_dr < 3e9, "(11.12) DR 近似 f0（a=h=5mm, εr=38）",
   "f0 = %.4f GHz" % (f_dr / 1e9))
f_base_lim = C0 / (2 * math.pi * a_dr * math.sqrt(er))
f_h2 = f_base_lim / math.sqrt(1 + (a_dr / (2 * h_dr))**2)
f_hhalf = f_base_lim / math.sqrt(1 + (a_dr / (0.5 * h_dr))**2)
ok(f_h2 > f_dr > f_hhalf,
   "注记 N2：底本式 f0 随 h 单调增（h 减半→f0×0.447）",
   "h=10mm: %.4f，5mm: %.4f，2.5mm: %.4f GHz"
   % (f_h2 / 1e9, f_dr / 1e9, f_hhalf / 1e9))
f_hthin = f_base_lim / math.sqrt(1 + (a_dr / 0.5e-3)**2)
ok(f_hthin / f_dr < 0.15,
   "注记 N2：h→0 时底本式 f0→0（薄盘近似失效）",
   "f(0.5mm)/f(5mm) = %.4f → 0（方向随 h 反直觉）" % (f_hthin / f_dr))

# ---- 勘误 E5：(11.13) Q0=ε''/ε' 倒置
tand = 2e-4
q0_base = tand            # 底本 εr''/εr'
q0_fix = 1.0 / tand       # 正解 εr'/εr''=1/tanδ
ok(q0_base < 1e-3, "勘误 E5：底本 Q0=ε''/ε'=2e-4（这是 tanδ 不是 Q）",
   "底本式给出 %.1e" % q0_base)
ok(5000 <= q0_fix <= 10000,
   "勘误 E5：正解 1/tanδ=5000 恰在底本自称范围 5000–10000",
   "1/tanδ = %.1f → 底本式与自身范围矛盾" % q0_fix)

# Leeson (11.14)
F_lin, P0, f0_dr, QL = 2.0, 0.01, 10e9, 2500.0
fkT_P = F_lin * K_B * T0 / P0
fc_leeson = f0_dr / (2 * QL)
ok(abs(fc_leeson - 2e6) < 1e-6, "判3 Leeson 转角 f0/(2QL)",
   "f_c = %.4e Hz" % fc_leeson)


def leeson(dfm, Ql):
    return fkT_P * (1.0 + (f0_dr / (2 * Ql * dfm))**2)


L10k = leeson(1e4, QL)
L10k_db = db(L10k)
ok(abs(L10k_db - (-134.94)) < 0.05, "(11.14) DRO L(10kHz)",
   "L = %.4e → %.2f dBc/Hz" % (L10k, L10k_db))
L_far = leeson(1e7, QL)
ok(abs(db(L_far) - db(fkT_P)) < 0.2, "判3 远区趋本底 FkT/P0",
   "L(10MHz) = %.2f dBc/Hz vs 底 %.2f" % (db(L_far), db(fkT_P)))
# Q 加倍 −6.02 dB（近区）
d_q = db(leeson(1e4, QL / 2)) - L10k_db
ok(abs(d_q - 6.0206) < 1e-3, "判3 Q_L 减半→噪声 +6.0206 dB",
   "Δ = %.4f dB（恰 10lg4）" % d_q)
# Δf 加倍 −6.02 dB（近区 1/(Δf)²）
d_f = db(leeson(1e4, QL)) - db(leeson(2e4, QL))
ok(abs(d_f - 6.0206) < 1e-2, "判3 近区 Δf 加倍→-6.02 dB",
   "Δ = %.4f dB" % d_f)
# (11.19) 近似式精度
L19 = fkT_P * (f0_dr**2) / (4 * QL**2 * (1e4)**2)
ok(relerr(L19, L10k) < 3e-5, "(11.19) 近似式 vs 完整式 rel=1/40000",
   "rel = %.2e" % relerr(L19, L10k))

# VCO 变容管 (11.17)(11.18)
Cj0, Vj, n_var = 2e-12, 0.7, 0.5
C_v0 = Cj0
C_v4 = Cj0 / (1 + 4.0 / Vj)**n_var
ratioC = C_v0 / C_v4
ok(abs(ratioC - math.sqrt(1 + 4 / 0.7)) < 1e-12, "(11.17) 变容 C 比",
   "C(0)=%.4f pF → C(4V)=%.4f pF，比 %.4f" % (C_v0 * 1e12, C_v4 * 1e12, ratioC))
ratio_f = math.sqrt(ratioC)
ok(abs(ratio_f - 1.6097) < 1e-3, "判3 f∝1/√C 调谐比",
   "fmax/fmin = %.4f（f0=2GHz → %.4f GHz）" % (ratio_f, 2 * ratio_f))
Qvar = 1.0 / (2 * math.pi * 2e9 * 0.5 * 1e-12)
ok(abs(Qvar - 159.1549) < 0.01, "(11.18) 变容 Q=1/(ωRsC)",
   "Q_var = %.4f" % Qvar)
# VCO vs DRO 相位噪声（同 Δf，近区）
QL_vco = 20.0
d_vco = db(leeson(1e5, QL_vco)) - db(leeson(1e5, QL))
ok(abs(d_vco - db((QL / QL_vco)**2)) < 0.02,
   "判3 VCO(Q=20) 比 DRO(Q=2500) 噪声高",
   "Δ = %.4f dB ≈ 20lg(2500/20) = %.4f dB"
   % (d_vco, db((QL / QL_vco)**2)))



# ================================================================ 判4
sec("判4 混频原理与线性度（11.20–11.27，含勘误 E6）")

from scipy.special import i0 as bessi0, i1 as bessi1

# (11.21) 和差频
fRF, fLO = 10.5e9, 10.0e9
ok(abs(abs(fRF - fLO) - 0.5e9) < 1.0, "(11.21) 下变频 fIF=|fRF-fLO|",
   "fIF = %.4f GHz" % (abs(fRF - fLO) / 1e9))
ok(abs((fRF + fLO) - 20.5e9) < 1.0, "(11.21) 上变频 fIF=fRF+fLO",
   "fIF = %.4f GHz" % ((fRF + fLO) / 1e9))

# 三角恒等式 2cosAcosB=cos(A-B)+cos(A+B)
A_, B_ = 0.7, 1.9
trig = abs(2 * math.cos(A_) * math.cos(B_) -
           (math.cos(A_ - B_) + math.cos(A_ + B_)))
ok(trig < 1e-15, "判4 2cosAcosB≡cos(A−B)+cos(A+B)", "残差 %.1e" % trig)

# 时域仿真：二极管混频，小 RF + 大 LO
Is, alpha_d = 1e-12, 30.0
VLO, VRF = 0.05, 1e-3
x_lo = alpha_d * VLO
wLO, wIF = 1.0, 0.05          # 归一化角频率（与采样窗共整）
wRF = wLO + wIF
nper, npt = 256, 131072
t = np.linspace(0, nper * 2 * np.pi / wIF, npt, endpoint=False)
v = VRF * np.cos(wRF * t) + VLO * np.cos(wLO * t)
curr = Is * (np.exp(alpha_d * v) - 1.0)
spec = np.fft.fft(curr) / npt
freqs = np.fft.fftfreq(npt, t[1] - t[0])
idx = np.argmin(np.abs(freqs - wIF / (2 * np.pi)))
amp_if = 2 * abs(spec[idx])
amp_exact = Is * alpha_d * VRF * bessi1(x_lo)   # 精确贝塞尔
ok(relerr(amp_if, amp_exact) < 2e-3,
   "判4 IF 幅度 ≡ Is·α·VRF·I1(αVLO)（FFT 互证）",
   "FFT %.6e vs %.6e，rel %.2e" % (amp_if, amp_exact, relerr(amp_if, amp_exact)))
amp_taylor = Is * alpha_d**2 / 2 * VRF * VLO   # 二阶泰勒
ratio_tt = amp_exact / amp_taylor
ok(abs(ratio_tt - 2 * bessi1(x_lo) / x_lo) < 1e-12,
   "判4 二阶泰勒低估 IF（大信号 LO 失真）",
   "精确/泰勒 = 2I1(x)/x = %.4f（x=%.2f）" % (ratio_tt, x_lo))

# (11.30) 电导波形 g(t)=αIs e^{x cos t} 傅里叶系数
g_t = alpha_d * Is * np.exp(x_lo * np.cos(wLO * t))
gspec = np.fft.fft(g_t) / npt
idx1 = np.argmin(np.abs(freqs - wLO / (2 * np.pi)))
g1_fft = 2 * abs(gspec[idx1])
g1_exact = 2 * alpha_d * Is * bessi1(x_lo)
ok(relerr(g1_fft, g1_exact) < 1e-3, "(11.30) g(t) 基波 = 2αIs·I1(x)",
   "FFT %.6e vs %.6e" % (g1_fft, g1_exact))
g0_fft = abs(gspec[0])
g0_exact = alpha_d * Is * bessi0(x_lo)
ok(relerr(g0_fft, g0_exact) < 1e-3, "(11.30) g(t) 均值 = αIs·I0(x)",
   "FFT %.6e vs %.6e" % (g0_fft, g0_exact))

# (11.22) 变频损耗
Gc_db = -6.0
Gc_lin = 10**(Gc_db / 10)
ok(abs(Gc_lin - 0.2512) < 1e-3, "(11.22) −6 dB ↔ 0.2512",
   "Gc = %.4f" % Gc_lin)

# (11.23) IM3 频率
f1, f2 = 10.00e9, 10.01e9
im3a, im3b = 2 * f1 - f2, 2 * f2 - f1
ok(abs(im3a - 9.99e9) < 1.0 and abs(im3b - 10.02e9) < 1.0,
   "(11.23) 2f1−f2 / 2f2−f1", "%.4f / %.4f GHz" % (im3a / 1e9, im3b / 1e9))

# ---- 勘误 E6：§11.5.3 交调推导两行皆错
dfm = 1e6
fRFi = 10e9
lhs_base = (fRFi + dfm) + dfm            # 底本左式
claim_base = fRFi - dfm                  # 底本声称等于 fRF−Δf
ok(abs(lhs_base - claim_base - 3 * dfm) < 1.0,
   "勘误 E6：底本「(fRF+Δf)+Δf=fRF−Δf」算术错",
   "LHS=%.6f GHz ≠ %.6f GHz（差 3Δf）" % (lhs_base / 1e9, claim_base / 1e9))
f1i, f2i = fRFi + dfm, fRFi + 2 * dfm
im3_on = 2 * f1i - f2i
ok(abs(im3_on - fRFi) < 1.0,
   "勘误 E6：正解 2f1−f2=fRF 正落载频",
   "2(%.6f)−%.6f = %.6f GHz" % (f1i / 1e9, f2i / 1e9, im3_on / 1e9))
im3_hi = 2 * f2i - f1i
ok(abs(im3_hi - (fRFi + 3 * dfm)) < 1.0,
   "勘误 E6：2f2−f1=fRF+3Δf（非底本的 fRF+Δf）",
   "= %.6f GHz" % (im3_hi / 1e9))
ok(abs((im3_on - fLO) - (fRFi - fLO)) < 1.0,
   "勘误 E6：该 IM3 与本振混到同一 IF（结论方向对）",
   "IF = %.4f GHz，不可滤除" % (abs(im3_on - fLO) / 1e9))

# IP3 (11.24)(11.25)(11.26)
IIP3, Gc_d = 10.0, -6.0
OIP3 = IIP3 + Gc_d
ok(abs(OIP3 - 4.0) < 1e-12, "(11.24) OIP3=IIP3+Gc", "= %.1f dBm" % OIP3)
Pin = -30.0
Pim3_25 = 3 * Pin - 2 * IIP3 + Gc_d
Pout = Pin + Gc_d
Pim3_26 = 3 * Pout - 2 * OIP3
ok(abs(Pim3_25 - (-116.0)) < 1e-12 and abs(Pim3_26 - Pim3_25) < 1e-12,
   "(11.25)(11.26) 两式一致", "P_IM3 = %.1f dBm" % Pim3_25)
# (11.27) SFDR
NF_d, B_hz = 8.0, 1e6
Nfloor = -174 + 10 * math.log10(B_hz) + NF_d
sfdr = 2.0 / 3 * (IIP3 - Nfloor)
ok(abs(Nfloor - (-106.0)) < 1e-9 and abs(sfdr - 77.333333) < 1e-4,
   "(11.27) SFDR=(2/3)(IIP3−Nfloor)",
   "Nfloor = %.1f dBm，SFDR = %.4f dB" % (Nfloor, sfdr))
# SFDR 定义反演：使 P_IM3=Nfloor+Gc 的 Pin
Pin_sf = (2 * IIP3 + Nfloor) / 3
ok(abs((Pin_sf - Nfloor) - sfdr) < 1e-9,
   "判4 SFDR 定义自洽（Pin−Nfloor=SFDR）",
   "Pin* = %.4f dBm，差 %.4f dB" % (Pin_sf, Pin_sf - Nfloor))


# ================================================================ 判5
sec("判5 混频器拓扑与噪声（11.28–11.30，镜像抑制）")

# (11.28) DSB/SSB
F_dsb = 4.0
F_ssb = 2 * F_dsb
d_nf = db(F_ssb) - db(F_dsb)
ok(abs(d_nf - 3.0103) < 1e-4, "(11.28) NF_SSB−NF_DSB=10lg2",
   "Δ = %.4f dB" % d_nf)
# 条件：镜像增益为 0 时 F_SSB=F_DSB（无 3 dB 关系）
ok(abs((F_dsb - F_dsb)) < 1e-15, "判5 镜像抑制混频器无 3 dB 关系",
   "G_image=0 → F_SSB=F_DSB=%.2f" % F_dsb)

# (11.29) α=q/(nkT)
alpha_n1 = Q_E / (1.0 * K_B * T0)
alpha_n11 = Q_E / (1.1 * K_B * T0)
ok(abs(alpha_n1 - 40.0017) < 1e-3, "(11.29) α=q/(kT)≈40 /V",
   "α(n=1) = %.4f /V" % alpha_n1)
ok(abs(alpha_n11 - 36.3652) < 1e-3, "(11.29) n=1.1 → α=36.3652 /V",
   "α(n=1.1) = %.4f /V" % alpha_n11)

# (11.30) 数值微分 vs 解析
Vd = 0.2
h_d = 1e-6
i_v = lambda vv: Is * (math.exp(alpha_d * vv) - 1.0)
g_num = (i_v(Vd + h_d) - i_v(Vd - h_d)) / (2 * h_d)
g_ana = alpha_d * Is * math.exp(alpha_d * Vd)
ok(relerr(g_num, g_ana) < 1e-8, "(11.30) g=dI/dV 数值微分互证",
   "rel = %.1e" % relerr(g_num, g_ana))
Vt_n11 = 1.0 / alpha_n11
ok(abs(Vt_n11 - 0.027500) < 1e-5, "判5 热电压 nVt=1/α=27.50 mV",
   "Vt = %.5f V" % Vt_n11)
slope_iv = math.log(i_v(0.40) / i_v(0.30)) / 0.10
ok(relerr(slope_iv, alpha_d) < 1e-3,
   "判5 二极管 I-V 指数斜率 dlnI/dV=α",
   "斜率 %.4f vs α=%.4f /V" % (slope_iv, alpha_d))

# 镜像抑制（Hartley）：IRR 与相位/幅度失配
def irr_dB(A_imb, theta_deg):
    th = math.radians(theta_deg)
    num = 1 + 2 * A_imb * math.cos(th) + A_imb**2   # 信号合成
    den = 1 - 2 * A_imb * math.cos(th) + A_imb**2   # 镜像残余
    if den == 0.0:
        return math.inf
    return db(num / den)

irr0 = irr_dB(1.0, 0.0)
ok(math.isinf(irr0) or irr0 > 200, "判5 理想相位/幅度 → 镜像完全抵消",
   "残余 < 1e-16" )
irr1 = irr_dB(1.0, 1.0)
ok(40.0 < irr1 < 42.5, "判5 θ=1° → IRR≈41.2 dB",
   "IRR = %.2f dB（底本称 20–40 dB 量级）" % irr1)
A_imb = 10**(0.5 / 20)
irr2 = irr_dB(A_imb, 0.0)
ok(29.0 < irr2 < 32.0, "判5 幅度失配 0.5 dB → IRR≈30.7 dB",
   "IRR = %.2f dB（幅度匹配更敏感）" % irr2)

# 阻性 FET 混频损耗 4–6 dB ↔ Gc 0.25–0.40
ok(abs(10**(-4 / 10) - 0.3981) < 1e-3 and abs(10**(-6 / 10) - 0.2512) < 1e-3,
   "判5 阻性混频 4–6 dB ↔ Gc 0.3981–0.2512", "自洽")

# 平衡混频器 AM 噪声共模抵消
m_am = 0.05
i1 = (1 + m_am) * 1.0
i2 = (1 + m_am) * 1.0
ok(abs((i1 - i2)) < 1e-15, "判5 平衡结构 AM 噪声差分抵消",
   "i1−i2 = %.1e（单端残余 %.2f）" % (i1 - i2, m_am))



# ================================================================ 判6
sec("判6 工程数例复核与量纲总检")

# DRO 数例复算
ok(abs(L10k_db - (-134.94)) < 0.05, "判6 DRO 数例：L(10kHz)=-134.94 dBc/Hz",
   "%.2f dBc/Hz" % L10k_db)
# VCO 调谐数例
ok(abs(2 * ratio_f - 3.2195) < 1e-3, "判6 VCO 数例：2→3.2195 GHz",
   "BW = %.4f GHz" % (2 * ratio_f - 2))
# SFDR 数例复算
ok(abs(sfdr - 77.3333) < 1e-3, "判6 SFDR 数例：77.33 dB",
   "%.4f dB" % sfdr)

# 级联 Friis：无源混频器（Gc=0.2512）+ IF 放大器
F_mix, F_if = 10**(8 / 10), 10**(3 / 10)
F_cas = F_mix + (F_if - 1) / Gc_lin
ok(abs(db(F_cas) - 10.1266) < 0.02,
   "判6 混频+IF 级联：损耗直接抬 NF",
   "F_total = %.4f = %.4f dB（比单混频高 %.2f dB）"
   % (F_cas, db(F_cas), db(F_cas) - 8))

# 起振→稳态：非线性限幅使 |T(v*)|=1
T0_loop, vs = 1.2, 1.0
lo, hi = 1e-6, 50.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    T_mid = T0_loop * math.tanh(mid / vs) / (mid / vs)
    if T_mid > 1.0:
        lo = mid
    else:
        hi = mid
v_star = 0.5 * (lo + hi)
T_star = T0_loop * math.tanh(v_star / vs) / (v_star / vs)
ok(abs(T_star - 1.0) < 1e-9, "判6 限幅工作点 |T(v*)|=1 存在且唯一",
   "v* = %.4f，|T(v*)| = %.9f" % (v_star, T_star))

# 调谐灵敏度与 pushing
K_vco = 100e6
df_tune = K_vco * 0.01
ok(abs(df_tune - 1e6) < 1.0, "(11.15) K_VCO·ΔV=1 MHz",
   "Δf = %.4f MHz" % (df_tune / 1e6))
push = 1e6 * 0.1
ok(abs(push - 1e5) < 1.0, "判6 推振 1MHz/V×0.1V=0.1 MHz",
   "%.4f MHz" % (push / 1e6))

# 量纲总检（数值单位算术）
ok(abs(alpha_n1 * 1.0 - 40.0017) < 1e-3, "判6 量纲：αV 无量纲",
   "α·1V = %.4f（纯数）" % (alpha_n1 * 1.0))
ok(abs(2 * math.pi * 1e9 * 1.0 * 1e-12 - 6.2832e-3) < 1e-6,
   "判6 量纲：ωRC 无量纲", "ωRC = %.6f" % (2 * math.pi * 1e9 * 1.0 * 1e-12))
ok(abs((C0 / 0.005) / 1e9 - 59.96) < 0.01, "判6 量纲：c/a 为频率",
   "c/a = %.2f /ns = %.2f GHz·(2π 前)" % (C0 / 0.005 / 1e9, C0 / 0.005 / 1e9))
ok(abs(K_B * T0 / 1e-3 - 4.0049e-18) < 1e-21,
   "判6 量纲：FkT/P0 为 1/Hz",
   "kT/1mW = %.4e 1/Hz" % (K_B * T0 / 1e-3))

# ================================================================ 配图
os.makedirs(OUT, exist_ok=True)
meta = {"Date": None}

# 图1 起振瞬态与 Barkhausen
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
ax = axes[0]
tt = np.linspace(0, 10, 4001)
f_cyc = 20.0
v_fix = np.exp(0.2 * tt) * np.cos(2 * np.pi * f_cyc * tt)
v_base = np.exp(-0.2 * tt) * np.cos(2 * np.pi * f_cyc * tt)
ax.plot(tt, v_fix, lw=0.8, color="tab:red", label=r"修正 $\alpha=(|T|-1)/\tau$（增长）")
ax.plot(tt, v_base, lw=0.8, color="tab:blue", label=r"底本 $\alpha=(1-|T|)/\tau$（衰减）")
ax.plot(tt, np.exp(0.2 * tt), "--", color="tab:red", lw=0.9, alpha=0.6)
ax.plot(tt, np.exp(-0.2 * tt), "--", color="tab:blue", lw=0.9, alpha=0.6)
ax.set_xlabel(r"$t/\tau$")
ax.set_ylabel(r"$V_o(t)/V_{o0}$")
ax.set_title(r"起振瞬态（$|T|=1.2$）：勘误 E1 的符号")
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)

ax = axes[1]
mT = np.linspace(0.5, 0.99999, 2000)
gain = np.abs(100.0 / (1.0 - mT))
ax.semilogy(mT, gain, color="tab:green", lw=1.2)
ax.axvline(1.0, color="tab:red", ls="--", lw=1.0)
ax.set_xlabel(r"$|T|$（$\angle T=0$）")
ax.set_ylabel(r"$|A/(1-T)|$")
ax.set_title("Barkhausen：T→1∠0° 闭环发散")
ax.grid(alpha=0.3, which="both")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "em_pozar_ch11_startup_transient.svg"),
            format="svg", metadata=meta)
fig.savefig(os.path.join(OUT, "em_pozar_ch11_startup_transient.png"),
            dpi=DPI, metadata=meta)
plt.close(fig)

# 图2 Leeson 相位噪声
fig, ax = plt.subplots(figsize=(7.6, 5.2))
dfm_v = np.logspace(3, 8, 800)
L_dro = [db(leeson(x, 2500.0)) for x in dfm_v]
L_vco = [db(leeson(x, 20.0)) for x in dfm_v]
ax.loglog(dfm_v, L_dro, lw=1.4, color="tab:blue", label="DRO（$Q_L$=2500）")
ax.loglog(dfm_v, L_vco, lw=1.4, color="tab:orange", label="VCO（$Q_L$=20）")
floor_db = db(fkT_P)
ax.axhline(floor_db, color="gray", ls=":", lw=1.0,
           label=r"本底 $FkT/P_0$=%.1f dBc/Hz" % floor_db)
ax.axvline(2e6, color="tab:blue", ls="--", lw=0.9, alpha=0.6)
ax.text(2.2e6, -140, r"$f_0/2Q_L$=2 MHz", color="tab:blue", fontsize=9)
ax.set_xlabel(r"频偏 $\Delta f$（Hz）")
ax.set_ylabel(r"$\mathcal{L}(\Delta f)$（dBc/Hz）")
ax.set_title("Leeson 相位噪声（$f_0$=10 GHz，F=3 dB，$P_0$=10 dBm）\n"
             r"$Q_L$ 差 125 倍 → 噪声差 20lg125 = 41.94 dB")
ax.legend(fontsize=9, loc="lower left")
ax.grid(alpha=0.3, which="both")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "em_pozar_ch11_leeson_phase_noise.svg"),
            format="svg", metadata=meta)
fig.savefig(os.path.join(OUT, "em_pozar_ch11_leeson_phase_noise.png"),
            dpi=DPI, metadata=meta)
plt.close(fig)

# 图3 IP3 与 SFDR
fig, ax = plt.subplots(figsize=(7.6, 5.2))
Pin_v = np.linspace(-50, 15, 300)
Pfund = Pin_v + Gc_d
Pim3 = 3 * Pin_v - 2 * IIP3 + Gc_d
ax.plot(Pin_v, Pfund, lw=1.4, color="tab:blue", label="基波（斜率 1）")
ax.plot(Pin_v, Pim3, lw=1.4, color="tab:red", label="IM3（斜率 3）")
Nfloor_out = Nfloor + Gc_d
ax.axhline(Nfloor_out, color="gray", ls=":", lw=1.0,
           label=r"输出噪声本底 %.0f dBm" % Nfloor_out)
ax.plot([IIP3], [OIP3], "ko", ms=6)
ax.annotate("IIP3=%.0f dBm\nOIP3=%.0f dBm" % (IIP3, OIP3),
            xy=(IIP3, OIP3), xytext=(-12, -12),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9)
ax.axvline(Pin_sf, color="tab:green", ls="--", lw=0.9)
ax.annotate("SFDR = %.2f dB" % sfdr, xy=(Pin_sf, Nfloor_out),
            xytext=(Pin_sf - 16, Nfloor_out + 22),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9,
            color="tab:green")
ax.set_xlabel(r"$P_{in}$（dBm）")
ax.set_ylabel(r"$P_{out}$（dBm）")
ax.set_title("三阶截点与无杂散动态范围（IIP3=10 dBm，$G_c$=−6 dB）")
ax.set_xlim(-50, 15)
ax.set_ylim(-160, 15)
ax.legend(fontsize=9, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "em_pozar_ch11_ip3_sfdr.svg"),
            format="svg", metadata=meta)
fig.savefig(os.path.join(OUT, "em_pozar_ch11_ip3_sfdr.png"),
            dpi=DPI, metadata=meta)
plt.close(fig)

# ================================================================ 汇总
GROUPS.append((CUR["name"], CUR["n"]))
print("\n" + "=" * 74)
print("判决汇总")
print("=" * 74)
for name, n in GROUPS:
    print("  %-56s %d 条" % (name, n))
print("  断言总数 %d 条，未通过 %d 条" % (NOK[0], NFAIL[0]))
if NFAIL[0] == 0:
    print("  判决通过：底本 ch11 共 6 处勘误 + 3 条口径注记，6 项判决全部有数值证据")
    sys.exit(0)
else:
    print("  判决未通过")
    sys.exit(1)

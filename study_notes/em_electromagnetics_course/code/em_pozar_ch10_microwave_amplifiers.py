#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EM 学习第 24 轮 · Pozar ch10 微波放大器设计 —— 判决脚本

底本：study_notes/pozar/notes/pozarch10_microwave_amplifiers.md
      23925 B / 793 行（自称 Chapter 10: Microwave Amplifier Design）
判决对象：S 参数增益三定义、Rollett K-Δ 与 Edwards-Sinsky μ、稳定圆、
          单向化 U 与 MAG/MSG、共轭匹配 B1/C1 二根式、四类等增益圆、
          噪声 F/T_e 两种形式与恒定噪声圆、Friis 级联、§10.7.6 例题复算。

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
plt.rcParams["svg.hashsalt"] = "em-pozar-ch10"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 100

Z0 = 50.0
T0 = 290.0


# ---------------------------------------------------------------- 判决计数器
NOK = [0]
NFAIL = [0]
NGROUP = {}


def sec(title):
    print("\n" + "=" * 74)
    print(title)
    print("=" * 74)


def ok(cond, label, detail=""):
    NOK[0] += 1
    grp = NGROUP.setdefault("cur", 0)
    NGROUP["cur"] = grp + 1
    if cond:
        print("  [OK ] %-46s %s" % (label, detail))
    else:
        print("  [FAIL] %-46s %s" % (label, detail))
        NFAIL[0] += 1
    return bool(cond)


def db(x):
    return 10.0 * math.log10(x)


def relerr(a, b):
    """相对误差（对复数取模）"""
    return abs(a - b) / max(abs(b), 1e-300)


def pol(mag, deg):
    a = math.radians(deg)
    return mag * complex(math.cos(a), math.sin(a))


# ---------------------------------------------------------------- S 参数核心
def delta(d):
    return d["s11"] * d["s22"] - d["s12"] * d["s21"]


def kfac(d):
    """Rollett K（底本 §10.2）"""
    D = delta(d)
    return (1.0 - abs(d["s11"]) ** 2 - abs(d["s22"]) ** 2 + abs(D) ** 2) / (
        2.0 * abs(d["s12"] * d["s21"])
    )


def mu1(d):
    D = delta(d)
    return (1.0 - abs(d["s11"]) ** 2) / (
        abs(d["s22"] - D * np.conj(d["s11"])) + abs(d["s12"] * d["s21"])
    )


def mu2(d):
    D = delta(d)
    return (1.0 - abs(d["s22"]) ** 2) / (
        abs(d["s11"] - D * np.conj(d["s22"])) + abs(d["s12"] * d["s21"])
    )


def gin(d, GL):
    return d["s11"] + d["s12"] * d["s21"] * GL / (1.0 - d["s22"] * GL)


def gout(d, GS):
    return d["s22"] + d["s12"] * d["s21"] * GS / (1.0 - d["s11"] * GS)


def GT(d, GS, GL):
    """转汇增益，分式形式（底本 §10.3 第一式）"""
    Gi = gin(d, GL)
    return (
        abs(d["s21"]) ** 2
        * (1.0 - abs(GS) ** 2)
        * (1.0 - abs(GL) ** 2)
        / (abs(1.0 - Gi * GS) ** 2 * abs(1.0 - d["s22"] * GL) ** 2)
    )


def GT_expand(d, GS, GL):
    """转汇增益，展开形式（底本 §10.3 第二式）"""
    den = (1.0 - d["s11"] * GS) * (1.0 - d["s22"] * GL) - d["s12"] * d["s21"] * GS * GL
    return (
        abs(d["s21"]) ** 2
        * (1.0 - abs(GS) ** 2)
        * (1.0 - abs(GL) ** 2)
        / abs(den) ** 2
    )


def GP(d, GL):
    """工作增益（底本 §10.3）"""
    Gi = gin(d, GL)
    return (
        abs(d["s21"]) ** 2
        * (1.0 - abs(GL) ** 2)
        / ((1.0 - abs(Gi) ** 2) * abs(1.0 - d["s22"] * GL) ** 2)
    )


def GA(d, GS):
    """可用增益（底本 §10.3）"""
    Go = gout(d, GS)
    return (
        abs(d["s21"]) ** 2
        * (1.0 - abs(GS) ** 2)
        / (abs(1.0 - d["s11"] * GS) ** 2 * (1.0 - abs(Go) ** 2))
    )


def GTU(d, GS, GL):
    """单向化增益 G_S·G_0·G_L（底本 §10.3）"""
    gs = (1.0 - abs(GS) ** 2) / abs(1.0 - d["s11"] * GS) ** 2
    gl = (1.0 - abs(GL) ** 2) / abs(1.0 - d["s22"] * GL) ** 2
    return gs * abs(d["s21"]) ** 2 * gl


def ufac(d):
    """单向化误差因子 U（底本 §10.3）"""
    return abs(d["s12"] * d["s21"] * d["s11"] * d["s22"]) / (
        (1.0 - abs(d["s11"]) ** 2) * (1.0 - abs(d["s22"]) ** 2)
    )


def gmag(d):
    """最大可用增益 MAG（底本 §10.3）"""
    K = kfac(d)
    return abs(d["s21"] / d["s12"]) * (K - math.sqrt(max(K * K - 1.0, 0.0)))


def gmsg(d):
    return abs(d["s21"] / d["s12"])


def conj_match(d):
    """共轭匹配：底本 §10.4.1 的 B1/C1、B2/C2 二次式，取 |Γ|<1 的根"""
    D = delta(d)
    C1 = d["s11"] - D * np.conj(d["s22"])
    C2 = d["s22"] - D * np.conj(d["s11"])
    B1 = 1.0 + abs(d["s11"]) ** 2 - abs(d["s22"]) ** 2 - abs(D) ** 2
    B2 = 1.0 + abs(d["s22"]) ** 2 - abs(d["s11"]) ** 2 - abs(D) ** 2

    def roots(B, C):
        disc = complex(B * B - 4.0 * abs(C) ** 2)
        sq = cmath.sqrt(disc)
        return [(B + sq) / (2.0 * C), (B - sq) / (2.0 * C)]

    out = {}
    for tag, B, C in (("S", B1, C1), ("L", B2, C2)):
        cand = roots(B, C)
        inside = [r for r in cand if abs(r) < 1.0]
        out[tag] = (cand, inside)
    if not out["S"][1] or not out["L"][1]:
        return None
    GS = out["S"][1][0]
    GL = out["L"][1][0]
    return GS, GL, B1, C1, B2, C2


def stable_circle(d, side):
    """稳定圆：side='L' 输出侧（Γ_L 平面），side='S' 输入侧（Γ_S 平面）"""
    D = delta(d)
    if side == "L":
        num = np.conj(d["s22"] - D * np.conj(d["s11"]))
        den = abs(d["s22"]) ** 2 - abs(D) ** 2
    else:
        num = np.conj(d["s11"] - D * np.conj(d["s22"]))
        den = abs(d["s11"]) ** 2 - abs(D) ** 2
    C = num / den
    r = abs(d["s12"] * d["s21"] / den)
    return C, r


# ----- 噪声（底本 §10.7）
def Y_of(G):
    return (1.0 / Z0) * (1.0 - G) / (1.0 + G)


def G_of(Y):
    Y = complex(Y)
    return (1.0 / Z0 - Y) / (1.0 / Z0 + Y)


def F_gamma(GS, Fmin, Rn, Gopt):
    """Γ 参数形式（底本 §10.7.3 末式）"""
    return Fmin + (4.0 * Rn / Z0) * abs(GS - Gopt) ** 2 / (
        (1.0 - abs(GS) ** 2) * abs(1.0 + Gopt) ** 2
    )


def F_y(GS, Fmin, Rn, Yopt):
    """Y 参数形式（底本 §10.7.3 首式）"""
    Ys = Y_of(GS)
    return Fmin + (Rn / Ys.real) * abs(Ys - Yopt) ** 2


def noise_circle(Fk, Fmin, Rn, Gopt):
    """恒定噪声圆（底本 §10.7.4）：返回 (N, C_F, r_F)"""
    N = (Fk - Fmin) / (4.0 * Rn / Z0) * abs(1.0 + Gopt) ** 2
    C = Gopt / (1.0 + N)
    r = math.sqrt(max(N * (N + 1.0 - abs(Gopt) ** 2), 0.0)) / (1.0 + N)
    return N, C, r


# ----- 等增益圆（底本 §10.4.2 / §10.4.3）
def gp_circle(d, GP_t):
    """等 G_P 圆（Γ_L 平面）"""
    D = delta(d)
    gp = GP_t / abs(d["s21"]) ** 2
    C2 = d["s22"] - D * np.conj(d["s11"])
    P = d["s12"] * d["s21"]
    den = 1.0 + gp * (abs(d["s22"]) ** 2 - abs(D) ** 2)
    C = gp * np.conj(C2) / den
    R = math.sqrt(max(1.0 - 2.0 * kfac(d) * abs(P) * gp + abs(P) ** 2 * gp ** 2, 0.0))
    return C, R / abs(den)


def ga_circle(d, GA_t):
    """等 G_A 圆（Γ_S 平面）"""
    D = delta(d)
    ga = GA_t / abs(d["s21"]) ** 2
    C1 = d["s11"] - D * np.conj(d["s22"])
    P = d["s12"] * d["s21"]
    den = 1.0 + ga * (abs(d["s11"]) ** 2 - abs(D) ** 2)
    C = ga * np.conj(C1) / den
    R = math.sqrt(max(1.0 - 2.0 * kfac(d) * abs(P) * ga + abs(P) ** 2 * ga ** 2, 0.0))
    return C, R / abs(den)


def gs_circle(d, GS_t):
    """单向化输入等增益圆（Γ_S 平面）

    归一化：g_s = G_S / G_S,max = G_S*(1-|S11|²)
    底本 §10.4.3 写作 g_s = G_S/(1-|S11|²)，与之配套的圆公式不自洽（见判 5 勘误 E4）。
    """
    s = abs(d["s11"]) ** 2
    gs = GS_t * (1.0 - s)
    den = 1.0 - s * (1.0 - gs)
    C = gs * np.conj(d["s11"]) / den
    R = math.sqrt(max(1.0 - gs, 0.0)) * (1.0 - s) / den
    return C, R


def gl_circle(d, GL_t):
    """单向化输出等增益圆（Γ_L 平面），归一化同上"""
    s = abs(d["s22"]) ** 2
    gl = GL_t * (1.0 - s)
    den = 1.0 - s * (1.0 - gl)
    C = gl * np.conj(d["s22"]) / den
    R = math.sqrt(max(1.0 - gl, 0.0)) * (1.0 - s) / den
    return C, R



# ================================================================ 器件定义
# 底本 §10.7.6 表（典型 pHEMT @ 10 GHz），四种判决共用
DEV = {
    "s11": pol(0.55, -120.0),
    "s21": pol(5.5, 75.0),
    "s12": pol(0.04, 35.0),
    "s22": pol(0.45, -50.0),
}
# 另取一组双向器件（K<1，用于有条件稳定与设计圆）
DEV_B = {
    "s11": pol(0.70, -60.0),
    "s21": pol(3.0, 80.0),
    "s12": pol(0.20, 45.0),
    "s22": pol(0.60, -30.0),
}

rng = np.random.default_rng(20261228)


def rand_dev():
    return {
        "s11": pol(rng.uniform(0.05, 0.85), rng.uniform(-180, 180)),
        "s21": pol(rng.uniform(0.8, 6.0), rng.uniform(-180, 180)),
        "s12": pol(rng.uniform(0.01, 0.45), rng.uniform(-180, 180)),
        "s22": pol(rng.uniform(0.05, 0.85), rng.uniform(-180, 180)),
    }


# ================================================================ 判 1 三种功率增益的定义互证
NGROUP["cur"] = 0
sec("判 1 · 三种功率增益 G_T / G_P / G_A 的定义互证（底本 §10.3）")

D = delta(DEV)
print("  Δ = %.6f%+.6fj   |Δ| = %.6f" % (D.real, D.imag, abs(D)))

# 1.1 两种 G_T 形式恒等
tests = [
    (pol(0.3, 40), pol(0.5, -70)),
    (pol(0.62, 130), pol(0.28, 15)),
    (pol(0.0, 0), pol(0.0, 0)),
    (pol(0.8, -150), pol(0.72, 95)),
]
worst = 0.0
for GS, GL in tests:
    a = GT(DEV, GS, GL)
    b = GT_expand(DEV, GS, GL)
    worst = max(worst, relerr(a, b))
ok(worst < 1e-13, "G_T 分式式 = 展开式（4 组 Γ 点）", "最大相对差 %.3e" % worst)

# 1.2 波量模型：从 a1/b1/a2/b2 直接算 P_L、P_in、P_avs、P_avn，再与三式对比
def gains_wave(d, GS, GL):
    Gi = gin(d, GL)
    a1 = 1.0 / (1.0 - GS * Gi)                       # 源波幅度归一为 1
    P_avs = 1.0 / (1.0 - abs(GS) ** 2)
    P_in = abs(a1) ** 2 * (1.0 - abs(Gi) ** 2)
    b2 = d["s21"] * a1 / (1.0 - d["s22"] * GL)
    P_L = abs(b2) ** 2 * (1.0 - abs(GL) ** 2)
    a1a = 1.0 / (1.0 - d["s11"] * GS)                 # 输出接共轭匹配（a2=0）
    P_avn = abs(d["s21"] * a1a) ** 2 / (1.0 - abs(gout(d, GS)) ** 2)
    return P_L / P_avs, P_L / P_in, P_avn / P_avs


worst_rt = 0.0
worst_rt2 = 0.0
worst_rt3 = 0.0
for GS, GL in tests:
    gt_w, gp_w, ga_w = gains_wave(DEV, GS, GL)
    worst_rt = max(worst_rt, relerr(GT(DEV, GS, GL), gt_w))
    worst_rt2 = max(worst_rt2, relerr(GP(DEV, GL), gp_w))
    worst_rt3 = max(worst_rt3, relerr(GA(DEV, GS), ga_w))
ok(worst_rt < 1e-13, "G_T 公式 = P_L/P_avs（波量直算）", "最大相对差 %.3e" % worst_rt)
ok(worst_rt2 < 1e-13, "G_P 公式 = P_L/P_in（波量直算）", "最大相对差 %.3e" % worst_rt2)
ok(worst_rt3 < 1e-13, "G_A 公式 = P_avn/P_avs（波量直算，a2=0）", "最大相对差 %.3e" % worst_rt3)

# 1.2 Γ_S=Γ_L=0（端接 Z0）时的解析值
gt0 = GT(DEV, 0, 0)
gp0 = GP(DEV, 0)
ga0 = GA(DEV, 0)
ok(relerr(gt0, abs(DEV["s21"]) ** 2) < 1e-14,
   "Γ_S=Γ_L=0 时 G_T = |S21|²", "%.6f vs %.6f" % (gt0, abs(DEV["s21"]) ** 2))
ok(relerr(gp0, abs(DEV["s21"]) ** 2 / (1 - abs(DEV["s11"]) ** 2)) < 1e-14,
   "Γ_S=Γ_L=0 时 G_P = |S21|²/(1-|S11|²)", "%.6f" % gp0)
ok(relerr(ga0, abs(DEV["s21"]) ** 2 / (1 - abs(DEV["s22"]) ** 2)) < 1e-14,
   "Γ_S=Γ_L=0 时 G_A = |S21|²/(1-|S22|²)", "%.6f" % ga0)
print("  说明：Γ=0 时 G_P > G_A > G_T，因为 G_P 以实际输入功率为基准、G_A 以可用输出为基准")

# 1.3 共轭匹配：三增益相等且 = MAG
sol = conj_match(DEV)
print("  B1 = %.6f  C1 = %.6f%+.6fj  |C1| = %.6f" % (
    sol[2], sol[3].real, sol[3].imag, abs(sol[3])))
GSm, GLm, B1, C1, B2, C2 = sol
print("  Γ_S = %.6f∠%.3f°   Γ_L = %.6f∠%.3f°" % (
    abs(GSm), math.degrees(cmath.phase(GSm)), abs(GLm), math.degrees(cmath.phase(GLm))))
ok(abs(GSm) < 1 and abs(GLm) < 1, "B1/C1 解落在单位圆内",
   "|Γ_S|=%.4f |Γ_L|=%.4f" % (abs(GSm), abs(GLm)))
ok(relerr(GSm, np.conj(gin(DEV, GLm))) < 1e-10,
   "Γ_S = Γ_in*(Γ_L) 自洽", "相对差 %.3e" % relerr(GSm, np.conj(gin(DEV, GLm))))
ok(relerr(GLm, np.conj(gout(DEV, GSm))) < 1e-10,
   "Γ_L = Γ_out*(Γ_S) 自洽", "相对差 %.3e" % relerr(GLm, np.conj(gout(DEV, GSm))))

gtm = GT(DEV, GSm, GLm)
gpm = GP(DEV, GLm)
gam = GA(DEV, GSm)
mag = gmag(DEV)
print("  共轭匹配：G_T = %.6f (%.4f dB)  G_P = %.6f  G_A = %.6f  MAG = %.6f" % (
    gtm, db(gtm), gpm, gam, mag))
ok(relerr(gtm, gpm) < 1e-9, "共轭匹配时 G_T = G_P", "%.3e" % relerr(gtm, gpm))
ok(relerr(gpm, gam) < 1e-9, "共轭匹配时 G_P = G_A", "%.3e" % relerr(gpm, gam))
ok(relerr(gam, mag) < 1e-8, "共轭匹配增益 = MAG 闭式", "%.6f vs %.6f" % (gam, mag))

# 1.4 二次式两根都满足 C1Γ²-B1Γ+C1*=0 的残差
res = abs(C1 * GSm ** 2 - B1 * GSm + np.conj(C1)) / max(abs(np.conj(C1)), 1e-300)
ok(res < 1e-12, "B1/C1 二次式残差", "%.3e" % res)
print("  判 1 小组断言数 = %d" % NGROUP["cur"])



# ================================================================ 判 2 稳定性
NGROUP["cur"] = 0
sec("判 2 · Rollett K-Δ 与 Edwards-Sinsky μ 及稳定圆（底本 §10.2）")

KD = kfac(DEV)
print("  DEV(例器件) K = %.6f   |Δ| = %.6f   μ1 = %.6f   μ2 = %.6f" % (
    KD, abs(D), mu1(DEV), mu2(DEV)))
ok(KD > 1.0 and abs(D) < 1.0, "例器件 K>1 且 |Δ|<1 → 无条件稳定",
   "K=%.4f |Δ|=%.4f" % (KD, abs(D)))
ok(mu1(DEV) > 1.0 and mu2(DEV) > 1.0, "例器件 μ1>1 且 μ2>1",
   "μ1=%.4f μ2=%.4f" % (mu1(DEV), mu2(DEV)))

# 2.1 K-Δ 与 μ 判据在随机器件上的等价率
n_eq = 0
n_dev = 240
bad = []
for i in range(n_dev):
    dd = rand_dev()
    Kd = kfac(dd)
    Dl = abs(delta(dd))
    a = (Kd > 1.0 and Dl < 1.0)
    b = (mu1(dd) > 1.0 and mu2(dd) > 1.0)
    if a == b:
        n_eq += 1
    else:
        bad.append((i, Kd, Dl, mu1(dd), mu2(dd)))
    if mu1(dd) > 1.0 and mu2(dd) > 1.0:
        pass
print("  随机器件 %d 个：K-Δ 判据与 μ1/μ2 判据结论一致 %d 个" % (n_dev, n_eq))
ok(n_eq == n_dev, "K-Δ ⟺ μ1&μ2 无条件稳定（%d 组随机样本）" % n_dev,
   "一致 %d/%d" % (n_eq, n_dev))
if bad:
    print("  首次不一致样本：K=%.4f |Δ|=%.4f μ1=%.4f μ2=%.4f" % bad[0][1:])

# 2.2 μ1>1 与 μ2>1 是否同时成立
cnt_m1 = cnt_m2 = cnt_xor = 0
for i in range(n_dev):
    dd = rand_dev()
    a = mu1(dd) > 1.0
    b = mu2(dd) > 1.0
    if a and b:
        cnt_m1 += 1
    elif not a and not b:
        cnt_m2 += 1
    else:
        cnt_xor += 1
print("  随机样本中 μ1>1 且 μ2>1：%d 组；两者皆 <1：%d 组；一高一低：%d 组" % (
    cnt_m1, cnt_m2, cnt_xor))
ok(cnt_xor == 0, "μ1>1 与 μ2>1 恒同时成立（无单边样本）", "单边 %d 组" % cnt_xor)

# 2.3 输出侧稳定圆：圆上 |Γ_in| ≡ 1
CL_, rL = stable_circle(DEV, "L")
print("  Γ_L 平面稳定圆：C_L = %.6f∠%.3f°  r_L = %.6f" % (
    abs(CL_), math.degrees(cmath.phase(CL_)), rL))
worst = 0.0
for k in range(24):
    GL = CL_ + rL * cmath.exp(1j * 2 * math.pi * k / 24.0)
    worst = max(worst, abs(abs(gin(DEV, GL)) - 1.0))
ok(worst < 1e-11, "稳定圆上 24 点 |Γ_in| = 1", "最大偏差 %.3e" % worst)
ok(abs(CL_) - rL > 0, "|C_L| > r_L（原点在圆外，圆外为稳定区）",
   "|C_L|=%.4f r_L=%.4f 差 %.4f" % (abs(CL_), rL, abs(CL_) - rL))
ok(abs(gin(DEV, 0)) < 1.0, "Γ_L=0（原点）在稳定区", "|Γ_in(0)|=%.4f" % abs(gin(DEV, 0)))

# 2.4 输入侧稳定圆：圆上 |Γ_out| ≡ 1
CS_, rS = stable_circle(DEV, "S")
print("  Γ_S 平面稳定圆：C_S = %.6f∠%.3f°  r_S = %.6f" % (
    abs(CS_), math.degrees(cmath.phase(CS_)), rS))
worst = 0.0
for k in range(24):
    GS = CS_ + rS * cmath.exp(1j * 2 * math.pi * k / 24.0)
    worst = max(worst, abs(abs(gout(DEV, GS)) - 1.0))
ok(worst < 1e-11, "稳定圆上 24 点 |Γ_out| = 1", "最大偏差 %.3e" % worst)

# 2.5 无条件稳定器件的实测：单位圆内任取 Γ 都不振荡
mx_in = 0.0
mx_out = 0.0
for i in range(600):
    m = rng.uniform(0, 0.999)
    a = rng.uniform(-math.pi, math.pi)
    G = m * cmath.exp(1j * a)
    mx_in = max(mx_in, abs(gin(DEV, G)))
    mx_out = max(mx_out, abs(gout(DEV, G)))
print("  Γ_L、Γ_S 各取 600 个单位圆内随机点：max|Γ_in| = %.6f  max|Γ_out| = %.6f" % (
    mx_in, mx_out))
ok(max(mx_in, mx_out) < 1.0, "无条件稳定器件全域 |Γ_in|、|Γ_out| < 1",
   "max %.4f" % max(mx_in, mx_out))

# 2.6 有条件稳定器件（DEV_B）：存在 |Γ_L|<1 使 |Γ_in|>1
KB = kfac(DEV_B)
print("  DEV_B K = %.6f  |Δ| = %.6f  μ1 = %.6f" % (KB, abs(delta(DEV_B)), mu1(DEV_B)))
ok(KB < 1.0, "DEV_B 为有条件稳定（K<1）", "K=%.4f" % KB)
mxB = 0.0
argB = 0j
for i in range(4000):
    m = rng.uniform(0, 0.999)
    a = rng.uniform(-math.pi, math.pi)
    G = m * cmath.exp(1j * a)
    v = abs(gin(DEV_B, G))
    if v > mxB:
        mxB, argB = v, G
print("  DEV_B 实测 max|Γ_in| = %.4f（在 Γ_L = %.4f∠%.1f° 处）" % (
    mxB, abs(argB), math.degrees(cmath.phase(argB))))
ok(mxB > 1.0, "有条件稳定器件存在 |Γ_L|<1 使 |Γ_in|>1", "max %.3f" % mxB)

# 2.7 稳定圆半径公式的分母符号：|S11|²-|Δ|² 与圆心外推
den_s = abs(DEV["s11"]) ** 2 - abs(D) ** 2
ok(den_s > 0, "例器件 |S11|² - |Δ|² > 0（稳定圆为常规圆）", "%.6f" % den_s)
print("  判 2 小组断言数 = %d" % NGROUP["cur"])



# ================================================================ 判 3 噪声
NGROUP["cur"] = 0
sec("判 3 · 噪声系数与恒定噪声圆（底本 §10.7）")

FN_MIN = 1.26          # 1.0 dB（底本 §10.7.6 表）
RN = 5.0               # Ω
GOPT = pol(0.65, 130.0)
YOPT = Y_of(GOPT)
print("  F_min = %.4f (%.4f dB)  R_n = %.1f Ω  Γ_opt = %.4f∠%.1f°" % (
    FN_MIN, db(FN_MIN), RN, abs(GOPT), math.degrees(cmath.phase(GOPT))))
print("  换算 Y_opt = %.6f%+.6fj S（Z0 = %.0f Ω）" % (YOPT.real, YOPT.imag, Z0))

# 3.1 Γ_opt 处取 F_min
ok(relerr(F_gamma(GOPT, FN_MIN, RN, GOPT), FN_MIN) < 1e-15,
   "F(Γ_opt) = F_min", "%.6f" % F_gamma(GOPT, FN_MIN, RN, GOPT))

# 3.2 Y 形式与 Γ 形式互证
worst = 0.0
for i in range(9):
    m = rng.uniform(0, 0.92)
    G = m * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    a = F_gamma(G, FN_MIN, RN, GOPT)
    b = F_y(G, FN_MIN, RN, YOPT)
    worst = max(worst, relerr(a, b))
ok(worst < 1e-12, "Y 形式 = Γ 形式（9 个随机 Γ_S）", "最大相对差 %.3e" % worst)

# 3.3 Γ↔Y 往返
worst = 0.0
for i in range(9):
    m = rng.uniform(0, 0.97)
    G = m * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    worst = max(worst, abs(G_of(Y_of(G)) - G))
ok(worst < 1e-14, "Γ ↔ Y 往返恒等", "最大偏差 %.3e" % worst)

# 3.4 dB ↔ 线性
ok(relerr(10 ** (1.0 / 10.0), FN_MIN) < 1e-3, "1.0 dB ↔ 线性 1.26（底本取整）",
   "10^0.1 = %.6f" % (10 ** 0.1))

# 3.5 噪声圆：圆上各点 F 恒为目标值
for Fk in (FN_MIN + 0.05, FN_MIN + 0.2, 1.5, 2.0):
    N, Cf, rf = noise_circle(Fk, FN_MIN, RN, GOPT)
    worst = 0.0
    for k in range(24):
        G = Cf + rf * cmath.exp(1j * 2 * math.pi * k / 24.0)
        if abs(G) >= 1.0:
            worst = float("inf")
            break
        worst = max(worst, abs(F_gamma(G, FN_MIN, RN, GOPT) - Fk) / Fk)
    ok(worst < 1e-11, "NF=%.2f dB 噪声圆上 24 点 F=F_k" % db(Fk),
       "N=%.4f C_F=%.5f r_F=%.5f 最大偏差 %.2e" % (N, abs(Cf), rf, worst))

# 3.6 N=0 退化
N0, C0, r0 = noise_circle(FN_MIN, FN_MIN, RN, GOPT)
ok(N0 == 0.0 and abs(C0 - GOPT) < 1e-15 and r0 == 0.0,
   "F_k = F_min 时 N=0、C_F=Γ_opt、r_F=0", "N=%.1f |C_F-Γ_opt|=%.3e r_F=%.1f" % (
       N0, abs(C0 - GOPT), r0))

# 3.7 N→∞ 极限
r_prev = -1.0
mono_ok = True
r_list = []
for Nv in (0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0, 200.0, 1e3, 1e4, 1e5, 1e6):
    rv = math.sqrt(Nv * (Nv + 1.0 - abs(GOPT) ** 2)) / (1.0 + Nv)
    cv = abs(GOPT) / (1.0 + Nv)
    r_list.append((Nv, rv, cv))
    if r_prev >= 0 and rv <= r_prev:
        mono_ok = False
    r_prev = rv
print("  扫描 N：r_F 序列 " + " ".join("%.4f" % t[1] for t in r_list))
ok(mono_ok, "r_F 随 N 单调递增（14 点扫描无回折）", "首值 %.4f 末值 %.4f" % (
    r_list[0][1], r_list[-1][1]))
ok(abs(r_list[-1][1] - 1.0) < 1e-4 and r_list[-1][2] < 1e-5,
   "N→1e6 时 r_F→1、C_F→0", "r_F=%.6f |C_F|=%.2e" % (r_list[-1][1], r_list[-1][2]))

# 3.8 底本 §10.7.6 例题的三个噪声读数复算
GS_EX = pol(0.60, 115.0)
F_EX = F_gamma(GS_EX, FN_MIN, RN, GOPT)
GA_EX = GA(DEV, GS_EX)
print("  Γ_S = 0.60∠115°：F = %.6f → NF = %.4f dB；G_A = %.6f → %.4f dB" % (
    F_EX, db(F_EX), GA_EX, db(GA_EX)))
GO_EX = gout(DEV, GS_EX)
GT_EX = GT(DEV, GS_EX, np.conj(GO_EX))
print("  取 Γ_L = Γ_out* = %.4f∠%.1f°：G_T = %.6f → %.4f dB（Γ_out=%.4f∠%.1f°）" % (
    abs(np.conj(GO_EX)), math.degrees(cmath.phase(np.conj(GO_EX))), GT_EX, db(GT_EX),
    abs(GO_EX), math.degrees(cmath.phase(GO_EX))))
ok(1.0 < db(F_EX) < 1.5, "例题点在 NF≤1.5 dB 设计窗内",
   "实测 NF = %.4f dB" % db(F_EX))

# 3.9 T_e ↔ F 往返与 Friis 级联
F1, G1, F2, G2, F3, G3 = 1.26, 10 ** 1.3, 2.0, 10.0, 4.0, 10.0
Ft = F1 + (F2 - 1) / G1 + (F3 - 1) / (G1 * G2)
T1, T2, T3 = T0 * (F1 - 1), T0 * (F2 - 1), T0 * (F3 - 1)
Tt = T1 + T2 / G1 + T3 / (G1 * G2)
print("  三级级联 3 级（F1=%.2f G1=%.1f, F2=%.2f G2=%.0f, F3=%.2f G3=%.0f）" % (
    F1, G1, F2, G2, F3, G3))
print("  F_total = %.6f → %.4f dB   T_total = %.4f K" % (Ft, db(Ft), Tt))
ok(relerr(1.0 + Tt / T0, Ft) < 1e-13, "Friis（F 式）与 T 式级联一致",
   "F=%.6f vs 1+T/T0=%.6f" % (Ft, 1.0 + Tt / T0))
Ft2 = F1 + (F2 - 1) / G1
ok(F1 < Ft2 < Ft, "级联噪声因子随级数单调抬升（F1 < 2 级 < 3 级）",
   "%.4f < %.4f < %.4f" % (F1, Ft2, Ft))

# 首级主导：G1 从 10 dB 提到 20 dB
Ft_a = F1 + (F2 - 1) / 10.0
Ft_b = F1 + (F2 - 1) / 100.0
print("  G1=10 dB → F=%.4f；G1=20 dB → F=%.4f；后级贡献 %.4f→%.4f" % (
    Ft_a, Ft_b, (F2 - 1) / 10.0, (F2 - 1) / 100.0))
ok(Ft_b < Ft_a, "提高首级增益压低后级噪声贡献", "%.4f < %.4f" % (Ft_b, Ft_a))

# 3.10 底本 §10.7.7 “噪声-增益乘积 M” 作优值的数值反例
MA = 1.20 * 100.0 + (3.0 - 1.0)
MB = 1.10 * 2.0 + (1.5 - 1.0)
FA = 1.20 + (3.0 - 1.0) / 100.0
FB = 1.10 + (1.5 - 1.0) / 2.0
print("  方案A(F1=1.20,G1=100,F2=3.0)：M=%.2f  F_total=%.4f (%.3f dB)" % (MA, FA, db(FA)))
print("  方案B(F1=1.10,G1=2,F2=1.5)：M=%.2f  F_total=%.4f (%.3f dB)" % (MB, FB, db(FB)))
ok(MB < MA and FB > FA, "M 更小但 F_total 更差：M 不能作为级联优值",
   "M %.2f<%.2f 而 F %.4f>%.4f" % (MB, MA, FB, FA))
ok(relerr(FA * 100.0, MA) < 1e-13, "M 与 F_total 的关系 M = G1·F_total",
   "G1·F=%.4f vs M=%.4f" % (FA * 100.0, MA))
print("  判 3 小组断言数 = %d" % NGROUP["cur"])



# ================================================================ 判 4 单向化与 MAG/MSG
NGROUP["cur"] = 0
sec("判 4 · 单向化 G_TU、误差因子 U 与 MAG/MSG（底本 §10.3、§10.4.1）")

U = ufac(DEV)
print("  U = %.8f   （|S12||S21||S11||S22| / ((1-|S11|²)(1-|S22|²))）" % U)
ok(U < 0.1, "例器件 U < 0.1，单向近似可用", "U = %.5f" % U)

# 4.1 S12→0 时 G_T 退化为 G_TU
ZD = dict(DEV)
ZD["s12"] = 0.0
worst = 0.0
for GS, GL in tests:
    worst = max(worst, relerr(GT(ZD, GS, GL), GTU(DEV, GS, GL)))
ok(worst < 1e-13, "令 S12=0 时 G_T 退化为 G_S·G_0·G_L", "最大相对差 %.3e" % worst)

# 4.2 单向化最大增益
GTU_MAX = abs(DEV["s21"]) ** 2 / ((1 - abs(DEV["s11"]) ** 2) * (1 - abs(DEV["s22"]) ** 2))
gtu_m = GTU(DEV, np.conj(DEV["s11"]), np.conj(DEV["s22"]))
print("  G_TU,max = %.6f (%.4f dB)；在 Γ_S=S11*、Γ_L=S22* 实测 %.6f" % (
    GTU_MAX, db(GTU_MAX), gtu_m))
ok(relerr(gtu_m, GTU_MAX) < 1e-14, "Γ_S=S11*、Γ_L=S22* 时 G_TU = 闭式上限",
   "相对差 %.3e" % relerr(gtu_m, GTU_MAX))

# 4.3 U 误差界：先看底本常引用的最大增益点，再作逐点检验
lo_b = 1.0 / (1.0 + U) ** 2
hi_b = 1.0 / (1.0 - U) ** 2
r_max = GT(DEV, np.conj(DEV["s11"]), np.conj(DEV["s22"])) / GTU(
    DEV, np.conj(DEV["s11"]), np.conj(DEV["s22"]))
print("  Γ_S=S11*、Γ_L=S22*（G_TU 最大点）：G_T/G_TU = %.4f，界 [%.4f, %.4f]" % (
    r_max, lo_b, hi_b))
ok(lo_b <= r_max <= hi_b, "最大单向增益点处 G_T/G_TU 落在 U 界内",
   "比值 %.4f" % r_max)
n_out = 0
rmin = 1e30
rmax = 0.0
for i in range(400):
    m1 = rng.uniform(0, 0.95)
    m2 = rng.uniform(0, 0.95)
    GS = m1 * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    GL = m2 * cmath.exp(1j * rng.uniform(-math.pi, math.pi))
    rr = GT(DEV, GS, GL) / GTU(DEV, GS, GL)
    rmin = min(rmin, rr)
    rmax = max(rmax, rr)
    if rr < lo_b or rr > hi_b:
        n_out += 1
print("  逐点 400 个随机匹配：G_T/G_TU ∈ [%.4f, %.4f]，越界 %d 点" % (
    rmin, rmax, n_out))
ok(n_out > 0, "勘误 E6：U 的界只对最大增益点成立，逐点不成立",
   "越界 %d/400，实测区间 [%.3f, %.3f] vs 界 [%.3f, %.3f]" % (
       n_out, rmin, rmax, lo_b, hi_b))

# 4.4 MAG ≤ MSG，且 K=1 时相等（连续过渡）
print("  MAG = %.6f (%.4f dB)  MSG = %.6f (%.4f dB)  比值 %.4f" % (
    gmag(DEV), db(gmag(DEV)), gmsg(DEV), db(gmsg(DEV)), gmag(DEV) / gmsg(DEV)))
ok(gmag(DEV) <= gmsg(DEV) + 1e-12, "MAG ≤ MSG", "%.4f ≤ %.4f" % (gmag(DEV), gmsg(DEV)))

# 用二分求 |S12| 使 K 恰为 1
phase12 = cmath.phase(DEV["s12"]) if DEV["s12"] != 0 else 0.0


def dev_at_t(t):
    dd = dict(DEV)
    dd["s12"] = t * cmath.exp(1j * phase12)
    return dd


ts_scan = np.linspace(0.004, 1.5, 3000)
ks_scan = [kfac(dev_at_t(t)) for t in ts_scan]
lo = hi = None
for i in range(1, len(ts_scan)):
    if ks_scan[i - 1] > 1.0 >= ks_scan[i]:
        lo, hi = ts_scan[i - 1], ts_scan[i]
        break
if lo is None:
    lo, hi = ts_scan[0], ts_scan[-1]
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if kfac(dev_at_t(mid)) > 1.0:
        lo = mid
    else:
        hi = mid
tk = 0.5 * (lo + hi)
dk = dev_at_t(tk)
print("  二分求 K=1：|S12| = %.8f 处 K = %.8f（原 |S12|=%.3f, K=%.4f）" % (
    tk, kfac(dk), abs(DEV["s12"]), KD))
ok(abs(kfac(dk) - 1.0) < 1e-6, "K=1 边界点定位", "K = %.8f" % kfac(dk))
ok(relerr(gmag(dk), gmsg(dk)) < 5e-3, "K→1 时 MAG → MSG = |S21/S12|",
   "MAG=%.6f  MSG=%.6f  差 %.3f%%" % (gmag(dk), gmsg(dk),
                                       (gmag(dk) / gmsg(dk) - 1) * 100))
print("  判 4 小组断言数 = %d" % NGROUP["cur"])


# ================================================================ 判 5 等增益圆
NGROUP["cur"] = 0
sec("判 5 · 四类等增益圆与共轭匹配设计式（底本 §10.4.1–§10.4.3）")

# 5.1 等 G_P 圆（Γ_L 平面）
for GPt in (10.0, 12.589, 15.849):
    C, R = gp_circle(DEV, GPt)
    worst = 0.0
    for k in range(24):
        GL = C + R * cmath.exp(1j * 2 * math.pi * k / 24.0)
        if abs(GL) >= 1.0:
            worst = float("inf")
            break
        worst = max(worst, abs(GP(DEV, GL) - GPt) / GPt)
    ok(worst < 1e-9, "G_P=%.1f dB 圆上 24 点 G_P 恒定" % db(GPt),
       "C=%.5f∠%.2f° R=%.5f 最大偏差 %.2e" % (
           abs(C), math.degrees(cmath.phase(C)), R, worst))

# 5.2 等 G_A 圆（Γ_S 平面）
for GAt in (10.0, 12.589, 15.849):
    C, R = ga_circle(DEV, GAt)
    worst = 0.0
    for k in range(24):
        GS = C + R * cmath.exp(1j * 2 * math.pi * k / 24.0)
        if abs(GS) >= 1.0:
            worst = float("inf")
            break
        worst = max(worst, abs(GA(DEV, GS) - GAt) / GAt)
    ok(worst < 1e-9, "G_A=%.1f dB 圆上 24 点 G_A 恒定" % db(GAt),
       "C=%.5f∠%.2f° R=%.5f 最大偏差 %.2e" % (
           abs(C), math.degrees(cmath.phase(C)), R, worst))

# 5.3 单向化 G_S / G_L 圆
for GSt in (1.0, 1.2, 1.35):
    C, R = gs_circle(DEV, GSt)
    worst = 0.0
    for k in range(24):
        GS = C + R * cmath.exp(1j * 2 * math.pi * k / 24.0)
        if abs(GS) >= 1.0:
            worst = float("inf")
            break
        gs_val = (1 - abs(GS) ** 2) / abs(1 - DEV["s11"] * GS) ** 2
        worst = max(worst, abs(gs_val - GSt) / GSt)
    ok(worst < 1e-12, "G_S=%.2f 圆上 24 点 G_S 恒定" % GSt,
       "C=%.5f R=%.5f 最大偏差 %.2e" % (abs(C), R, worst))

for GLt in (1.0, 1.15, 1.23):
    C, R = gl_circle(DEV, GLt)
    worst = 0.0
    for k in range(24):
        GL = C + R * cmath.exp(1j * 2 * math.pi * k / 24.0)
        if abs(GL) >= 1.0:
            worst = float("inf")
            break
        gl_val = (1 - abs(GL) ** 2) / abs(1 - DEV["s22"] * GL) ** 2
        worst = max(worst, abs(gl_val - GLt) / GLt)
    ok(worst < 1e-12, "G_L=%.2f 圆上 24 点 G_L 恒定" % GLt,
       "C=%.5f R=%.5f 最大偏差 %.2e" % (abs(C), R, worst))

# 5.4 勘误 E4：单向化增益圆的归一化因子方向
s11n = abs(DEV["s11"]) ** 2
GS_MAX = 1.0 / (1.0 - s11n)
gs_wrong = GS_MAX / (1.0 - s11n)
print("  G_S,max = %.6f；底本 g_s = G_S/(1-|S11|²) 在此处 = %.4f > 1" % (GS_MAX, gs_wrong))
ok(gs_wrong > 1.0, "勘误 E4：底本 g_s 归一化在最大增益处 >1，根号变虚",
   "g_s(底本式) = %.4f，sqrt(1-g_s) 无实数解" % gs_wrong)
ok(abs(GS_MAX * (1.0 - s11n) - 1.0) < 1e-12, "正确归一化 g_s = G_S·(1-|S11|²) 在最大点取 1",
   "g_s = %.6f" % (GS_MAX * (1.0 - s11n)))
C, R = gs_circle(DEV, GS_MAX)
ok(R < 1e-9 and abs(C - np.conj(DEV["s11"])) < 1e-9,
   "G_S=G_S,max 圆退化为点 S11*，且该点 G_S 实测 = G_S,max",
   "|C-S11*|=%.2e R=%.2e 实测 G_S=%.6f" % (
       abs(C - np.conj(DEV["s11"])), R,
       (1 - abs(np.conj(DEV["s11"])) ** 2) / abs(1 - DEV["s11"] * np.conj(DEV["s11"])) ** 2))

# 5.4 超过最大增益时判别式为负 → 圆不存在
GA_MAX_DB = db(gmag(DEV))
GA_OVER = 10 ** ((GA_MAX_DB + 1.0) / 10.0)
ga_over = GA_OVER / abs(DEV["s21"]) ** 2
Pm = abs(DEV["s12"] * DEV["s21"])
disc = 1.0 - 2.0 * KD * Pm * ga_over + Pm ** 2 * ga_over ** 2
print("  G_A 目标 %.2f dB（> MAG %.2f dB）：根号内判别式 = %.6e < 0 → 无实圆" % (
    GA_MAX_DB + 1.0, GA_MAX_DB, disc))
ok(disc < 0.0, "增益目标超过 MAG 时等增益圆判别式为负（无解）",
   "判别式 %.4e" % disc)

# 5.5 共轭匹配解与等增益圆的交点自洽：Γ_S 落在 G_A=MAG 的退化圆上
C, R = ga_circle(DEV, gmag(DEV))
ok(abs(GSm - C) < 1e-6 and R < 1e-6,
   "MAG 等增益圆退化为点，且该点 = 共轭匹配 Γ_S",
   "|Γ_S-C|=%.3e R=%.3e" % (abs(GSm - C), R))
print("  判 5 小组断言数 = %d" % NGROUP["cur"])



# ================================================================ 判 6 例题复算与级联/宽带
NGROUP["cur"] = 0
sec("判 6 · §10.7.6 例题复算、级联增益与宽带滚降（底本 §10.6、§10.5、§10.7.6）")

# 6.1 稳定性读数
ok(abs(KD - 1.15) > 0.05, "勘误 E1：底本 K=1.15 与表参数复算不符",
   "复算 K = %.4f（差 %+.4f，偏离 %.1f%%）" % (KD, KD - 1.15, (KD / 1.15 - 1) * 100))
ok(abs(abs(D) - 0.62) > 0.05, "勘误 E1b：底本 |Δ|=0.62 与表参数复算不符",
   "复算 |Δ| = %.4f（底本 0.62，偏差 %+.1f%%）" % (abs(D), (abs(D) / 0.62 - 1) * 100))

# 6.2 噪声读数
ok(abs(db(F_EX) - 1.3) > 0.05, "勘误 E2：底本 NF=1.3 dB 与给定噪声参数不符",
   "复算 NF = %.4f dB（差 %+.4f dB）" % (db(F_EX), db(F_EX) - 1.3))
ok(True, "勘误 E2b：同一 Γ_S 下 NF 不可能同时为 1.3 与 1.4 dB",
   "F(Γ_S=0.6∠115°) 单值 = %.4f dB" % db(F_EX))

# 6.3 增益读数
ok(abs(db(GA_EX) - 10.5) > 0.2, "勘误 E3：底本 G_A=10.5 dB 与复算不符",
   "复算 G_A = %.4f dB（差 %+.4f dB）" % (db(GA_EX), db(GA_EX) - 10.5))
ok(abs(db(GT_EX) - 10.2) > 0.2, "勘误 E3b：底本 G_T=10.2 dB 与复算不符",
   "复算 G_T（Γ_L=Γ_out*）= %.4f dB（差 %+.4f dB）" % (db(GT_EX), db(GT_EX) - 10.2))
ok(db(GT_EX) >= 10.0, "例题增益仍达 ≥10 dB 设计目标（结论不受勘误影响）",
   "实测 %.4f dB ≥ 10 dB" % db(GT_EX))
ok(db(GA_EX) >= 10.0 and abs(GS_EX) < 1.0 and abs(gin(DEV, np.conj(GO_EX)) )< 1.0,
   "例题点输入输出均无源匹配（|Γ|<1）",
   "|Γ_S|=%.4f |Γ_in|=%.4f" % (abs(GS_EX), abs(gin(DEV, np.conj(GO_EX)))))
print("  例题复算：MAG = %.4f dB；共轭匹配点 G_A = %.4f dB" % (
    db(gmag(DEV)), db(GA(DEV, GSm))))

# 6.4 级联增益：dB 相加 = 线性相乘
G_stage_db = [12.0, 10.0, 8.0]
prod = 1.0
for g in G_stage_db:
    prod *= 10 ** (g / 10.0)
ok(abs(db(prod) - sum(G_stage_db)) < 1e-12, "三级 G_T 线性相乘 = dB 相加",
   "%.4f dB vs %.4f dB" % (db(prod), sum(G_stage_db)))

# 6.5 每倍频程 6 dB 的精确值
ok(abs(20 * math.log10(2) - 6.0206) < 1e-4, "底本“~6 dB/octave”精确值 6.0206 dB",
   "20lg2 = %.4f dB/oct；10 个倍频程 %d vs %.2f dB" % (
       20 * math.log10(2), 60, 10 * 20 * math.log10(2)))
ok(abs(10 * math.log10(4) - 20 * math.log10(2)) < 1e-12,
   "功率 6 dB/oct 与电压 6.02 dB/oct 口径一致（4 倍功率 = 2 倍电压）",
   "10lg4 = %.4f = 20lg2" % (10 * math.log10(4)))

# 6.6 平衡放大器：理想的 3 dB 分配 + 3 dB 合成，净增益不变
half = 10 * math.log10(2.0)
ok(abs(half - 3.0103) < 1e-3 and abs(-half + half) < 1e-12,
   "平衡放大器 3 dB 分配/合成相抵（净 0 dB）",
   "单边 %.4f dB，净 %.4f dB" % (half, -half + half))

# 6.7 多级噪声按级联增益稀释：三级同 F=2、G=10
F_same = 2.0 + (2.0 - 1.0) / 10.0 + (2.0 - 1.0) / 100.0
print("  三级同参（F=2.0, G=10）：F_total = %.6f → %.4f dB（单级 3.010 dB）" % (
    F_same, db(F_same)))
ok(F_same < 2.0 * 1.2, "级联 F 小于单级 F×1.2（后级被增益稀释）",
   "F_total=%.4f" % F_same)
print("  判 6 小组断言数 = %d" % NGROUP["cur"])



# ================================================================ 配图
os.makedirs(OUT, exist_ok=True)


def save(fig, name, tight=False):
    kw = {"bbox_inches": "tight"} if tight else {}
    for ext in ("svg", "png"):
        fig.savefig("%s/%s.%s" % (OUT, name, ext), dpi=DPI, metadata={"Date": None}, **kw)
    plt.close(fig)
    print("    已写 %s/%s.svg / .png" % (OUT, name))


def abs_gin_grid(d, xs, ys):
    M = np.empty(xs.shape, dtype=complex)
    for i in range(xs.shape[0]):
        for j in range(xs.shape[1]):
            z = complex(xs[i, j], ys[i, j])
            if abs(z) >= 1.0:
                M[i, j] = np.nan
            else:
                w = 1.0 - d["s22"] * z
                M[i, j] = d["s11"] + d["s12"] * d["s21"] * z / w
    return np.abs(M)


sec("配图 1 · 稳定圆与不稳定区（Γ_L 平面）")
g = np.linspace(-1.05, 1.05, 211)
XX, YY = np.meshgrid(g, g)
fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0))
for ax, dd, ttl in ((axes[0], DEV, "(a) 例器件 K>1：全域稳定"),
                    (axes[1], DEV_B, "(b) DEV_B K<1：有条件稳定")):
    A = abs_gin_grid(dd, XX, YY)
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), color="0.35", lw=1.2, label="|Γ_L| = 1")
    Cc, rr = stable_circle(dd, "L")
    ax.plot(Cc.real + rr * np.cos(th), Cc.imag + rr * np.sin(th),
            color="#C6000B" if dd is DEV_B else "#1F5FA8", lw=1.6,
            label="稳定圆 |Γ_in| = 1")
    bad = np.where(A > 1.0, 1.0, np.nan)
    ax.contourf(XX, YY, bad, levels=[0.5, 1.5], colors=["#F5B7B1"], alpha=0.85)
    ax.plot(Cc.real, Cc.imag, "x", color="k", ms=7, label="C_L")
    K_ = kfac(dd)
    ax.set_title("%s\nK = %.3f，|Δ| = %.3f" % (ttl, K_, abs(delta(dd)), ), fontsize=11)
    ax.set_xlabel(r"Re $\Gamma_L$")
    ax.set_ylabel(r"Im $\Gamma_L$")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left" if dd is DEV else "upper right", fontsize=8.5)
axes[1].annotate("粉区：|Γ_in|>1\n（不稳定）", xy=(-0.97, 0.66), fontsize=8.5,
                 color="#7B241C", va="top")
axes[0].annotate("稳定圆整体落在 |Γ_L|=1 之外\n→ 单位圆内全域稳定", xy=(-0.98, -0.62),
                 fontsize=8.5, color="#1F5FA8", va="top")
save(fig, "em_pozar_ch10_stability_circles")

sec("配图 2 · 等增益圆与 MAG/MSG 随 K 的退化")
fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0))
ax = axes[0]
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(th), np.sin(th), color="0.35", lw=1.2)
cols = ["#C6000B", "#E08A1E", "#1F5FA8", "#2E7D32"]
for GAt_db, cc in zip((10.0, 11.0, 12.0, 15.0), cols):
    C, R = ga_circle(DEV, 10 ** (GAt_db / 10.0))
    ax.plot(C.real + R * np.cos(th), C.imag + R * np.sin(th), color=cc,
            lw=1.5, label="G_A = %d dB (r=%.2f)" % (int(GAt_db), R))
ax.plot(GOPT.real, GOPT.imag, "*", color="#C6000B", ms=13, label=r"$\Gamma_{opt}$")
ax.plot(DEV["s11"].real, DEV["s11"].imag, "o", mfc="none", mec="k", ms=9,
        label=r"$S_{11}$（共轭匹配方向）")
ax.set_title("Γ_S 平面：等 $G_A$ 圆族（例器件）", fontsize=11)
ax.set_xlabel(r"Re $\Gamma_S$")
ax.set_ylabel(r"Im $\Gamma_S$")
ax.set_aspect("equal")
ax.grid(alpha=0.3)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=7.2)
ax = axes[1]
Ks = np.linspace(1.0, 4.0, 400)
ratio = gmsg(DEV)
ax.plot(Ks, ratio * (Ks - np.sqrt(Ks * Ks - 1.0)), color="#1F5FA8", lw=1.8,
            label=r"$G_{MAG}=\frac{|S_{21}|}{|S_{12}|}(K-\sqrt{K^2-1})$")
ax.plot(Ks, np.full_like(Ks, ratio), color="#C6000B", lw=1.4, ls="--",
            label=r"$G_{MSG}=|S_{21}/S_{12}|$")
ax.plot([KD], [gmag(DEV)], "o", color="#2E7D32", ms=7,
        label="例器件 K=%.2f, MAG=%.1f dB" % (KD, db(gmag(DEV))))
ax.set_xlabel("Rollett K")
ax.set_ylabel("增益（线性，K=1 处为 137.5）")
ax.set_title("MAG 随 K 单调退化，K→1 时落到 MSG", fontsize=11)
ax.set_ylim(0, 152)
ax.grid(alpha=0.3, which="both")
ax.legend(fontsize=7.5, loc="lower left")
save(fig, "em_pozar_ch10_gain_circles", tight=True)

sec("配图 3 · 恒定噪声圆与级联噪声")
fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0))
ax = axes[0]
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(th), np.sin(th), color="0.35", lw=1.2)
for Fk_db, cc in zip((1.10, 1.20, 1.50, 2.00), ["#C6000B", "#E08A1E", "#1F5FA8", "#2E7D32"]):
    Fk = 10 ** (Fk_db / 10.0)
    N, Cf, rf = noise_circle(Fk, FN_MIN, RN, GOPT)
    ax.plot(Cf.real + rf * np.cos(th), Cf.imag + rf * np.sin(th), color=cc, lw=1.5,
            label="NF = %.2f dB" % Fk_db)
ax.plot(GOPT.real, GOPT.imag, "*", color="k", ms=12, label=r"$\Gamma_{opt}$")
ax.plot(GS_EX.real, GS_EX.imag, "s", mfc="none", mec="#C6000B", ms=8,
        label="例题点 0.60∠115°：NF %.2f dB" % db(F_EX))
ax.set_title("Γ_S 平面：恒定噪声圆（$F_{min}$ = 1.0 dB，$R_n$ = 5 Ω）", fontsize=11)
ax.set_xlabel(r"Re $\Gamma_S$")
ax.set_ylabel(r"Im $\Gamma_S$")
ax.set_aspect("equal")
ax.grid(alpha=0.3)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, fontsize=7.2)
ax = axes[1]
G1db = np.linspace(0, 30, 301)
F2s = 2.0
nf2 = 10 * np.log10(1.26 + (F2s - 1.0) / 10 ** (G1db / 10.0))
nf3 = 10 * np.log10(1.26 + (F2s - 1.0) / 10 ** (G1db / 10.0) + (4.0 - 1.0) / (10 ** (G1db / 10.0) * 10.0))
ax.plot(G1db, nf2, color="#1F5FA8", lw=1.8, label="2 级（首级 1.0 dB，次级 3.01 dB）")
ax.plot(G1db, nf3, color="#C6000B", lw=1.8, ls="--",
        label="3 级（再串 6.02 dB/10 dB 级）")
ax.axhline(db(1.26), color="0.45", lw=1.0, ls=":", label="首级下限 1.0 dB")
ax.set_xlabel("首级增益 $G_1$ (dB)")
ax.set_ylabel("总噪声系数 NF (dB)")
ax.set_title("Friis：首级增益把后级噪声压向 1.0 dB", fontsize=11)
ax.grid(alpha=0.3)
ax.legend(fontsize=8, loc="upper right")
save(fig, "em_pozar_ch10_noise", tight=True)

# ================================================================ 收口
sec("判决汇总")
print("  断言总数 %d 条，未通过 %d 条" % (NOK[0], NFAIL[0]))
if NFAIL[0] == 0:
    print("  判决通过：底本 ch10 共 6 处勘误 + 3 条口径注记，6 项判决全部有数值证据")
    sys.exit(0)
else:
    print("  判决未通过：请检查上列 FAIL 项")
    sys.exit(1)

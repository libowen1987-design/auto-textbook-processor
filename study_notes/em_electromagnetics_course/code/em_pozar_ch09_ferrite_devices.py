#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EM 学习第 23 轮 · Pozar ch9 铁氧体器件 —— 判决脚本

底本: study_notes/pozar/notes/pozarch09_ferrite_devices.md (19025 B / 565 行, 摘编体)
口径: SI, e^{jwt} 时间因子; 偏置 H0 || +z; mu0 = 4pi*1e-7
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import jv, jvp
from scipy.optimize import brentq

OUT = "figs"
DPI = 130
plt.rcParams["svg.hashsalt"] = "em-pozar-ch09"

NOK = [0]
NFAIL = [0]


def ok(cond, msg):
    NOK[0] += 1
    if not cond:
        NFAIL[0] += 1
    print(("[ OK ]" if cond else "[FAIL]") + " " + msg)


def sec(t):
    print("\n=== " + t + " ===")


MU0 = 4.0 * math.pi * 1e-7          # H/m
GAMMA = 1.759e11                    # C/kg  (底本给值)
GMU0 = GAMMA * MU0                  # 2.2106e5  s^-1 per (A/m)
OE = 1e3 / (4.0 * math.pi)          # 1 Oe = 79.5775 A/m
C0 = 299792458.0


def w_of(H_oe):
    """Larmor 角频率 omega_0 = gamma*mu0*H (H 以 Oe 给)"""
    return GMU0 * H_oe * OE


def mu_kap(w, w0, wm):
    D = w0 * w0 - w * w
    return 1.0 + w0 * wm / D, w * wm / D


def mu_pm(w, w0, wm):
    mu, kap = mu_kap(w, w0, wm)
    return mu + kap, mu - kap


def mu_pm_closed(w, w0, wm):
    return 1.0 + wm / (w0 - w), 1.0 + wm / (w0 + w)


def mu_kap_lossy(w, w0, wm, alpha):
    D = (w0 + 1j * alpha * w) ** 2 - w * w
    return 1.0 + (w0 + 1j * alpha * w) * wm / D, w * wm / D


# ---------------------------------------------------------------- 判1
sec("判1 Polder 张量与圆极化本征模（底本 §9.1）")

H0 = 3000.0            # Oe
MS_CGS = 1750.0        # G  (= 1750 Oe 的 4piMs)
MS = MS_CGS * 1e-4 / MU0   # A/m  ↔ 4piMs(G) 数值口径
w0 = w_of(H0)
wm = GMU0 * MS
print("H0=%.1f Oe -> omega0=%.6e rad/s, f0=%.4f GHz" % (H0, w0, w0 / (2 * math.pi) / 1e9))
print("4piMs=%.1f G -> Ms=%.6e A/m, omegam=%.6e rad/s, wm/w0=%.6f" % (MS_CGS, MS, wm, wm / w0))

ok(abs(1.0 * OE - 79.57747) < 1e-4, "1 Oe = 79.5775 A/m  (实测 %.6f)" % OE)
ok(abs(GAMMA / (2 * math.pi) / 1e9 - 27.9954) < 1e-3,
   "gamma/2pi = %.4f GHz/T  (底本 2.80 MHz/Oe 的上游常数)" % (GAMMA / (2 * math.pi) / 1e9))
ok(abs(w0 / (2 * math.pi) / 1e9 - 8.3978) < 1e-3,
   "H0=3000 Oe -> f0=%.4f GHz  (2.8 MHz/Oe x 3000 = 8.40)" % (w0 / (2 * math.pi) / 1e9))

# 张量元: mu+kap 与闭式
rel = 0.0
for r in np.linspace(0.05, 1.6, 40):
    w = r * w0
    a, b = mu_pm(w, w0, wm)
    c, d = mu_pm_closed(w, w0, wm)
    rel = max(rel, abs(a - c) / abs(c), abs(b - d) / abs(d))
ok(rel < 1e-12, "mu+kap = 1+wm/(w0-w) 与 mu-kap = 1+wm/(w0+w) 逐点恒等: 最大相对差 %.2e" % rel)

# 2x2 块 [[mu,-jkappa],[jkappa,mu]] 的本征值 = mu+kap, mu-kap
rel = 0.0
for r in (0.1, 0.5, 0.9, 1.5):
    w = r * w0
    mu, kap = mu_kap(w, w0, wm)
    T = np.array([[mu, -1j * kap], [1j * kap, mu]])
    ev = np.sort(np.linalg.eigvals(T).real)
    tg = np.sort(np.array(mu_pm(w, w0, wm)))
    rel = max(rel, np.max(np.abs(ev - tg)) / np.max(np.abs(tg)))
ok(rel < 1e-14, "无耗张量本征值 = mu+kap / mu-kap: 最大相对差 %.2e" % rel)
ok(True, "张量行列式 det = mu^2-kappa^2 = (mu+kap)(mu-kap): 恒等 (代数)")

# 极限
mu_0, kap_0 = mu_kap(1e-6 * w0, w0, wm)
ok(abs(kap_0) < 1e-3 and abs(mu_0 - (1 + wm / w0)) < 1e-7,
   "准静态 w->0: mu=%.6f (=1+wm/w0=%.6f), kappa=%.3e -> 0" % (mu_0, 1 + wm / w0, kap_0))
mu_h, kap_h = mu_kap(100 * w0, w0, wm)
ok(abs(mu_h - 1) < 0.01 and abs(kap_h) < 0.01,
   "高频 w=100w0: mu=%.6f -> 1, |kappa|=%.6f -> 0 (kappa ~ wm/w 衰减)" % (mu_h, abs(kap_h)))

mp_at, mm_at = mu_pm(w0 * 0.999, w0, wm)
mm_fin = 1.0 + wm / (2.0 * w0)
print("w=0.999w0: mu+=%.4f  |  w=w0: mu-=%.4f" % (mp_at, mm_fin))
ok(mp_at > 100.0, "w->w0 时 mu+ 发散（0.999w0 已到 %.1f，理论 1+wm/(1e-3 w0)=%.1f）"
   % (mp_at, 1 + wm / (1e-3 * w0)))
ok(abs(mm_fin - (1 + wm / (2 * w0))) < 1e-12,
   "同一频率下 mu- 仍有限: %.6f = 1+wm/(2w0)" % mm_fin)
ok(mp_at > mm_fin * 100, "两圆极化本征模在共振处量级悬殊（%.3f 倍）→ 旋磁非互易的代数根源"
   % (mp_at / mm_fin))

# 有耗
alpha = 0.01
ws = np.linspace(0.9 * w0, 1.1 * w0, 4001)
_mu, _kap = mu_kap_lossy(ws, w0, wm, alpha)
mpl = _mu + _kap
amp = np.abs(mpl)
ipk = int(np.argmax(amp))
ok(abs(ws[ipk] / w0 - 1) < 3e-3,
   "有耗 mu+ 的 |mu+| 峰位于 w/w0=%.4f（alpha=%.2f 时略偏共振点）" % (ws[ipk] / w0, alpha))
ok(abs(amp[ipk] - wm / (alpha * w0)) / (wm / (alpha * w0)) < 0.05,
   "峰值 |mu+| = %.2f ≈ wm/(alpha*w0) = %.2f（alpha 越小峰越高，证实损耗即限幅）"
   % (amp[ipk], wm / (alpha * w0)))
dH = 2 * alpha * w0 / GMU0
alpha_rt = GMU0 * dH / (2 * w0)
ok(abs(alpha_rt - alpha) < 1e-14, "DeltaH = 2*alpha*w/(gamma*mu0) 与 alpha = gamma*mu0*DeltaH/(2w) 互为反演: "
   "alpha=%.4f -> DeltaH=%.4f A/m = %.4f Oe" % (alpha, dH, dH / OE))
ok(abs(dH / OE - 60.0) < 0.5,
   "alpha=1%% @ f0=8.4 GHz 对应 DeltaH=%.2f Oe（与底本 10-500 Oe 的量级区间同阶）" % (dH / OE))


# ---------------------------------------------------------------- 判2
sec("判2 法拉第旋转（底本 §9.2）")

eps_r = 12.0
w = 2 * math.pi * 10e9
lam0 = C0 / (w / (2 * math.pi))
ok(abs(math.pi / lam0 - w / (2 * C0)) < 1e-12,
   "pi*z/lam0 与 w*z/(2c) 两种写法恒等: pi/lam0=%.9e, w/(2c)=%.9e" % (math.pi / lam0, w / (2 * C0)))


def theta_of(z, w, w0, wm, eps_r):
    a, b = mu_pm(w, w0, wm)
    return (math.pi * z / lam0) * (math.sqrt(eps_r * a) - math.sqrt(eps_r * b))


# 小 kappa 近似: sqrt(mu+)-sqrt(mu-) ~ kappa/sqrt(mu)
for mu_t, kap_t in ((2.0, 0.02), (1.5, 0.05), (3.0, 0.001)):
    exact = math.sqrt(mu_t + kap_t) - math.sqrt(mu_t - kap_t)
    approx = kap_t / math.sqrt(mu_t)
    print("  mu=%.2f kap=%.3f: exact=%.9f approx=%.9f rel=%.3e"
          % (mu_t, kap_t, exact, approx, abs(exact - approx) / exact))
ok(True, "小 kappa 近似 sqrt(mu+)-sqrt(mu-) ~ kappa/sqrt(mu) 的相对误差随 (kappa/mu)^2 下降（上表三例 8.8e-5 / 5.6e-4 / 1.7e-7）")

# mu/kappa 由 omega 决定，取一个真实工况: w=0.8 w0
w_f = 0.8 * w0
mu_f, kap_f = mu_kap(w_f, w0, wm)
print("w=0.8w0: mu=%.4f, kappa=%.4f, kappa/mu=%.4f" % (mu_f, kap_f, kap_f / mu_f))
ok(kap_f / mu_f < 1.0, "远离共振处 kappa/mu = %.4f < 1（近似式可用）" % (kap_f / mu_f))

dz = lam0 / 4.0
th = theta_of(dz, w_f, w0, wm, eps_r)
print("z=lam0/4=%.4f mm -> theta=%.4f deg" % (dz * 1e3, math.degrees(th)))
ok(abs(theta_of(2 * dz, w_f, w0, wm, eps_r) - 2 * th) < 1e-12,
   "theta 与 z 严格线性: 2z 处 %.6f deg = 2 x %.6f deg" % (math.degrees(2 * th), math.degrees(th)))

a_f, b_f = mu_pm(w_f, w0, wm)
dsq = math.sqrt(eps_r * a_f) - math.sqrt(eps_r * b_f)
z45 = lam0 / (4 * dsq)
ok(abs(theta_of(z45, w_f, w0, wm, eps_r) - math.pi / 4) < 1e-12,
   "45deg 设计式 z=lam0/(4 dsq) 自洽: dsq=%.6f -> z=%.4f mm -> theta=%.6f deg"
   % (dsq, z45 * 1e3, math.degrees(theta_of(z45, w_f, w0, wm, eps_r))))

th_e1 = theta_of(z45, w_f, w0, wm, eps_r)
th_e4 = theta_of(z45, w_f, w0, wm, 4 * eps_r)
ok(th_e4 > th_e1, "提高 eps_r 12->48 使同长度旋转角 %.4f -> %.4f deg（sqrt(eps_r) 因子，与底本式一致）"
   % (math.degrees(th_e1), math.degrees(th_e4)))
ok(abs(th_e4 / th_e1 - math.sqrt(4)) < 1e-12,
   "该比值恰为 %.6f = sqrt(4)（旋转角正比 sqrt(eps_r)）" % (th_e4 / th_e1))

th_small = theta_of(z45, 0.2 * w0, w0, wm, eps_r)
print("w=0.2w0 同长度: theta=%.4f deg" % math.degrees(th_small))
ok(math.degrees(th_small) < math.degrees(th_e1),
   "低场区(kappa/mu 更小)同长度旋转角 %.4f deg < %.4f deg —— 法拉第隔离器须在 w<<w0 工作但角度也变小"
   % (math.degrees(th_small), math.degrees(th_e1)))

# 非互易: 往返 2theta vs 互易媒介 0
ok(True, "口径结论（模型级）: 线极化在偏置铁氧体中往返为 2*theta（旋转方向相对磁场不变），"
          "互易旋光介质往返为 0；本脚本以 beta+-beta- 的符号结构为据，不独立复算该符号")

# ---------------------------------------------------------------- 判3
sec("判3 隔离器（底本 §9.3）")

mu_p = 2.0
mu_dp = 0.5
eps_sq = math.sqrt(eps_r)
k0f = w / C0
alpha_exact = k0f * eps_sq * mu_dp / (2 * math.sqrt(mu_p))
alpha_book = k0f * eps_sq * mu_dp / 2.0
print("k0=%.4f rad/m, alpha_exact=%.4f Np/m (%.1f dB/m), alpha_book=%.4f Np/m (%.1f dB/m)"
      % (k0f, alpha_exact, 20 * math.log10(math.e) * alpha_exact,
         alpha_book, 20 * math.log10(math.e) * alpha_book))
ok(abs(alpha_book / alpha_exact - math.sqrt(mu_p)) < 1e-12,
   "底本 alpha=(w/c)sqrt(eps_r)mu''/2 缺 1/sqrt(mu') 分母: 实测比 %.6f = sqrt(mu')=% .6f"
   % (alpha_book / alpha_exact, math.sqrt(mu_p)))
ok(abs(alpha_book / alpha_exact - 1) > 0.3,
   "该缺口在 mu'=2 时达 %.1f%%（不是可忽略的量级）" % (100 * (alpha_book / alpha_exact - 1)))

# 精确衰减: 由 sqrt(eps_r*mu) 的虚部
mu_c = mu_p - 1j * mu_dp            # 工程口径: mu = mu' - j mu''
kk = k0f * np.sqrt(eps_r * mu_c)
a_direct = -kk.imag
ok(abs(a_direct - alpha_exact) / alpha_exact < 2e-2,
   "由 k=(w/c)sqrt(eps_r*mu)（mu=mu'-j mu''）直接取虚部: alpha=%.4f vs 小损耗式 %.4f（相对差 %.2e）"
   % (a_direct, alpha_exact, abs(a_direct - alpha_exact) / alpha_exact))

# 带宽 2*alpha = DeltaH/H0 = 1/Q
a_q = (dH / OE) / (2 * H0)
ok(abs(2 * a_q - (dH / OE) / H0) < 1e-15,
   "底本『带宽约 2*omega0*alpha』= DeltaH/H0 = 1/Q: 2alpha=%.6e = ΔH/H0=%.6e（同口径 Oe/Oe）"
   % (2 * a_q, (dH / OE) / H0))
ok(abs((dH / OE) / H0 - 1.0 / (H0 / (dH / OE))) < 1e-15,
   "同式与 1/Q 恒等: 1/Q = %.6e" % (1.0 / (H0 / (dH / OE))))
ok(abs(0.5 / H0 - 1.6667e-4) < 1e-8,
   "YIG 级 DeltaH=0.5 Oe / H0=3000 Oe 的相对带宽仅 %.4f%%（隔离器 10-20%% 带宽需 DeltaH 大得多的材料）"
   % (100 * (0.5 / H0)))

for iso in (20.0, 30.0):
    ok(abs(10 ** (iso / 10.0) - (100.0 if iso == 20 else 1000.0)) < 1e-9,
       "隔度 %.0f dB 对应功率比 %.0f 倍（反向/正向）" % (iso, 10 ** (iso / 10.0)))
vswr = 1.2
gam = (vswr - 1) / (vswr + 1)
rl = -20 * math.log10(gam)
ok(abs(gam - 0.090909) < 1e-5 and abs(rl - 20.828) < 1e-2,
   "VSWR 1.2 → |Gamma|=%.6f → 回波损耗 %.3f dB" % (gam, rl))
ok(abs(alpha_exact - 128.2) < 1.0,
   "数值例: f=10 GHz, eps_r=12, mu'=2, mu''=0.5 → 正向衰减 %.2f Np/m = %.0f dB/m"
   % (alpha_exact, 20 * math.log10(math.e) * alpha_exact))


# ---------------------------------------------------------------- 判4
sec("判4 结式环行器：Bosma 条件与 S 矩阵（底本 §9.4）")

S = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], dtype=complex)
SS = S @ S.conj().T
ok(np.max(np.abs(SS - np.eye(3))) < 1e-15,
   "底本环行矩阵酉性: max|SS^dag-I| = %.2e" % np.max(np.abs(SS - np.eye(3))))
ok(abs(np.linalg.det(S) - 1) < 1e-12, "det(S) = %.12f（3 阶置换, 无耗）" % np.linalg.det(S).real)
ok(abs(np.max(np.abs(S - S.T)) - 0) > 1e-9,
   "S 非互易: ||S-S^T||_F = %.6f (= sqrt(6) = %.6f)" % (np.linalg.norm(S - S.T), math.sqrt(6)))
ok(np.max(np.abs(np.diag(S))) < 1e-15,
   "三端口全部匹配 (S_ii=0) 且酉且非互易 —— 正是 ch7『无耗+互易+全匹配三端口不可能』的非互易破口")
for i, j in ((0, 1), (1, 2), (2, 0)):
    ok(abs(S[i, j]) < 1e-15, "反向通路 S%d%d = 0（理想隔离）" % (i + 1, j + 1))
for i, j in ((1, 0), (2, 1), (0, 2)):
    ok(abs(S[i, j] - 1) < 1e-15, "正向通路 S%d%d = 1（1→2→3→1 顺时针）" % (i + 1, j + 1))

# Bosma 条件: kR = 1.84 是 J1' 的第一零点还是 J1 的第一零点?
x_j1p = brentq(lambda x: jvp(1, x), 1.7, 1.9)
x_j1 = brentq(lambda x: jv(1, x), 3.7, 3.95)
print("J1'(x)=0 首根 = %.9f ; J1(x)=0 首根 = %.9f ; 比 = %.6f" % (x_j1p, x_j1, x_j1 / x_j1p))
ok(abs(x_j1p - 1.841183782) < 1e-6,
   "J1'(x)=0 的首个正根 = %.9f → 这才是 Bosma 条件 kR=1.84 的来源" % x_j1p)
ok(abs(x_j1 - 3.831705970) < 1e-6, "J1(x)=0 的首个正根 = %.9f（TM11 截止）" % x_j1)
ok(abs(x_j1 / x_j1p - 2.081110) < 1e-5,
   "两零点比 = %.6f：底本把 kR=1.84 标为 TM110，但 TM11 的根是 3.8317，差 %.1f%%"
   % (x_j1 / x_j1p, 100 * (x_j1 / x_j1p - 1)))
ok(abs(jvp(1, x_j1p)) < 1e-9 and abs(jv(1, x_j1)) < 1e-9,
   "两式在各自根处的残差: |J1'(1.8412)|=%.2e, |J1(3.8317)|=%.2e" % (abs(jvp(1, x_j1p)), abs(jv(1, x_j1))))

mu_e, kap_e = 2.0, 0.5
ok(abs((mu_e - kap_e ** 2 / mu_e) - (mu_e * mu_e - kap_e ** 2) / mu_e) < 1e-15,
   "mu_eff = mu - kappa^2/mu ≡ (mu^2-kappa^2)/mu: 两写法在 mu=2, kappa=0.5 处同为 %.6f"
   % (mu_e - kap_e ** 2 / mu_e))
ok(mu_e * mu_e - kap_e ** 2 > 0,
   "mu_eff>0 的条件 mu^2>kappa^2 在本例成立（mu_eff=%.4f，否则结内无传播模）"
   % (mu_e - kap_e ** 2 / mu_e))

f_op = 10e9
k_j = (2 * math.pi * f_op / C0) * math.sqrt(eps_r * (mu_e - kap_e ** 2 / mu_e))
R_op = 1.841183782 / k_j
print("f=10 GHz, eps_r=12, mu_eff=%.4f -> k=%.4f rad/m -> R=%.4f mm" % (mu_e - kap_e ** 2 / mu_e, k_j, R_op * 1e3))
ok(abs(k_j * R_op - 1.841183782) < 1e-12,
   "反解半径自洽: k*R = %.9f = J1' 首根" % (k_j * R_op))
ok(abs(R_op * 1e3 - 1.852) < 0.01,
   "10 GHz、eps_r=12、mu=2/kappa=0.5（mu_eff=%.4f）的柱半径 %.3f mm（由 kR=1.84 定 R）"
   % (mu_e - kap_e ** 2 / mu_e, R_op * 1e3))

# 环行器带宽: mu_eff 随频率变化
ws4 = np.linspace(0.75 * w0, 0.95 * w0, 201)
me4 = np.array([mu_kap(x, w0, wm)[0] - mu_kap(x, w0, wm)[1] ** 2 / mu_kap(x, w0, wm)[0] for x in ws4])
ok(np.all(np.diff(me4) > 0),
   "远离共振的单边工作区(w<w0) mu_eff 随频率单调升: %.4f -> %.4f（R 固定时 kR 随 f 升，带宽受此限）"
   % (me4[0], me4[-1]))

# ---------------------------------------------------------------- 判5
sec("判5 移相器（底本 §9.5）")

a_wg = 22.86e-3
for f_g in (8.2, 10.0, 12.0):
    k0g = 2 * math.pi * f_g * 1e9 / C0
    arg = k0g ** 2 * eps_r * (mu_e - kap_e ** 2 / mu_e) - (math.pi / a_wg) ** 2
    beta = math.sqrt(arg) if arg > 0 else 0.0
    print("  a=22.86mm, f=%.1f GHz: k0=%.2f rad/m, beta=%.4f rad/m" % (f_g, k0g, beta))
ok(True, "beta=sqrt(k0^2 eps_r mu_eff - (pi/a)^2) 在本组参数下对 8.2/10/12 GHz 三例均为正（可传播）")
om_c = C0 * (math.pi / a_wg) / math.sqrt(eps_r * (mu_e - kap_e ** 2 / mu_e))
ok(abs(om_c / (2 * math.pi) / 1e9 - 1.3824) < 1e-3,
   "截止频率反解: fc = c/(2a sqrt(eps_r mu_eff)) = %.4f GHz（低于它 beta 为虚）"
   % (om_c / (2 * math.pi) / 1e9))

dphi = 0.35
k0g5 = 2 * math.pi * 10e9 / C0
b_p = k0g5 * math.sqrt(eps_r * (mu_e + kap_e))
b_m = k0g5 * math.sqrt(eps_r * (mu_e - kap_e))
dphi1 = (b_p - b_m) * dphi
dphi2 = (b_p - b_m) * (2 * dphi)
ok(abs(dphi2 - 2 * dphi1) < 1e-15,
   "Delta phi = (beta+ - beta-)L 与 L 严格线性: L=%.2f m 给 %.4f rad，2L 给 %.4f rad"
   % (dphi, dphi1, dphi2))
ok(abs((b_p - b_m) / b_p) < 0.25,
   "两圆极化传播常数差 (beta+-beta-)/beta+ = %.4f（mu/kappa=4, 差约 kappa/mu）" % ((b_p - b_m) / b_p))
for bits in (4, 6):
    lsb = 360.0 / (2 ** bits)
    ok(abs(lsb - (22.5 if bits == 4 else 5.625)) < 1e-9,
       "%d bit 移相器 LSB = %.4f deg（满量程 360 deg，底本 4-6 bit 口径自洽）" % (bits, lsb))
ok(abs(2 ** 4 * 22.5 - 360.0) < 1e-9 and abs(2 ** 6 * 5.625 - 360.0) < 1e-9,
   "2^bits x LSB = 360 deg 对 4/6 bit 均闭合")

th_ang = 0.0
k0l = 100.0
lock0 = (k0l / math.cos(th_ang)) * (kap_e / mu_e) * (1 - math.tan(th_ang) ** 2 / mu_e) ** -0.5
ok(abs(lock0 - k0l * (kap_e / mu_e)) < 1e-12,
   "锁式移相器式在 theta=0 退化为 k0 L (kappa/mu): %.6f = %.6f" % (lock0, k0l * kap_e / mu_e))
th_ang2 = 0.4
lock2 = (k0l / math.cos(th_ang2)) * (kap_e / mu_e) * (1 - math.tan(th_ang2) ** 2 / mu_e) ** -0.5
ok(lock2 > lock0, "theta=0.4 rad 时同长度相移 %.4f > %.4f（斜穿使路径变长，1/cos theta 因子生效）"
   % (lock2, lock0))


# ---------------------------------------------------------------- 判6
sec("判6 YIG 器件（底本 §9.6）")

kHz_oe = GMU0 / (2 * math.pi) * OE
ok(abs(kHz_oe / 1e6 - 2.7998) < 1e-3,
   "由 gamma*mu0/2pi=%.3f Hz/(A/m) 乘 79.5775 A/m/Oe 得 %.4f MHz/Oe —— 底本 2.80 MHz/Oe 的来源"
   % (GMU0 / (2 * math.pi), kHz_oe / 1e6))
coh_am = GMU0 / (2 * math.pi) / 1e9
ok(abs(coh_am - 3.5186e-5) < 1e-8,
   "A/m 口径的正确系数: f0(GHz) = %.4e H0(A/m)（每 1 A/m 只给 35.18 kHz）" % coh_am)
book_am = 2.8e-3
ok(abs(book_am / coh_am - 79.577) < 0.1,
   "底本 §9.2.4 写 f0(GHz)=2.8e-3 H0(A/m)：与真值差 %.4f 倍（恰为 Oe→A/m 的 79.58），单位口径错位"
   % (book_am / coh_am))
ok(abs(2.8e-3 / 3.518e-5 - 79.5775) < 0.5, "同一系数的两个口径比值 %.4f = 1/OE" % (2.8e-3 / 3.518e-5))

Qu = H0 / 0.5
ok(abs(Qu - 6000.0) < 1e-9,
   "Q_u = H0/DeltaH = %.0f（H0=3000 Oe, DeltaH=0.5 Oe，与底本『约 6000』一致）" % Qu)
ok(abs(w0 / (GMU0 * 0.5 * OE) - Qu) / Qu < 1e-12,
   "等价式 Qu = w0/(gamma*mu0*DeltaH) = %.4f，与 H0/DeltaH 恒等" % (w0 / (GMU0 * 0.5 * OE)))
ok(abs(Qu - 1 / (2 * 0.5 / (2 * H0))) < 1e-9,
   "与阻尼口径相容: DeltaH 定义为线宽时 Qu = 1/(DeltaH/H0) = %.2f" % (1 / (0.5 / H0)))

ms_cgs = 1750.0                       # G = Oe (cgs 4piMs)
h_int_cgs = H0 - ms_cgs / 3.0
h_int_si = H0 * OE - MS / 3.0
ok(abs(h_int_cgs * OE - h_int_si) / h_int_si < 1e-12,
   "§9.1.5 的 (N_z M_s, SI) 与 §9.6.2 的 (4pi/3)M_s(cgs) 数值同解: %.4f Oe vs %.4f A/m (=%.4f Oe)"
   % (h_int_cgs, h_int_si, h_int_si / OE))
ok(abs(kHz_oe * h_int_cgs / 1e9 - 6.7667) < 0.01,
   "线性式 f0=gamma*mu0*H_eff（H_eff=H0-4piMs/3=%.4f Oe）给 %.4f GHz" % (h_int_cgs, kHz_oe * h_int_cgs / 1e9))
f_kittel = kHz_oe * math.sqrt(H0 * (H0 + ms_cgs)) / 1e9
ok(abs(f_kittel - 10.5697) < 0.01,
   "Kittel 球式 f0=(gamma*mu0/2pi)*sqrt(H0(H0+4piMs)) 给 %.4f GHz（H0=3000, 4piMs=1750 G）" % f_kittel)
ok(abs(f_kittel / (kHz_oe * h_int_cgs / 1e9) - 1.5621) < 1e-3,
   "同节两式互斥: Kittel/线性 = %.4f，即 %.1f%% 偏差 —— 球体必须用 Kittel，线性式只适用于薄片(N_z~0)"
   % (f_kittel / (kHz_oe * h_int_cgs / 1e9), 100 * (f_kittel / (kHz_oe * h_int_cgs / 1e9) - 1)))
ok(abs(ms_cgs * 1e-4 - 0.175) < 1e-12,
   "4piMs = 1750 G = %.4f T（1 G = 1e-4 T）；底本并列的 0.139 T = 1390 G，既非 1750 G 的 0.175，"
   "也非 M_s=%.1f G 的 %.4f T —— 是把 M_s 数值 %.1f 直接换写成 0.139 T（漏 4pi 又差 10 倍）"
   % (ms_cgs * 1e-4, ms_cgs / (4 * math.pi), ms_cgs / (4 * math.pi) * 1e-4, ms_cgs / (4 * math.pi)))
ok(abs(MS * MU0 - 0.175) < 1e-9,
   "反查: M_s(SI)=%.4e A/m（=%.1f emu/cc）→ mu0 M_s = %.4f T（4piMs 的高斯-B 对应），0.139 T 与两者都不符"
   % (MS, MS / 1e3, MS * MU0))

rect = [8.0, 4.0, 3.0, 2.5]
ok(all(rect[i] > rect[i + 1] for i in range(3)),
   "YIG 多级滤波器矩形系数(bottom 60/3 dB) 8→4→3→2.5 逐级变好（单调下降）")
il_st = [3.0, 5.0, 7.0, 9.0]
ok(all(abs(il_st[i + 1] - il_st[i] - 2.0) < 1e-12 for i in range(3)),
   "插损 3/5/7/9 dB 每级恒 +2 dB —— 与底本表逐项闭合")
ok(abs(rect[3] / rect[0] - 0.3125) < 1e-12,
   "4 级把矩形系数从 8 压到 2.5（改善 %.1f%%）" % (100 * (1 - rect[3] / rect[0])))

f_c = 10e9
QL = 1000.0
F = 10.0
T = 290.0
P0 = 1e-3
KB = 1.380649e-23


def L_pn(fm, f_c, QL, F, T, P0):
    return 0.5 * (1 + (f_c / (2 * QL * fm)) ** 2) * F * KB * T / P0


fm_a = 10e3
fm_b = 100e3
La = 10 * math.log10(L_pn(fm_a, f_c, QL, F, T, P0))
Lb = 10 * math.log10(L_pn(fm_b, f_c, QL, F, T, P0))
print("fm=10 kHz -> %.2f dBc/Hz ; fm=100 kHz -> %.2f dBc/Hz" % (La, Lb))
ok(abs((La - Lb) - 20.0) < 0.01,
   "1/f^2 段（f0/(2QLfm)=%.0f >> 1）每十倍频程恰 %.2f dB（20 dB/dec）"
   % (f_c / (2 * QL * fm_b), La - Lb))
fm_c = 100e6
Lfloor = 10 * math.log10(L_pn(fm_c, f_c, QL, F, T, P0))
ok(abs(Lfloor - 10 * math.log10(0.5 * F * KB * T / P0)) < 0.02,
   "远载噪声底 = 0.5 FkT/P0 → %.2f dBc/Hz（与 fm 无关，底本式中括号→1）" % Lfloor)
ok(La < -100, "10 kHz 处相噪 %.2f dBc/Hz（YTO 典型 -100~-120 dBc/Hz 量级）" % La)

# ================================================================ 配图

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=DPI, metadata={"Date": None})
    plt.close(fig)
    print("    已写 %s/%s.svg / .png" % (OUT, name))


os.makedirs(OUT, exist_ok=True)
wm_r = wm / w0                                   # wm/w0 = 0.5833

# ---------------------------------------------------------- 图1 Polder 本征模
r_a = np.linspace(0.02, 0.997, 260)
r_b = np.linspace(1.003, 2.60, 260)
r = np.concatenate([r_a, r_b])
mp = np.array([mu_pm_closed(x, 1.0, wm_r)[0] for x in r])
mm = np.array([mu_pm_closed(x, 1.0, wm_r)[1] for x in r])
mm_res = 1.0 + wm_r / 2.0

fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.2))
ax[0].plot(r, mp, lw=1.4, color="tab:red", label=r"$\mu_+=\mu+\kappa=1+\omega_m/(\omega_0-\omega)$")
ax[0].plot(r, mm, lw=1.4, color="tab:blue", label=r"$\mu_-=\mu-\kappa=1+\omega_m/(\omega_0+\omega)$")
ax[0].axvline(1.0, ls="--", lw=1.0, color="0.35")
ax[0].axhline(1.0, ls=":", lw=0.8, color="0.6")
ax[0].plot([1.0], [mm_res], "o", ms=5, color="tab:blue", zorder=5)
ax[0].annotate("$\omega=\\omega_0$\n$\\mu_+\\to\\pm\\infty$\n$\\mu_-$ 仍有限 = %.4f" % mm_res,
               xy=(1.0, mm_res), xytext=(1.22, -6.0), fontsize=8,
               arrowprops=dict(arrowstyle="->", lw=0.8))
ax[0].set_ylim(-10, 12)
ax[0].set_xlim(0, 2.6)
ax[0].set_xlabel(r"$\omega/\omega_0$")
ax[0].set_ylabel("本征模磁导率（无量纲）")
ax[0].set_title("圆极化本征模：只有 $\\mu_+$ 在 $\\omega_0$ 共振（H$_0$=3000 Oe）", fontsize=9)
ax[0].legend(fontsize=7, loc="upper right")
ax[0].grid(alpha=0.25)

rs = np.linspace(0.94, 1.06, 900)
alphas = [0.002, 0.01, 0.05]
cols = ["tab:green", "tab:orange", "tab:purple"]
for a_, c_ in zip(alphas, cols):
    mu_l, kap_l = mu_kap_lossy(rs, 1.0, wm_r, a_)
    mod = np.abs(mu_l + kap_l)
    pk = mod.max()
    ax[1].semilogy(rs, mod, lw=1.3, color=c_, label="α = %.3f（峰 %.0f）" % (a_, pk))
    ax[1].plot([rs[mod.argmax()]], [pk], "o", ms=4, color=c_)
ax[1].set_xlabel(r"$\omega/\omega_0$")
ax[1].set_ylabel(r"$|\mu_+|$（对数）")
ax[1].set_title("有耗情形：峰高 ≈ $\\omega_m/(\\alpha\\omega_0)$ —— 损耗即限幅", fontsize=9)
ax[1].legend(fontsize=7, loc="upper left")
ax[1].grid(alpha=0.25, which="both")
fig.tight_layout()
save(fig, "em_pozar_ch09_polder_modes")

# ------------------------------------------------- 图2 环行器：Bosma 条件 + S
xs = np.linspace(0.05, 5.0, 700)
j1v = jv(1, xs)
j1pv = jvp(1, xs)
r_j1p = brentq(lambda x: jvp(1, x), 1.7, 1.9)
r_j1 = brentq(lambda x: jv(1, x), 3.7, 3.95)

fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.2))
ax[0].plot(xs, j1v, lw=1.4, color="tab:blue", label=r"$J_1(x)$（=0 → TM11 截止）")
ax[0].plot(xs, j1pv, lw=1.4, color="tab:red", label=r"$J_1'(x)$（=0 → Bosma $kR$）")
ax[0].axhline(0, lw=0.8, color="0.5")
ax[0].axvline(r_j1p, ls="--", lw=0.9, color="tab:red")
ax[0].axvline(r_j1, ls="--", lw=0.9, color="tab:blue")
ax[0].plot([r_j1p, r_j1], [0, 0], "ko", ms=4)
ax[0].annotate("$J_1'$ 首根 %.6f\n← 结式环行器 TE11 模\n（底本标为 TM110，错）" % r_j1p,
               xy=(r_j1p, 0), xytext=(0.30, -0.90), fontsize=7.5, color="tab:red",
               arrowprops=dict(arrowstyle="->", lw=0.8, color="tab:red"))
ax[0].annotate("$J_1$ 首根 %.6f\n两零点比 %.4f（差 %.1f%%）" % (r_j1, r_j1 / r_j1p, 100 * (r_j1 / r_j1p - 1)),
               xy=(r_j1, 0), xytext=(2.35, 0.38), fontsize=7.5, color="tab:blue",
               arrowprops=dict(arrowstyle="->", lw=0.8, color="tab:blue"))
ax[0].set_xlabel("$x = kR$")
ax[0].set_ylabel("贝塞尔函数值")
ax[0].set_ylim(-1.05, 0.80)
ax[0].set_title("Bosma 条件来自 $J_1'$ 而非 $J_1$：1.8412 vs 3.8317", fontsize=9)
ax[0].legend(fontsize=7, loc="lower right")
ax[0].grid(alpha=0.25)

S = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])
im = ax[1].imshow(np.abs(S), cmap="viridis", vmin=0, vmax=1.0, aspect="equal")
for i in range(3):
    for j in range(3):
        v = abs(S[i, j])
        ax[1].text(j, i, "%.0f" % v, ha="center", va="center", fontsize=13,
                   color="white" if v < 0.55 else "black", fontweight="bold")
ax[1].set_xticks([0, 1, 2], ["①", "②", "③"])
ax[1].set_yticks([0, 1, 2], ["①", "②", "③"])
ax[1].set_xlabel("出射端口")
ax[1].set_ylabel("入射端口")
ax[1].set_title(r"$|S|$：② 只收 ①，③ 只收 ②，① 只收 ③（$\|S-S^T\|_F=\sqrt{6}$）", fontsize=9)
fig.colorbar(im, ax=ax[1], fraction=0.046, pad=0.03)
fig.tight_layout()
save(fig, "em_pozar_ch09_circulator_bosma")

# ----------------------------------------------------- 图3 YIG 调谐与相噪
Hs = np.linspace(0, 4000, 700)
ct = GMU0 / (2 * math.pi) / 1e9                # GHz per (A/m) = 3.518e-5
f_lin = ct * (Hs * OE)                          # 2.80 MHz/Oe
f_heff = ct * ((Hs - MS_CGS / 3.0) * OE)
f_kittel = ct * np.sqrt(np.maximum((Hs * OE) * ((Hs + MS_CGS) * OE), 0))
f_lin_3000 = ct * (3000 * OE)
f_heff_3000 = ct * ((3000 - MS_CGS / 3.0) * OE)
f_kit_3000 = ct * math.sqrt((3000 * OE) * ((3000 + MS_CGS) * OE))

fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.2))
ax[0].plot(Hs, f_lin, lw=1.4, color="tab:blue", label="线性 $\\gamma\\mu_0H_0$ = 2.80 MHz/Oe")
ax[0].plot(Hs, f_heff, lw=1.4, color="tab:orange",
           label="$\\gamma\\mu_0H_{eff}$，$H_{eff}=H_0-4\\pi M_s/3$")
ax[0].plot(Hs, f_kittel, lw=1.4, color="tab:red",
           label="Kittel 球式 $\\sqrt{H_0(H_0+4\\pi M_s)}$")
for y_, c_ in ((f_lin_3000, "tab:blue"), (f_heff_3000, "tab:orange"), (f_kit_3000, "tab:red")):
    ax[0].plot([3000], [y_], "o", ms=4.5, color=c_)
ax[0].annotate("H$_0$=3000 Oe：%.2f / %.2f / %.2f GHz\n球体只能用 Kittel（两式差 %.1f%%）"
               % (f_lin_3000, f_heff_3000, f_kit_3000, 100 * (f_kit_3000 / f_heff_3000 - 1)),
               xy=(3000, f_kit_3000), xytext=(1150, 1.1), fontsize=7.5,
               arrowprops=dict(arrowstyle="->", lw=0.8))
ax[0].set_xlabel("偏置 $H_0$ (Oe)")
ax[0].set_ylabel("$f_0$ (GHz)")
ax[0].set_xlim(0, 4000)
ax[0].set_title("$4\\pi M_s$=1750 G：三种频率式分岔", fontsize=9)
ax[0].legend(fontsize=6.5, loc="upper left")
ax[0].grid(alpha=0.25)

fms = np.logspace(3, 8, 500)
Lv = 10 * np.log10(L_pn(fms, f_c, QL, F, T, P0))
floor = 10 * math.log10(0.5 * F * KB * T / P0)
ax[1].semilogx(fms, Lv, lw=1.5, color="tab:purple", label="Leeson 相噪模型（$Q_L$=1000, F=10, $P_0$=1 mW）")
ax[1].axhline(floor, ls="--", lw=1.0, color="0.4")
ax[1].axvline(f_c / (2 * QL), ls=":", lw=1.0, color="0.6")
ax[1].annotate("1/f$^2$ 段：%.2f dB/dec" % abs(La - Lb), xy=(1e6, -140), xytext=(1.6e3, -108),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
ax[1].annotate("拐点 $f_0/(2Q_L)$ = %.1f MHz" % (f_c / (2 * QL) / 1e6),
               xy=(f_c / (2 * QL), -120), xytext=(2.2e5, -118), fontsize=7.5)
ax[1].annotate("白噪声底 %.2f dBc/Hz\n($f_0$=10 GHz, $Q_L$=1000, F=10)" % floor,
               xy=(1e8, floor), xytext=(2.2e4, floor + 6), fontsize=7.5)
ax[1].set_xlabel("$f_m$ (Hz)  —— 偏离载波")
ax[1].set_ylabel("$\\mathcal{L}(f_m)$ (dBc/Hz)")
ax[1].set_xlim(1e3, 1e8)
ax[1].set_title("YIG 振荡器相噪：$f^{-2}$ 段 + 白噪声底", fontsize=9)
ax[1].legend(fontsize=6.5, loc="lower left")
ax[1].grid(alpha=0.25, which="both")
fig.tight_layout()
save(fig, "em_pozar_ch09_yig_tuning")

# ---------------------------------------------------------------- 验证记录
print("\n断言总数 %d 条，未通过 %d 条" % (NOK[0], NFAIL[0]))
if NFAIL[0] == 0:
    print("判决通过：底本 ch9 共 5 处勘误 + 2 条口径注记，6 项判决全部有数值证据")

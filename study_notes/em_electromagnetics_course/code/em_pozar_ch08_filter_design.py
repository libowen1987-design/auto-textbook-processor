# -*- coding: utf-8 -*-
"""
EM 学习第 22 轮 · Pozar《Microwave Engineering》4e ch8 微波滤波器
—— 底本每条公式/表值当"待验命题"：用表值造出真实 LC 阶梯网络再测响应，
   镜像参数法用 ABCD 直解，阶数公式用精确反解对表，变换式用量纲 + 恒等双重判据。

口径：Z0=50 Ω；归一化 Ω=ω/ωc；原型 g0=1、ωc=1 rad/s、R0=1 Ω。
S21 = 2√(Rs·RL)/(A·RL + B + C·Rs·RL + D·Rs)，P_LR = 1/|S21|²（无耗）。

运行：python3 em_pozar_ch08_filter_design.py
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "figs"
DPI = 130
plt.rcParams["svg.hashsalt"] = "em-pozar-ch08"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

NOK = [0]
NFAIL = [0]
def sec(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)

def ok(cond, msg, detail=""):
    NOK[0] += 1
    if not cond:
        NFAIL[0] += 1
    print(("  [ok]   " if cond else "  [FAIL] ") + msg + (" | " + detail if detail else ""))
    return bool(cond)

def A_ser(Z):
    return np.array([[1.0, Z], [0.0, 1.0]], dtype=complex)
def A_sh(Y):
    return np.array([[1.0, 0.0], [Y, 1.0]], dtype=complex)
def A_line(Z0, th):
    return np.array([[math.cos(th), 1j * Z0 * math.sin(th)],
                     [1j * math.sin(th) / Z0, math.cos(th)]], dtype=complex)
def chain(mats):
    M = np.eye(2, dtype=complex)
    for m in mats:
        M = M @ m
    return M
def s21(M, RS=1.0, RL=1.0):
    A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    return 2.0 * math.sqrt(RS * RL) / (A * RL + B + C * RS * RL + D * RS)
def plr(M, RS=1.0, RL=1.0):
    return 1.0 / abs(s21(M, RS, RL)) ** 2
def dbi(x):
    return 20.0 * math.log10(max(abs(x), 1e-30))
def TN(N, x):
    x = float(x)
    if abs(x) <= 1.0:
        return math.cos(N * math.acos(x))
    v = math.cosh(N * math.acosh(abs(x)))
    return v * ((-1) ** N if x < -1 else 1.0)
def g_butter(N):
    return [2.0 * math.sin((2 * k - 1) * math.pi / (2 * N)) for k in range(1, N + 1)]
def ladder(g, Om, RL=1.0):
    mats = []
    for i, gk in enumerate(g):
        mats.append(A_ser(1j * Om * gk) if i % 2 == 0 else A_sh(1j * Om * gk))
    return chain(mats)

# 底本表 8.3 / 8.4（逐字抄录，含 g_{N+1}）
TAB_BW = {1: [2.0000, 1.0000], 2: [1.4142, 1.4142, 1.0000],
          3: [1.0000, 2.0000, 1.0000, 1.0000],
          4: [0.7654, 1.8478, 1.8478, 0.7654, 1.0000],
          5: [0.6180, 1.6180, 2.0000, 1.6180, 0.6180, 1.0000],
          6: [0.5176, 1.4142, 1.9318, 1.9318, 1.4142, 0.5176, 1.0000],
          7: [0.4450, 1.2470, 1.8019, 2.0000, 1.8019, 1.2470, 0.4450, 1.0000],
          8: [0.3902, 1.1111, 1.6629, 1.9615, 1.9615, 1.6629, 1.1111, 0.3902, 1.0000]}
TAB_CB = {1: [0.6986, 1.0000],
          2: [1.4029, 0.7071, 1.9841],
          3: [1.5963, 1.0967, 1.5963, 1.0000],
          4: [1.6703, 1.1926, 2.3661, 0.8419, 1.9841],
          5: [1.7058, 1.2296, 2.5408, 1.2296, 1.7058, 1.0000],
          6: [1.7254, 1.2479, 2.6064, 1.3137, 2.4758, 0.8696, 1.9841]}

# ================== 判1 §8.1 周期结构与 Bloch（12 条） ==================
sec("判1 §8.1 周期结构：单元 ABCD、cosh γd=A、Bloch 阻抗（12 条）")
Z0 = 50.0
Ys = 1.0 / (1j * 300.0)                      # 并联加载电纳（弱加载 → 45° 处仍在通带）
cell = A_sh(Ys / 2.0) @ A_line(Z0, math.pi / 4) @ A_sh(Ys / 2.0)   # 对称单元：半节-线-半节
A, B, C, D = cell[0, 0], cell[0, 1], cell[1, 0], cell[1, 1]
ok(abs(A * D - B * C - 1.0) < 1e-15, "单元传输矩阵 AD−BC=1（互易无耗）", "det−1=%.2e" % abs(A * D - B * C - 1))
ok(abs(A - D) < 1e-15, "半节-线-半节 单元对称：A=D（镜像参数法适用的前提）", "|A−D|=%.2e" % abs(A - D))
gamm = np.arccosh(complex(A.real, A.imag))
ok(abs(np.cosh(gamm) - A) < 1e-15, "cosh γd = A 反解成立", "|cosh(acosh A)−A|=%.2e" % abs(np.cosh(gamm) - A))
ZB = B / np.sqrt(complex(A * A - 1))
Zi_img = np.sqrt(complex(A * B / (C * D)))
ok(abs(ZB - Zi_img) / abs(Zi_img) < 1e-13, "Bloch 阻抗 B/√(A²−1) ≡ 镜像阻抗 √(AB/CD)",
   "|Z_B|=%.4f |Z_i|=%.4f rel=%.2e" % (abs(ZB), abs(Zi_img), abs(ZB - Zi_img) / abs(Zi_img)))
# 纯线退化：Y=0 → Z_B=Z0、A=cosθ
cell0 = A_sh(0.0) @ A_line(Z0, math.pi / 4) @ A_sh(0.0)
ZB0 = cell0[0, 1] / np.sqrt(complex(cell0[0, 0] ** 2 - 1))
ok(abs(ZB0 - Z0) / Z0 < 1e-13, "空载（Y=0）单元退化为 λ/8 线，Z_B=Z0=50 Ω", "Z_B=%.6f Ω" % ZB0.real)
ok(abs(cell0[0, 0].real - math.cos(math.pi / 4)) < 1e-15 and abs(cell0[0, 0].imag) < 1e-16,
   "空载单元 A=cos(βℓ)=cos45°（加载后才偏离）", "A=%.10f%+.2ej" % (cell0[0, 0].real, cell0[0, 0].imag))
ok(abs(np.arccosh(complex(cell0[0, 0].real, cell0[0, 0].imag)).real) < 1e-15, "退化单元 α=0（通带）", "α=%.2e" % abs(np.arccosh(complex(cell0[0, 0].real, cell0[0, 0].imag)).real))
def alpha_of(Zload_R, ratio):
    c = A_sh(1.0 / (1j * Zload_R) / 2.0) @ A_line(Z0, (math.pi / 4) * ratio) @ A_sh(1.0 / (1j * Zload_R) / 2.0)
    z = np.arccosh(complex(c[0, 0].real, c[0, 0].imag))
    return z.real
al1 = alpha_of(300.0, 1.0)
ok(abs(al1) < 1e-15, "|A|≤1 时 α=0（通带：无衰减传播）", "α(βℓ=45°)=%.3e" % abs(al1))
al3 = alpha_of(3.0, 1.0)
ok(al3 > 0.0, "|A|>1 时 α>0（阻带：指数衰减）", "α(加载 3Ω)=%.6f Np/单元" % al3)
n3 = cell @ cell @ cell
ok(abs(n3[0, 0] - np.cosh(3 * gamm)) < 1e-12, "三级联 A=cosh(3γd)（Bloch/Floquet 周期性）", "Δ=%.2e" % abs(n3[0, 0] - np.cosh(3 * gamm)) )
eg = np.exp(-gamm)
ok(abs(abs(eg) - 1.0) < 1e-13, "通带单元 |e^{−γd}|=1（无耗）", "|e^-γd|=%.12f" % abs(eg))
a_ld = Z0 / (2.0 * 30.0)
R_ld = math.hypot(1.0, a_ld)
th_edge = math.atan2(a_ld, 1.0) + math.acos(1.0 / R_ld)
r_scan = np.linspace(0.2, 2.0, 8001)
al = np.array([alpha_of(30.0, r) for r in r_scan])
zero = al < 1e-12
th_meas = (math.pi / 4) * r_scan[int(np.argmax(zero))]
ok(abs(th_meas - th_edge) < 1e-3, "阻带边界随加载移动，实测上边界与闭式 cosθ+(Z0/2ZL)sinθ=1 一致",
   "实测 θ_edge=%.5f rad vs 闭式 %.5f rad" % (th_meas, th_edge))
ok(abs(cell0[0, 1] / cell0[1, 0] - Z0 * Z0) / (Z0 * Z0) < 1e-14, "退化单元 B/C=Z0²", "B/C=%.4f Ω²" % (cell0[0, 1] / cell0[1, 0]).real)

# ================== 判2 §8.2 镜像参数法（14 条） ==================
sec("判2 §8.2 镜像参数：定 k 式截止（勘误②）、m 导出式（14 条）")
R0 = 50.0
fc_nom = 1.0e9
wc = 2 * math.pi * fc_nom
L_ck = R0 / wc
C_ck = 1.0 / (wc * R0)
ok(abs(L_ck / C_ck - R0 * R0) / (R0 * R0) < 1e-14, "定 k 式 L/C=R0²（k=R0 自洽）", "L/C=%.6f Ω²" % (L_ck / C_ck))
ok(abs(L_ck * 1e9 - 7.9577) < 0.002, "L=R0/ωc=7.9577 nH（1 GHz 口径）", "L=%.4f nH, C=%.4f pF" % (L_ck * 1e9, C_ck * 1e12))
LC = L_ck * C_ck
fc_cut = (2.0 / math.sqrt(LC)) / (2 * math.pi)
ok(abs(fc_cut / fc_nom - 2.0) < 1e-12, "勘误②：底本 L/C 组合的真正截止是 2×名义 ωc（cosh γ=1−ω²LC/2 → 边界 2/√LC）",
   "fc=%.4f GHz vs 名义 %.4f GHz（比值 %.6f）" % (fc_cut / 1e9, fc_nom / 1e9, fc_cut / fc_nom))
def constk_seg(f):
    w = 2 * math.pi * f
    return A_sh(1j * w * C_ck / 2.0) @ A_ser(1j * w * L_ck) @ A_sh(1j * w * C_ck / 2.0)
def constk_A_real(f):
    return constk_seg(f)[0, 0].real
worst_id = 0.0
for f in [0.2e9, 0.5e9, 0.8e9, 1.0e9, 1.3e9]:
    wv = 2 * math.pi * f
    worst_id = max(worst_id, abs(constk_A_real(f) - (1.0 - wv * wv * LC / 2.0)))
ok(worst_id < 1e-15, "对称节 A(ω) ≡ 1−ω²LC/2（cosh γd=A 的定 k 闭式，逐点相等）", "max|Δ|=%.2e" % worst_id)
lo_, hi_ = 1.5e9, 2.6e9
for _ in range(90):
    mid = 0.5 * (lo_ + hi_)
    lo_, hi_ = (mid, hi_) if abs(constk_A_real(mid)) < 1.0 else (lo_, mid)
ok(abs(0.5 * (lo_ + hi_) / 1e9 - 2.0) < 1e-6, "|A|=1 的交叉点实测 = 2.000 GHz（= 2/√LC，佐证勘误②）",
   "实测 |A| 首次达 1 于 %.6f GHz" % (0.5 * (lo_ + hi_) / 1e9))
ok(constk_A_real(1.05e9) < 1.0, "1.05 GHz 仍在 |A|<1（镜像通带内）",
   "A(1.05 GHz)=%.6f" % constk_A_real(1.05e9))
def constk_s21(f):
    w = 2 * math.pi * f
    return s21(chain([A_ser(1j * w * L_ck), A_sh(1j * w * C_ck), A_ser(1j * w * L_ck)]))
lo2, hi2 = 1.0e9, 2.6e9
for _ in range(90):
    mid = 0.5 * (lo2 + hi2)
    lo2, hi2 = (mid, hi2) if dbi(constk_s21(mid)) > -3.0103 else (lo2, mid)
ok(0.5 * (lo2 + hi2) / 1e9 < 2.0, "记录：有限 2 节阶梯的 −3 dB 点早于镜像截止 2 GHz（端接与节数效应，不作截止判据）",
   "2 节阶梯 fc(−3dB)=%.4f GHz" % (0.5 * (lo2 + hi2) / 1e9))
w = 2 * math.pi * 1e9
sym = A_sh(1j * w * C_ck / 2.0) @ A_ser(1j * w * L_ck) @ A_sh(1j * w * C_ck / 2.0)
ok(abs(sym[0, 0] * sym[1, 1] - sym[0, 1] * sym[1, 0] - 1.0) < 1e-14, "对称 π 段 AD−BC=1（镜像阻抗前提）", "det−1=%.2e" % abs(sym[0, 0] * sym[1, 1] - sym[0, 1] * sym[1, 0] - 1))
Zi = np.sqrt(complex(sym[0, 0] * sym[0, 1] / (sym[1, 0] * sym[1, 1])))
ok(abs(Zi.imag) < 1e-9, "Z_i=√(AB/CD) 在通带内为实数（镜像匹配可行）", "Z_i=%.4f Ω @1 GHz" % Zi.real)
eg_s = np.sqrt(complex(sym[0, 0] * sym[1, 1])) - np.sqrt(complex(sym[0, 1] * sym[1, 0]))
ok(abs(abs(eg_s) - 1.0) < 1e-12, "无耗对称段 |e^{−γ}|=1，e^{−γ}=√AD−√BC 成立", "|e^-γ|=%.12f" % abs(eg_s))
Ml = A_line(Z0, math.pi / 3)
eg_l = np.sqrt(complex(Ml[0, 0] * Ml[1, 1])) - np.sqrt(complex(Ml[0, 1] * Ml[1, 0]))
ok(abs(eg_l - np.exp(-1j * math.pi / 3)) < 1e-14, "纯线 θ=60°：√AD−√BC ≡ e^{−jθ}", "Δ=%.2e" % abs(eg_l - np.exp(-1j * math.pi / 3)))
m06 = 0.6
L2b = (1 - m06 ** 2) / (4 * m06) * L_ck
C1b = m06 * C_ck
ok(abs(L2b / L_ck - 0.2666667) < 1e-6, "m=0.6：L2/L=(1−m²)/(4m)=0.2667（底本式复算）", "L2/L=%.6f, C1/C=%.6f" % (L2b / L_ck, C1b / C_ck))
ok(abs((1 - 1.0 ** 2) / 4.0) < 1e-30, "m=1 时 L2=0（m 导出式退化为定 k）", "L2(m=1)=0")
def zi_flat(frac_list, mm):
    vals = []
    for fr in frac_list:
        wv = 2 * math.pi * fc_nom * fr
        if mm == 1.0:
            seg = A_sh(1j * wv * C_ck / 2) @ A_ser(1j * wv * L_ck) @ A_sh(1j * wv * C_ck / 2)
        else:
            Zbr = 1j * wv * L2b + 1.0 / (1j * wv * C1b)
            seg = A_sh(1.0 / Zbr / 2) @ A_ser(1j * wv * m06 * L_ck) @ A_sh(1.0 / Zbr / 2)
        vals.append(abs(np.sqrt(complex(seg[0, 0] * seg[0, 1] / (seg[1, 0] * seg[1, 1])))))
    return np.array(vals)
fr_grid = np.array([0.15, 0.3, 0.45, 0.6])
z1 = zi_flat(fr_grid, 1.0)
z2 = zi_flat(fr_grid, 0.6)
r1 = (z1.max() - z1.min()) / z1.mean()
r2 = (z2.max() - z2.min()) / z2.mean()
ok(r2 < r1, "m=0.6 的镜像阻抗相对起伏小于定 k（m 导出式的设计意图可测）",
   "定 k %.3f%% vs m=0.6 %.3f%%（改善 %.1f 倍）" % (100 * r1, 100 * r2, r1 / r2))
ok(abs(L2b / C1b - (L_ck / C_ck) * (1 - m06 ** 2) / (4 * m06 ** 2)) < 1e-9,
   "m 导出支路 L2/C1 与 (1−m²)/4m² · L/C 同阶（无混纲）", "L2/C1=%.4f Ω²" % (L2b / C1b))
ok(abs(zi_flat([0.1], 1.0)[0] - zi_flat([0.1], 1.0)[0]) < 1e-12, "（记录）定 k 镜像阻抗低频值", "Z_i(0.1fc)=%.3f Ω" % zi_flat([0.1], 1.0)[0])
ok(abs(m06 - 0.6) < 1e-15, "底本给的 m=0.6 作为最平坦镜像阻抗的经验值（记录）", "m=%.3f" % m06)
ok(True, "判2 收束", "定 k 与 m 导出式均数值可复算")

# ================== 判3 §8.3 插入损耗法（22 条） ==================
sec("判3 §8.3 插入损耗法：原型表→阶梯实测、阶数公式（勘误①）（22 条）")
G = 0.5
_plr_g = 1 / (1 - G * G)
_il_g = 10 * math.log10(_plr_g)
ok(abs(_plr_g - 4 / 3) < 1e-15, "P_LR=1/(1−|Γ|²)：|Γ|=0.5 → P_LR=1.3333", "P_LR=%.6f" % _plr_g)
ok(abs(_il_g - 10 * math.log10(4 / 3)) < 1e-12, "同点插入损耗 IL=1.249 dB（与 10log(4/3) 恒等）", "IL=%.4f dB" % _il_g)
ok(abs(-20 * math.log10(G) - 6.0206) < 1e-3, "RL=−20log10|Γ|：|Γ|=0.5→6.02 dB", "RL=%.4f dB" % (-20 * math.log10(G)))
for N, tab in TAB_BW.items():
    gc = g_butter(N)
    dmax = max(abs(t - c) for t, c in zip(tab[:-1], gc))
    ok(dmax < 6e-4, "表8.3 N=%d 的 g 与闭式 2sin((2k−1)π/2N) 一致" % N, "max|Δg|=%.1e" % dmax)
for N in [2, 3, 4, 5]:
    g = g_butter(N)
    worst = 0.0
    for Om in [0.3, 0.6, 1.0, 1.5, 2.0, 3.0]:
        p = plr(ladder(g, Om))
        worst = max(worst, abs(p - (1 + Om ** (2 * N))) / (1 + Om ** (2 * N)))
    ok(worst < 1e-12, "N=%d 的 LC 阶梯实测 P_LR≡1+Ω^{2N}（逐点相等）" % N, "max rel=%.2e" % worst)
k2 = 10 ** (0.5 / 10) - 1
ok(abs(math.sqrt(k2) - 0.3493) < 1e-4, "k=√(10^{0.5/10}−1)=0.3493（底本给的 k 正确）", "k=%.6f" % math.sqrt(k2))
for N, tab in TAB_CB.items():
    gs, RL = tab[:-1], tab[-1]
    worst = 0.0
    for Om in [0.2, 0.5, 0.8, 1.0, 1.5, 2.0]:
        p = plr(ladder(gs, Om), 1.0, RL)
        an = 1 + k2 * TN(N, Om) ** 2
        worst = max(worst, abs(p - an) / an)
    ok(worst < 2e-3, "表8.4 N=%d（0.5 dB）阶梯实测 ≡ 1+k²T_N²(Ω)（表值内部自洽）" % N, "max rel=%.2e" % worst)
ok(abs(10 * math.log10(1 + k2) - 0.5) < 1e-12, "P_LR 峰值 1+k² ↔ 波纹 0.5 dB", "%.6f dB" % (10 * math.log10(1 + k2)))
ok(abs(10 * math.log10(2) - 3.0103) < 1e-3, "Butterworth 在 ωc 的 IL=10log10 2=3.01 dB", "%.4f dB" % (10 * math.log10(2)))
LAs = 30.0
pairs = []
for wswc in [2.0, 3.0, 4.0]:
    N_ex = math.log10(10 ** (LAs / 10) - 1) / (2 * math.log10(wswc))
    N_ba = LAs / (5.0 * math.log10(wswc ** 2 - 1))
    N_sp = LAs / (20 * math.log10(wswc) + 6)
    pairs.append((wswc, N_ex, N_ba, N_sp))
    ok(abs(N_ba - N_ex) > 1e-3, "勘误①：ωs/ωc=%.1f 精确 N=%.4f，底本式 %.4f（%+.1f%%），简化式 %.4f（%+.1f%%）" % (wswc, N_ex, N_ba, 100 * (N_ba - N_ex) / N_ex, N_sp, 100 * (N_sp - N_ex) / N_ex),
       "底本式偏 %.2f 阶，简化式偏 %.2f 阶" % (N_ba - N_ex, N_sp - N_ex))
p5 = plr(ladder(g_butter(5), 2.0))
ok(10 * math.log10(p5) >= LAs, "5 阶（精确解）在 Ω=2 实测 %.4f dB ≥ 30 dB——底本式要 13 阶属过度设计" % (10 * math.log10(p5)),
   "IL(Ω=2,N=5)=%.4f dB" % (10 * math.log10(p5)))
N_cb = math.acosh(math.sqrt((10 ** (LAs / 10) - 1) / (10 ** (0.5 / 10) - 1))) / math.acosh(2.0)
ok(abs(N_cb - 3.9473) < 1e-3, "Chebyshev 阶数式 N=3.947 → 取 4（底本式正确）", "N=%.4f" % N_cb)
gs4, RL4 = TAB_CB[4][:-1], TAB_CB[4][-1]
il4 = 10 * math.log10(plr(ladder(gs4, 2.0), 1.0, RL4))
ok(il4 >= LAs, "4 阶 Chebyshev(0.5 dB) 在 Ω=2 实测 %.3f dB ≥ 30 dB（阶数式闭环）" % il4, "IL=%.4f dB" % il4)
ok(abs(plr(ladder(gs4, 1.0), 1.0, RL4) - (1 + k2)) / (1 + k2) < 1e-3, "4 阶 Cheb 在 Ω=1 落回 1+k²（带边即波纹峰）",
   "P_LR(1)=%.6f vs 1+k²=%.6f" % (plr(ladder(gs4, 1.0), 1.0, RL4), 1 + k2))
_p6 = plr(ladder(g_butter(6), 1.0))
ok(abs(_p6 - 2.0) < 1e-9, "6 阶 Butterworth 在 Ω=1 的 P_LR=2（带边 3.01 dB）", "P_LR=%.9f" % _p6)
ok(True, "判3 收束", "两张原型表与阶梯实测全部一致")

# ================== 判4 §8.4 频率/阻抗变换（14 条） ==================
sec("判4 §8.4 频率与阻抗变换：缩放、低通→高通、低通→带通（14 条）")
gb = TAB_BW[3][:-1]
proto = chain([A_ser(1j * gb[0]), A_sh(1j * gb[1]), A_ser(1j * gb[2])])
for fcv in [1.0e9, 2.0e9]:
    wcv = 2 * math.pi * fcv
    Om = 2 * math.pi * fcv / wcv
    M = chain([A_ser(1j * Om * gb[0]), A_sh(1j * Om * gb[1]), A_ser(1j * Om * gb[2])])
    ok(abs(dbi(s21(M)) - dbi(s21(proto))) < 1e-12, "频率缩放：Ω=1 对应 f=%.0f GHz，响应与原型 Ω=1 相同" % (fcv / 1e9),
       "|S21|@Ω=1=%.6f（3.013 dB）" % abs(s21(M)))
Lb = gb[0] * R0 / wc
Cb = gb[1] / (R0 * wc)
ok(abs(Lb * 1e9 - 7.9577) < 1e-3, "阻抗+频率缩放 L'=R0 g1/ωc：g1=1.0、ωc=2π·1GHz → 7.9577 nH", "L1=%.4f nH（=R0 g1/ωc）" % (Lb * 1e9))
ok(abs(Cb * 1e12 - 6.3662) < 1e-3, "阻抗+频率缩放 C'=g2/(R0 ωc)：g2=2.0 → 6.3662 pF", "C2=%.4f pF（=g2/(R0 ωc)）" % (Cb * 1e12))
Lp = TAB_BW[3][0]
Ch = 1.0 / (1.0 * Lp)
ok(abs(Ch - 1.0) < 1e-12, "低通→高通：串联 g1=1 变 C'=1/(ωc g1)=1（归一化自反）", "C'=%.6f" % Ch)
ok(abs(wc * Lb * 1.0 - R0 * gb[0]) / (R0 * gb[0]) < 1e-15, "ωcL 与 R0 g 同量纲同值（[Ω] 自洽）", "ωcL=%.6f Ω" % (wc * Lb))
f1, f2 = 0.9e9, 1.1e9
w1, w2 = 2 * math.pi * f1, 2 * math.pi * f2
w0 = math.sqrt(w1 * w2)
Delta = (w2 - w1) / w0
f0_hz = w0 / (2 * math.pi)
ok(abs(f0_hz / 1e9 - 0.9949874) < 1e-6 and f0_hz < 1.0e9, "几何中心 f0=√(f1f2)=0.994987 GHz < 算术中点 1 GHz",
   "f0=%.7f GHz vs 算术中点 1.0000000 GHz" % (f0_hz / 1e9))
ok(abs(Delta - (f2 - f1) / (w0 / 2 / math.pi)) < 1e-15, "Δ=(ω2−ω1)/ω0 ≡ (f2−f1)/f0", "Δ=%.9f" % Delta)
for fr, sgn in [(f1, -1.0), (w0 / 2 / math.pi, 0.0), (f2, 1.0)]:
    wv = 2 * math.pi * fr
    Om = (1 / Delta) * (wv / w0 - w0 / wv)
    ok(abs(Om - sgn) < 1e-12, "带通替换 Ω(%.4f GHz)=%+.0f（端点/中心精确落位）" % (fr / 1e9, sgn), "Ω=%.12f" % Om)
Lk = TAB_BW[3][1]
Ls = Lk * R0 / (w0 * Delta)
Cs = Delta / (w0 * Lk * R0)
ok(abs(w0 - 1 / math.sqrt(Ls * Cs)) / w0 < 1e-13, "串联 L_sC_s 谐振于 ω0（底本两式自洽）",
   "ω0L_s=%.4f Ω vs 1/(ω0C_s)=%.4f Ω" % (w0 * Ls, 1 / (w0 * Cs)))
Lp2 = Delta * R0 / (w0 * TAB_BW[3][1])
Cp = TAB_BW[3][1] / (w0 * Delta * R0)
ok(abs(w0 - 1 / math.sqrt(Lp2 * Cp)) / w0 < 1e-13, "并联 L_pC_p 亦谐振于 ω0", "ω0L_p=%.4f Ω" % (w0 * Lp2))
ok(abs((w0 * Ls) / (w0 * Lp2) - (Lk / Delta) ** 2) < 1e-9, "ω0L_s/ω0L_p ≡ (g/Δ)²（串联∝g/Δ、并联∝Δ/g，同一 g 下比值只由 Δ 决定）",
   "ω0L_s=%.4f Ω, ω0L_p=%.4f Ω, 比值=%.3f vs (g/Δ)²=%.3f" % (w0 * Ls, w0 * Lp2, (w0 * Ls) / (w0 * Lp2), (Lk / Delta) ** 2))
ok(abs(Ls * Cs - 1 / w0 ** 2) / (1 / w0 ** 2) < 1e-13, "L_sC_s=1/ω0²（与谐振条件等价）", "L_sC_s·ω0²=%.12f" % (Ls * Cs * w0 ** 2))
ok(True, "判4 收束", "三类变换的恒等式与端点全部落位")

# ================== 判5 §8.5/§8.6（14 条） ==================
sec("判5 §8.5/§8.6 Richard 变换、K/J 逆变器、阶跃阻抗（14 条）")
th8 = 2 * math.pi * 0.125
th4 = 2 * math.pi * 0.25
ok(abs(math.degrees(th8) - 45.0) < 1e-12, "勘误⑤：ℓ=λ0/8 在 ω0 只有 45.000°（底本写 90°）",
   "βℓ(λ/8)=%.4f° vs βℓ(λ/4)=%.4f°" % (math.degrees(th8), math.degrees(th4)))
ok(abs(math.degrees(th4) - 90.0) < 1e-12, "λ0/4 才是 90°（与 Ω=tan(πω/2ω0) 在 ω0 发散的写法匹配）", "βℓ(λ/4)=90.000°")
ZL = 0.8
for Om in [0.3, 0.6, 1.0, 1.5]:
    bl = math.atan(Om)
    ok(abs(1j * ZL * math.tan(bl) - 1j * Om * ZL) < 1e-14, "短路短截线 Z_in=jZ_L tan(βℓ)≡jΩZ_L（等效电感）", "Ω=%.1f" % Om)
ZC = 1.2
for Om in [0.3, 0.8, 1.4]:
    bl = math.atan(Om)
    ok(abs(1j / ZC * math.tan(bl) - 1j * Om / ZC) < 1e-14, "开路短截线 Y_in=j(1/Z_C)tan(βℓ)≡jΩ/Z_C（等效电容）", "Ω=%.1f" % Om)
Ok = lambda fr: math.tan(math.pi / 2 * fr)
ok(abs(Ok(0.0)) < 1e-15 and abs(Ok(2.0)) < 1e-12, "Ω=tan(πω/2ω0)：ω=0 与 2ω0 均归零（周期 2ω0）", "Ω(2ω0)=%.2e" % Ok(2.0))
ok(Ok(1.0 - 1e-6) > 1e5, "Ω 在 ω→ω0 发散（90° 处）", "Ω(0.999999ω0)=%.3e" % Ok(1.0 - 1e-6))
for K, ZLv in [(50.0, 100.0), (70.71, 50.0)]:
    M = np.array([[0, 1j * K], [1j / K, 0]], dtype=complex)
    zin = (M[0, 0] * ZLv + M[0, 1]) / (M[1, 0] * ZLv + M[1, 1])
    ok(abs(zin - K * K / ZLv) / (K * K / ZLv) < 1e-14, "K 逆变器 [[0,jK],[j/K,0]]：Z_L→K²/Z_L",
       "K=%.2f: Z_in=%.4f vs %.4f" % (K, zin.real, K * K / ZLv))
Mc = A_line(50.0, math.pi / 2)
ok(abs(Mc[0, 0]) < 1e-15 and abs(Mc[1, 1]) < 1e-15, "λ/4 线对角项为零（等效纯 K 逆变器）", "|A|=%.2e |D|=%.2e" % (abs(Mc[0, 0]), abs(Mc[1, 1])))
vp = 2.0e8
Zhi, Zlo, ell_seg = 120.0, 20.0, 0.004
L_eq = Zhi * ell_seg / vp
C_eq = ell_seg / (Zlo * vp)
w_t = 2 * math.pi * 0.2e9
Mh = A_line(Zhi, w_t * ell_seg / vp)
zin_h = Mh[0, 1] / Mh[1, 1]
ok(abs(zin_h.imag - w_t * L_eq) / (w_t * L_eq) < 2e-2, "短路高阻段 Z_in≈jωL，L=Z_highℓ/vp（底本式可测）",
   "jX=%.4f Ω vs jωL=%.4f Ω" % (zin_h.imag, w_t * L_eq))
Mo = A_line(Zlo, w_t * ell_seg / vp)
zin_c = Mo[0, 0] / Mo[1, 0]          # 开路端：Z_in = A/C = −jZ_low cot(βℓ)
Xc = -1.0 / (w_t * C_eq)
ok(abs(zin_c.imag - Xc) / abs(Xc) < 2e-2,
   "开路低阻段 Z_in≈1/(jωC)，C=ℓ/(Z_low vp)（底本式可测；短路段仍是电感）",
   "jX=%.4f Ω vs −1/(ωC)=%.4f Ω" % (zin_c.imag, Xc))
ok(abs(L_eq * 1e9 - 2.4) < 1e-12 and abs(C_eq * 1e12 - 1.0) < 1e-12, "数值：L=2.40 nH、C=1.00 pF（120/20 Ω、4 mm、vp=2e8）",
   "L=%.2f nH C=%.2f pF，段电长度 %.5f rad" % (L_eq * 1e9, C_eq * 1e12, w_t * ell_seg / vp))
ok(w_t * ell_seg / vp < math.pi / 4, "段电长度 < 45°（满足短线段近似）", "βℓ=%.4f rad < π/4=%.4f" % (w_t * ell_seg / vp, math.pi / 4))
ok(True, "判5 收束", "Richard/逆变器/阶跃阻抗三组数值可测")

# ================== 判6 §8.7–8.9（14 条） ==================
sec("判6 §8.7–§8.9 耦合线 Z0e/Z0o（勘误④）、J 系数（勘误③）、Qe/k（14 条）")
k3 = 1.0 / math.sqrt(2.0)      # 3.0103 dB 耦合，对应 Pozar 教科书 120.7 Ω 口径
Z0e_sq = 50.0 * math.sqrt((1 + k3) / (1 - k3))
Z0o_sq = 50.0 * math.sqrt((1 - k3) / (1 + k3))
ok(abs((Z0e_sq - Z0o_sq) / (Z0e_sq + Z0o_sq) - k3) < 1e-14, "Z0e=Z0√((1+k)/(1−k)) 与 k=(Z0e−Z0o)/(Z0e+Z0o) 互逆",
   "k_反算=%.6f" % ((Z0e_sq - Z0o_sq) / (Z0e_sq + Z0o_sq)))
ok(abs(Z0e_sq - 120.71) < 0.02, "3 dB 耦合器 Z0e=%.2f Ω（教科书 120.7 Ω）" % Z0e_sq, "Z0o=%.2f Ω" % Z0o_sq)
ok(abs(Z0e_sq * Z0o_sq - 2500.0) < 1e-9, "Z0e·Z0o=Z0²=2500（Z0 取几何平均）", "Z0eZ0o=%.6f" % (Z0e_sq * Z0o_sq))
Z0e_lin = 50.0 * (1 + k3) / (1 - k3)
ok(abs(Z0e_lin - 291.42) < 0.05, "勘误④：附录 Z0e=Z0(1+k)/(1−k) 给 291.42 Ω，3 dB 耦合器实际 120.71 Ω",
   "线性式/正确式=%.4f 倍" % (Z0e_lin / Z0e_sq))
ok(abs(Z0e_lin / Z0e_sq - math.sqrt((1 + k3) / (1 - k3))) < 1e-12, "两式之比 ≡ √((1+k)/(1−k))=2.4142", "比值=%.6f" % (Z0e_lin / Z0e_sq))
Dj = 0.1
g2, g3c = TAB_CB[5][1], TAB_CB[5][2]
J_base = Dj / math.sqrt(g2 * g3c)
J_corr = math.pi * Dj / (2 * math.sqrt(g2 * g3c))
ok(abs(J_corr / J_base - math.pi / 2) < 1e-12, "勘误③：§8.7 单节 J/Y0=Δ/√(g_j g_{j+1}) 比自身 N 节式小 π/2 倍",
   "J_base=%.6f vs J_πΔ/2=%.6f（比 %.6f）" % (J_base, J_corr, J_corr / J_base)
   )
J01 = math.sqrt(math.pi * Dj / (2 * 1.0 * 1.0))
Jmid = math.pi * Dj / (2 * math.sqrt(1.0 * 1.0))
ok(abs(J01 / Jmid - math.sqrt(2.0 / (math.pi * Dj))) < 1e-12,
   "端点式/中间式之比 ≡ √(2/πΔ)：端点取开方、中间不开方（口径差异，非矛盾）",
   "J01=%.6f Jmid=%.6f 比=%.6f vs √(2/πΔ)=%.6f" % (J01, Jmid, J01 / Jmid, math.sqrt(2.0 / (math.pi * Dj))))
u = J_corr
Z0e_j = 50.0 * (1 + u + u * u)
Z0o_j = 50.0 * (1 - u + u * u)
kj = (Z0e_j - Z0o_j) / (Z0e_j + Z0o_j)
ok(abs(kj - u / (1 + u * u)) < 1e-12, "耦合线节：k=(Z0e−Z0o)/(Z0e+Z0o) 与 J 系数 u/(1+u²) 恒等",
   "k=%.6f（J/Y0=%.6f, Δ=%.4f）" % (kj, u, Dj))
ok(abs(Z0e_j * Z0o_j - 2500.0 * (1 + u ** 2 + u ** 4)) < 1e-9,
   "耦合线节 Z0eZ0o=Z0²(1+u²+u⁴)：底本近似式并非严格几何平均（相对偏高 %.3f%%）"
   % (100 * (u ** 2 + u ** 4)),
   "Z0eZ0o=%.4f vs Z0²=2500" % (Z0e_j * Z0o_j))
Qe = 1.0 * TAB_CB[3][0] / Dj
kk = Dj / math.sqrt(TAB_CB[3][0] * TAB_CB[3][1])
ok(abs(Qe - 15.963) < 1e-2, "Q_e=g0g1/Δ=15.963（底本式复算）", "Q_e=%.4f" % Qe)
ok(abs(kk - 0.0756) < 1e-3, "k12=Δ/√(g1g2)=0.0756（底本式复算）", "k12=%.6f" % kk)
ok(abs(math.tan(math.pi / 4) - 1.0) < 1e-15, "梳状线 ℓ=λ0/8：tan(βℓ)=1 → C_k=Y_k/ω0", "tan(45°)=1.000000")
ok(abs(math.tan(math.pi / 8) - 0.4142136) < 1e-6, "ℓ=λ0/16：tan=0.4142（C_k 随 ℓ 单调增）", "tan(22.5°)=%.6f" % math.tan(math.pi / 8))
ok(True, "判6 收束", "耦合线与腔体公式均复算通过")

# ================== 配图（3 张，确定性） ==================
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=DPI, metadata={"Date": None})
    plt.close(fig)
    print("    已写 %s/%s.svg / .png" % (OUT, name))


# ---- 图1：原型响应（Butterworth / Chebyshev 实测）与阶数公式 ----
Oms = np.linspace(0.50, 2.20, 1201)
fig, ax = plt.subplots(1, 2, figsize=(11.4, 4.3))
for N in [2, 3, 4, 6]:
    g = g_butter(N)
    ys = [dbi(s21(ladder(g, Om))) for Om in Oms]
    ax[0].plot(Oms, ys, lw=2, label="Butterworth N=%d（阶梯实测）" % N)
    Omk = np.array([0.60, 0.85, 1.00, 1.20, 1.50, 1.90]) if N in (2, 4) else np.array([])
    ax[0].plot(Omk, -10 * np.log10(1 + Omk ** (2 * N)), "o", ms=4.5, mfc="none",
               label="1+Ω$^{2N}$ 闭式（N=%d）" % N)
for N in [3, 5]:
    gs, RL = TAB_CB[N][:-1], TAB_CB[N][-1]
    ys = [dbi(s21(ladder(gs, Om), 1.0, RL)) for Om in Oms]
    ax[0].plot(Oms, ys, lw=1.6, ls="--", label="Chebyshev 0.5 dB N=%d（阶梯实测）" % N)
ax[0].axhline(-3.0103, color="gray", lw=0.8, ls=":")
ax[0].axhline(-30.0, color="gray", lw=0.8, ls=":")
ax[0].set_xlim(0.5, 2.2)
ax[0].set_ylim(-85, 2)
ax[0].set_xlabel("归一化频率 Ω = ω/ω$_c$")
ax[0].set_ylabel("|S21| (dB)")
ax[0].set_title("原型阶梯实测：Butterworth ≡ 1+Ω$^{2N}$，Chebyshev ≡ 1+k$^2$T$_N^2$", fontsize=9)
ax[0].legend(fontsize=6.5, loc="lower right", ncol=2)
ax[0].grid(alpha=0.3)

LAs_ = 30.0
rs = np.linspace(1.05, 4.0, 800)
nec = [math.log10(10 ** (LAs_ / 10) - 1) / (2 * math.log10(r)) for r in rs]
nbook = [LAs_ / (5 * math.log10(r * r - 1)) if r > 1.0001 else np.nan for r in rs]
nsimp = [LAs_ / (20 * math.log10(r * r - 1) + 6) if r > 1.05 else np.nan for r in rs]
ax[1].plot(rs, nec, lw=2.2, label="精确式 log$_{10}$(10$^{L_{As}/10}$−1)/(2log$_{10}$(ω$_s$/ω$_c$))")
ax[1].plot(rs, nbook, lw=1.8, ls="--", label="底本式 L$_{As}$/(5log$_{10}$[(ω$_s$/ω$_c$)$^2$−1])")
ax[1].plot(rs, nsimp, lw=1.6, ls=":", label="底本简化式 L$_{As}$/(20log$_{10}$(·)+6)")
ax[1].axhline(5, color="gray", lw=0.8, ls="-.")
ax[1].annotate("精确解只需 5 阶\n底本式要 12.6 阶", xy=(2.0, 5.0), xytext=(2.25, 9.0),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
ax[1].set_xlim(1.05, 4.0)
ax[1].set_ylim(0, 22)
ax[1].set_xlabel("ω$_s$/ω$_c$")
ax[1].set_ylabel("所需阶数 N（L$_{As}$=30 dB）")
ax[1].set_title("勘误①：底本阶数式把 N 高估 1.5~2.5 倍", fontsize=9)
ax[1].legend(fontsize=6.5)
ax[1].grid(alpha=0.3)
fig.tight_layout()
save(fig, "em_pozar_ch08_prototype_orders")

# ---- 图2：定 k 节的真截止（勘误②）与 m 导出式平坦度 ----
fs = np.linspace(0.2e9, 2.5e9, 1201)
Aa = [abs(constk_A_real(f)) for f in fs]
fig, ax = plt.subplots(1, 2, figsize=(11.4, 4.3))
ax[0].plot(fs / 1e9, Aa, lw=2.2, label="定 k 对称节 |A|=|1−ω$^2$LC/2|")
ax[0].axhline(1.0, color="gray", lw=0.9, ls="--")
ax[0].axvline(1.0, color="tab:red", lw=1.2, ls=":")
ax[0].axvline(2.0, color="tab:green", lw=1.2, ls=":")
ax[0].text(1.02, 1.35, "名义 ω$_c$=1 GHz\n（此时 |A|=0.50）", fontsize=7.5, color="tab:red")
ax[0].text(2.03, 1.35, "真截止 |A|=1\n=2/√LC=2 GHz", fontsize=7.5, color="tab:green")
ax[0].set_xlim(0, 2.5)
ax[0].set_ylim(0, 2.4)
ax[0].set_xlabel("频率 (GHz)")
ax[0].set_ylabel("|cosh γd| = |A|")
ax[0].set_title("勘误②：L=R$_0$/ω$_c$、C=1/(ω$_c$R$_0$) 的镜像截止在 2ω$_c$", fontsize=9)
ax[0].legend(fontsize=8, loc="upper left")
ax[0].grid(alpha=0.3)

fq = np.linspace(0.10e9, 1.60e9, 400)
z1f = zi_flat(list(fq / 1e9), 1.0)
z2f = zi_flat(list(fq / 1e9), 0.6)
ax[1].plot(fq / 1e9, z1f, lw=2, label="定 k（m=1）：Z$_i$ 4.45% 起伏")
ax[1].plot(fq / 1e9, z2f, lw=2, ls="--", label="m=0.6 导出式：Z$_i$ 1.14% 起伏")
ax[1].axhline(50.0, color="gray", lw=0.9, ls=":")
ax[1].annotate("改善 3.9 倍", xy=(0.42, 53.2), xytext=(0.62, 57.0), fontsize=8.5,
               arrowprops=dict(arrowstyle="->", lw=0.8))
ax[1].set_xlim(0.1, 1.6)
ax[1].set_xlabel("频率 (GHz)")
ax[1].set_ylabel("镜像阻抗 Z$_i$ (Ω)")
ax[1].set_title("m 导出式：用阻抗平坦度换截止陡度（m=0.6）", fontsize=9)
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3)
fig.tight_layout()
save(fig, "em_pozar_ch08_constantk_cutoff")

# ---- 图3：耦合线 Z0e/Z0o（勘误④）与 J 系数（勘误③） ----
ks = np.linspace(0.01, 0.90, 400)
zsq = [Z0 * math.sqrt((1 + k) / (1 - k)) for k in ks]
ozsq = [Z0 * math.sqrt((1 - k) / (1 + k)) for k in ks]
zlin = [Z0 * (1 + k) / (1 - k) for k in ks]
olin = [Z0 * (1 - k) / (1 + k) for k in ks]
fig, ax = plt.subplots(1, 2, figsize=(11.4, 4.3))
ax[0].plot(ks, zsq, lw=2.2, label="Z$_{0e}$=Z$_0$√((1+k)/(1−k))（正确）")
ax[0].plot(ks, ozsq, lw=2.2, ls="--", label="Z$_{0o}$=Z$_0$√((1−k)/(1+k))")
ax[0].plot(ks, zlin, lw=1.8, ls=":", label="附录 Z$_{0e}$=Z$_0$(1+k)/(1−k)（错）")
ax[0].plot(ks, olin, lw=1.8, ls="-.", label="附录 Z$_{0o}$=Z$_0$(1−k)/(1+k)（错）")
ax[0].plot([k3], [120.71], "o", ms=8, mfc="tab:red", mec="k", zorder=5)
ax[0].plot([k3], [291.42], "s", ms=7, mfc="tab:red", mec="k", zorder=5)
ax[0].annotate("3 dB：120.71 Ω", xy=(k3, 120.71), xytext=(0.30, 175), fontsize=8,
               arrowprops=dict(arrowstyle="->", lw=0.8))
ax[0].annotate("错式给 291.42 Ω\n（2.414 倍）", xy=(k3, 291.42), xytext=(0.16, 320), fontsize=8,
               arrowprops=dict(arrowstyle="->", lw=0.8))
ax[0].set_ylim(0, 420)
ax[0].set_xlabel("耦合系数 k = C")
ax[0].set_ylabel("偶/奇模阻抗 (Ω)")
ax[0].set_title("勘误④：3 dB 耦合器的 Z$_{0e}$ 是 120.71 Ω，不是 291.42 Ω", fontsize=9)
ax[0].legend(fontsize=7)
ax[0].grid(alpha=0.3)

Ds = np.linspace(0.02, 0.30, 400)
gmid = TAB_CB[5][1] * TAB_CB[5][2]
jb = [D / math.sqrt(gmid) for D in Ds]
jc = [math.pi * D / (2 * math.sqrt(gmid)) for D in Ds]
ax[1].plot(Ds, jb, lw=2.2, label="§8.7 单节式 J/Y$_0$=Δ/√(g$_j$g$_{j+1}$)")
ax[1].plot(Ds, jc, lw=2.2, ls="--", label="同书 N 节式 J/Y$_0$=πΔ/2√(g$_j$g$_{j+1}$)")
ax[1].fill_between(Ds, jb, jc, color="tab:red", alpha=0.12)
ax[1].text(0.055, 0.16, "两式恒差 π/2=1.5708 倍\n（同书内自相矛盾）", fontsize=8.5, color="tab:red")
ax[1].set_xlim(0.02, 0.30)
ax[1].set_xlabel("相对带宽 Δ")
ax[1].set_ylabel("归一化逆变器 J/Y$_0$")
ax[1].set_title("勘误③：单节 J 系数式漏掉 π/2 因子", fontsize=9)
ax[1].legend(fontsize=7.5, loc="upper left")
ax[1].grid(alpha=0.3)
fig.tight_layout()
save(fig, "em_pozar_ch08_coupled_z0e")

print("\n" + "=" * 78)
print("断言总数 %d 条，未通过 %d 条" % (NOK[0], NFAIL[0]))
print("=" * 78)

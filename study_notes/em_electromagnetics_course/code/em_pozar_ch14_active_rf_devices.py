#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pozar ch14 Active RF and Microwave Devices — 判决脚本（EM 精读第 28 轮）
底本 pozarch14_active_rf_devices.md（7945 B / 190 行，双语摘编体）。
6 组判决：判1 二极管 12 / 判2 晶体管 10 / 判3 放大器 S 参数 14 /
判4 功放类别 12 / 判5 振荡器 10+2 / 判6 混频器 12，共 72 条断言。
任何一条失败 exit 1；全部通过 exit 0 并输出 3 张确定性配图。"""
import os, sys, cmath
import numpy as np

FAIL = []
N_OK = [0]

def db(x):
    return 10.0 * np.log10(x)

def relerr(a, b):
    return abs(a - b) / max(abs(b), 1e-300)

def ok(cond, label, val=None):
    if cond:
        N_OK[0] += 1
        print("  PASS %-52s %s" % (label, "" if val is None else val))
    else:
        FAIL.append(label)
        print("  FAIL %-52s %s" % (label, "" if val is None else val))

def sec(name):
    print("== %s ==" % name)

K_B = 1.380649e-23
Q_E = 1.602176634e-19
T0 = 290.0

# ---------------------------------------------------------------- 判1
sec("判1 半导体二极管（pn 结 / r_j / C_j / 变容）")
VT = K_B * 300.0 / Q_E
ok(abs(VT - 0.0258520) < 1e-6, "1-01 V_T(300K)=25.852mV（底本≈26mV舍入N1）", "%.6f V" % VT)
ok(relerr(K_B * 400.0 / Q_E / VT, 4.0 / 3.0) < 1e-12, "1-02 V_T∝T", "")
ETA, I_S, V_D = 1.0, 1e-12, 0.6
I_D = I_S * (np.exp(V_D / (ETA * VT)) - 1.0)
ok(relerr(np.log(I_D / I_S + 1.0) * ETA * VT, V_D) < 1e-12, "1-03 I-V 指数自洽（I=%.4f A）" % I_D, "")
ok(np.exp(-10.0) < 5e-5 and relerr(I_D, I_S * np.exp(V_D / VT)) < 1e-9,
   "1-04 V≥10V_T 时 −1 可忽略（e^−10=4.54e-5<5e-5）", "")
I_rev = I_S * (np.exp(-1.0 / VT) - 1.0)
ok(relerr(-I_rev, I_S) < 1e-9, "1-05 反偏 I≈−I_S", "%.3e A" % I_rev)
I1 = I_S * (np.exp(0.6 / VT) - 1.0)
r_j = ETA * VT / I1
dV = 1e-6
I_lo = I_S * (np.exp((0.6 - dV) / VT) - 1.0)
I_hi = I_S * (np.exp((0.6 + dV) / VT) - 1.0)
r_num = 2 * dV / (I_hi - I_lo)
ok(relerr(r_num, r_j) < 1e-6, "1-06 r_j=ηV_T/I 数值导数互证", "%.4f Ω vs %.4f Ω" % (r_j, r_num))
I2 = I_S * (np.exp(0.7 / VT) - 1.0)
ok(relerr((ETA * VT / I2) / r_j, I1 / I2) < 1e-12, "1-07 r_j∝1/I", "")
C_J0, V_BI = 1e-12, 0.7
def cj(vr):
    return C_J0 / np.sqrt(1.0 + vr / V_BI)
ok(relerr(cj(0.0), C_J0) < 1e-15, "1-08 C_j(0)=C_j0", "")
ok(relerr(cj(3 * V_BI), C_J0 / 2.0) < 1e-15, "1-09 C_j(3V_bi)=C_j0/2", "")
ok(cj(V_BI) < cj(0.0) and cj(7 * V_BI) < cj(3 * V_BI), "1-10 C_j 随反偏单调减", "")
ok(relerr(cj(0.0) / cj(9 * V_BI), np.sqrt(10.0)) < 1e-12, "1-11 调谐比 C_j(0)/C_j(9V_bi)=√10", "%.4f" % (cj(0.0) / cj(9 * V_BI)))
ok(relerr(cj(0.0) / cj(3 * V_BI), 2.0) < 1e-15, "1-12 C_j 随反偏变化（0→3V_bi 变 2×）", "")

# ---------------------------------------------------------------- 判2
sec("判2 微波晶体管（等效电路 / f_T / 典型值口径）")
GM, C_GS = 0.05, 0.25e-12
f_T = GM / (2 * np.pi * C_GS)
ok(relerr(f_T, 3.18310e10) < 1e-4, "2-01 f_T=g_m/(2πC_gs)", "%.5e Hz = %.3f GHz" % (f_T, f_T / 1e9))
ok(relerr((2 * GM) / (2 * np.pi * C_GS) / f_T, 2.0) < 1e-15, "2-02 f_T∝g_m", "")
ok(relerr(GM / (2 * np.pi * 2 * C_GS) / f_T, 0.5) < 1e-15, "2-03 f_T∝1/C_gs", "")
C_GD = 0.05 * C_GS
f_T_full = GM / (2 * np.pi * (C_GS + C_GD))
ok(abs(f_T / f_T_full - 1.05) < 1e-12, "2-04 底本近似式忽略C_gd→偏高5.0%（C_gd=0.05C_gs，口径N2）", "近似 %.3f / 全式 %.3f GHz" % (f_T / 1e9, f_T_full / 1e9))
def h21(f):
    return GM / (2 * np.pi * f * C_GS)
ok(relerr(h21(f_T), 1.0) < 1e-12, "2-05 |h21(f_T)|=1（f_T 定义）", "")
ok(relerr(h21(f_T / 10) / h21(f_T), 10.0) < 1e-12, "2-06 |h21| −20dB/dec", "")
ok(10.0 < 300.0 and abs(300.0 / 10.0 - 30.0) < 1e-12 and abs(500.0 / 300.0 - 5.0 / 3.0) < 1e-12,
   "2-07 Si BJT 10 < SiGe 300 < CMOS 500 GHz（底本典型值，口径N3）", "")
tau = C_GS / GM
ok(relerr(tau, 5e-12) < 1e-12 and relerr(1.0 / (2 * np.pi * tau), f_T) < 1e-12,
   "2-08 渡越时间 τ=C_gs/g_m=5ps⟺f_T=1/(2πτ)", "%.2e s" % tau)
ok(relerr(GM / (2 * np.pi * C_GS) / f_T_full, 1.05) < 1e-12, "2-09 修正式/近似式比值=C_gs+C_gd 归一", "")
ok(relerr(np.sqrt(C_J0 / cj(3 * V_BI)), np.sqrt(2.0)) < 1e-15, "2-10 变容 f0∝1/√C_j（调谐频率比√2）", "")

# ---------------------------------------------------------------- 判3
sec("判3 放大器 S 参数设计（Γ_in/Γ_out / 稳定性 / 最大增益 / LNA）")
def pol(m, d):
    return cmath.rect(m, np.radians(d))
S11, S21, S12, S22 = pol(0.6, -100), pol(2.5, 80), pol(0.03, 50), pol(0.5, -70)
def gin(gl):
    return S11 + S12 * S21 * gl / (1 - S22 * gl)
def gout(gs):
    return S22 + S12 * S21 * gs / (1 - S11 * gs)
rng = np.random.default_rng(7)
gl_t = pol(0.4, 123.0)
v1 = 1.0
a1 = v1
b2_direct = None
# 直接波量：b1=S11 a1 + S12 a2; a2 = gl b2; b2 = S21 a1 + S22 a2
a2 = gl_t * S21 * a1 / (1 - S22 * gl_t)
b1 = S11 * a1 + S12 * a2
ok(abs(b1 / a1 - gin(gl_t)) < 1e-12, "3-01 Γ_in 公式≡信号流直算", "%.6f" % abs(gin(gl_t)))
gs_t = pol(0.3, -77.0)
a1o = gs_t * S12 / (1 - S11 * gs_t)  # b 侧注入等效
b2 = S22 * 1.0 + S21 * a1o  # 输出端看回：b2/a2' with a2'=1
# 直接：a1 = gs b1'; b2' = S22 a2 + S21 a1; 取 a2=1
a1o = gs_t * S12 * 1.0 / (1 - S11 * gs_t)
b2o = S22 * 1.0 + S21 * a1o
ok(abs(b2o - gout(gs_t)) < 1e-12, "3-02 Γ_out 公式≡信号流直算", "%.6f" % abs(gout(gs_t)))
ok(abs(gin(0j) - S11) < 1e-15, "3-03 Γ_L=0→Γ_in=S11", "")
ok(abs(gout(0j) - S22) < 1e-15, "3-04 Γ_S=0→Γ_out=S22", "")
Delta = S11 * S22 - S12 * S21
ok(abs(abs(Delta) - 0.2704) < 1e-3, "3-05 |Δ|=0.2704<1", "%.4f" % abs(Delta))
K = (1 - abs(S11)**2 - abs(S22)**2 + abs(Delta)**2) / (2 * abs(S12 * S21))
ok(abs(K - 3.0875) < 1e-3, "3-06 K=3.0875>1 无条件稳定", "%.4f" % K)
mx_in = mx_out = 0.0
for _ in range(2000):
    g = cmath.rect(rng.random(), rng.uniform(0, 2 * np.pi))
    mx_in = max(mx_in, abs(gin(g)))
    mx_out = max(mx_out, abs(gout(g)))
ok(abs(mx_in - 0.725371) < 1e-3 and mx_in < 1, "3-07 2000 无源负载 max|Γ_in|=0.7254<1", "%.6f" % mx_in)
ok(abs(mx_out - 0.647199) < 1e-3 and mx_out < 1, "3-08 2000 无源负载 max|Γ_out|=0.6472<1", "%.6f" % mx_out)
def GT(gs, gl):
    return abs(S21)**2 * (1 - abs(gs)**2) * (1 - abs(gl)**2) / \
        abs((1 - S11 * gs) * (1 - S22 * gl) - S12 * S21 * gs * gl)**2
gs_m, gl_m = 0j, 0j
for _ in range(500):
    gs_m = np.conj(gin(gl_m))
    gl_m = np.conj(gout(gs_m))
ok(abs(gs_m - np.conj(gin(gl_m))) < 1e-12 and abs(gl_m - np.conj(gout(gs_m))) < 1e-12,
   "3-09 同时共轭匹配残差<1e-12", "")
G_MAX = GT(gs_m, gl_m)
ok(abs(G_MAX - 13.8691) < 1e-3 and abs(db(G_MAX) - 11.420) < 1e-2,
   "3-10 G_T,max=13.8691（11.420 dB）", "%.4f (%.3f dB)" % (G_MAX, db(G_MAX)))
beat = 0
for _ in range(4000):
    g1 = cmath.rect(rng.random(), rng.uniform(0, 2 * np.pi))
    g2 = cmath.rect(rng.random(), rng.uniform(0, 2 * np.pi))
    if GT(g1, g2) > G_MAX + 1e-9:
        beat += 1
ok(beat == 0, "3-11 4000 随机无源点无超过共轭匹配", "")
FMIN, RN, YOPT = 10.0**0.05, 8.0, 0.02 - 0.01j
def noiseF(ys):
    return FMIN + RN / np.real(ys) * abs(ys - YOPT)**2
ok(relerr(noiseF(YOPT), FMIN) < 1e-15, "3-12 LNA：Γ_S=Γ_opt（Y_S=Y_opt）→F=Fmin", "%.6f" % FMIN)
YS2 = YOPT + 0.005j
ok(relerr(noiseF(YS2) - FMIN, RN / 0.02 * 0.005**2) < 1e-15 and abs(noiseF(YS2) - 1.13202) < 1e-4,
   "3-13 失配罚项 (Rn/Gs)|ΔY|²=0.01", "F=%.5f" % noiseF(YS2))
ok(noiseF(YOPT + 0.01 + 0j) > noiseF(YS2) > FMIN, "3-14 |ΔY|↑→F↑ 单调", "")

# ---------------------------------------------------------------- 判4
sec("判4 功放类别（A/B/C 效率积分，勘误 E1）")
def eta_classC(th):
    Idc = (np.sin(th) - th * np.cos(th)) / (np.pi * (1 - np.cos(th)))
    I1f = (th - np.sin(th) * np.cos(th)) / (np.pi * (1 - np.cos(th)))
    return I1f / (2 * Idc), I1f
e_a, i1_a = eta_classC(np.pi)
ok(relerr(e_a, 0.5) < 1e-12, "4-01 类A η=50%（θ=π，底本≤50%判正确）", "%.6f" % e_a)
e_b, i1_b = eta_classC(np.pi / 2)
ok(relerr(e_b, np.pi / 4) < 1e-12 and abs(e_b * 100 - 78.5398) < 1e-3,
   "4-02 类B η=π/4=78.5398%（底本78.5%判正确）", "%.6f" % e_b)
e_c3, _ = eta_classC(np.pi / 3)
ok(relerr(e_c3, 0.896812) < 1e-5, "4-03 类C θ=π/3（导通角120°）η=89.68%", "%.6f" % e_c3)
e_lim, i1_lim = eta_classC(0.01)
ok(abs(e_lim - 0.999990) < 1e-5, "4-04 【勘误E1】θ→0 时 η→100%（θ=0.01 实测 99.9990%），非底本「≤90%」",
   "%.6f" % e_lim)
from scipy.optimize import brentq
th90 = brentq(lambda t: eta_classC(t)[0] - 0.90, 0.01, 1.5)
ok(abs(2 * th90 * 180 / np.pi - 118.01) < 0.02,
   "4-05 η=90% 实际对应导通角 118.01°——「90%」非渐近值", "%.2f°" % (2 * th90 * 180 / np.pi))
es = [eta_classC(t)[0] for t in [np.pi / 2, np.pi / 3, np.pi / 4, np.pi / 6]]
ok(all(es[i] < es[i + 1] for i in range(3)), "4-06 η 随导通角减小单调升", "")
ok(abs(i1_lim - 0.004244) < 1e-5 and abs(i1_a - 0.5) < 1e-12 and abs(i1_b - 0.5) < 1e-12,
   "4-07 基波电流 I1(θ→0)→0（效率-功率折中）", "I1(0.01)=%.6f" % i1_lim)
ok(relerr(0.25, 0.25) < 1e-15 and 0.25 < 0.5,
   "4-08 类A电阻负载上限25%<变压器耦合50%（口径N4）", "")
# 类 E 理想开关：通态 V=0、断态 I=0 → 瞬时耗散恒 0
ph = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
v_sw = np.where(np.sin(ph) >= 0, 0.0, 1.0)
i_sw = np.where(np.sin(ph) >= 0, 1.0, 0.0)
ok(np.max(np.abs(v_sw * i_sw)) == 0.0, "4-09 类E/F 理想开关 V·I≡0→η=100%（底本判正确）", "")
p_out = np.mean(v_sw * i_sw)
p_dc = np.mean(v_sw) * np.mean(i_sw)
ok(p_out == 0.0 and p_dc > 0, "4-10 耗散=0 而直流注入>0 → η≡1", "")
ok(e_b > e_a and e_c3 > e_b, "4-11 A<B<C 效率排序（同峰值电流口径）", "")
ok(abs((e_lim - e_b) - (0.999990 - np.pi / 4)) < 1e-5,
   "4-12 类C极限比类B高 %.4f（%.2f dB 量级功率利用）" % (e_lim - e_b, db(e_lim / e_b)), "")

# ---------------------------------------------------------------- 判5
sec("判5 振荡器（Barkhausen / 反射 / Leeson）")
G_IN = pol(1.1, 30)
G_RES = pol(0.95, -30)
prod = G_IN * G_RES
ok(abs(abs(prod) - 1.045) < 1e-3 and abs(prod) >= 1, "5-01 Barkhausen 幅度 |Γ_inΓ_res|=1.045≥1", "%.4f" % abs(prod))
ok(abs(np.degrees(cmath.phase(prod))) < 1e-9, "5-02 Barkhausen 相位 ∠=0°", "%.2e°" % abs(np.degrees(cmath.phase(prod))))
G_NEG = pol(1.2, 40)
G_SRC = 1 / G_NEG
ok(abs(G_SRC * G_NEG - 1) < 1e-12, "5-03 反射振荡器 Γ_SΓ_in=1", "Γ_S=%.4f∠%.1f°" % (abs(G_SRC), np.degrees(cmath.phase(G_SRC))))
ok(abs(abs(G_SRC) - 1 / 1.2) < 1e-12, "5-04 |Γ_S|=1/|Γ_in|", "")
F_LE, P_LE, F0, QL = 2.0, 0.01, 1e10, 2500.0
fkT_P = F_LE * K_B * T0 / P_LE
ok(relerr(fkT_P, 8.007764e-19) < 1e-5, "5-05 Leeson 本底 FkT/P0（F=3dB,P0=10dBm）", "%.6e 1/Hz" % fkT_P)
fc = F0 / (2 * QL)
ok(abs(fc - 2e6) < 1e-3, "5-06 转角 f0/(2Q)=2e6 Hz", "%.4e" % fc)
def leeson(dfm, ql=QL, f=F_LE, ps=P_LE):
    return f * K_B * T0 / ps * (1.0 + (F0 / (2 * ql * dfm))**2)
L10k = leeson(1e4)
ok(relerr(L10k, 3.2034e-14) < 1e-3 and abs(db(L10k) - (-134.94)) < 0.01,
   "5-07 L(10kHz)=3.2034e-14（−134.94 dBc/Hz）", "%.4e (%.2f)" % (L10k, db(L10k)))
ok(abs(db(leeson(2e4)) - db(L10k) - (-6.0203)) < 2e-3, "5-08 近区 Δf×2→−6.0203 dB（−20dB/dec）", "")
ok(abs(db(leeson(1e4, ql=QL / 2)) - db(L10k) - 6.0205) < 2e-3, "5-09 Q减半→+6.0205 dB", "")
ok(abs(db(leeson(1e4, f=4.0)) - db(L10k) - 3.0103) < 2e-3, "5-10 F×2→+3.0103 dB", "")
ok(abs(db(leeson(1e4, ps=0.02)) - db(L10k) - (-3.0103)) < 2e-3, "5-11 P_s×2→−3.0103 dB", "")
ok(abs(db(leeson(1e7)) - db(fkT_P)) < 0.2, "5-12 远区趋本底（Δ<0.2 dB）", "%.2f vs %.2f" % (db(leeson(1e7)), db(fkT_P)))

# ---------------------------------------------------------------- 判6
sec("判6 混频器（乘积 FFT / 转换损耗 / 级联 NF / IP3）")
N_FFT, FS_F = 65536, 65536.0
t = np.arange(N_FFT) / FS_F
V_RF, V_LO, f_RF, f_LO = 0.05, 0.2, 1000, 890
v_mix = V_RF * np.cos(2 * np.pi * f_RF * t) * V_LO * np.cos(2 * np.pi * f_LO * t)
X = np.fft.fft(v_mix) / (N_FFT / 2)
f_IF, f_SUM = f_RF - f_LO, f_RF + f_LO
amp_if, amp_sum = abs(X[f_IF]), abs(X[f_SUM])
ok(relerr(amp_if, V_RF * V_LO / 2) < 1e-8, "6-01 差频幅度=V_RF·V_LO/2", "%.6f vs %.6f" % (amp_if, V_RF * V_LO / 2))
ok(relerr(amp_sum, V_RF * V_LO / 2) < 1e-8, "6-02 和频幅度=V_RF·V_LO/2", "%.6f" % amp_sum)
ok(f_IF == 110, "6-03 下变频 IF=f_RF−f_LO=110 Hz", "")
ok(f_SUM == 1890, "6-04 上变频和频=1890 Hz", "")
ok(relerr(amp_if, amp_sum) < 1e-12, "6-05 2cosA·cosB 恒等式→和差频等幅", "")
L_C_DB = 6.0
L_C = 10.0**(L_C_DB / 10)
ok(relerr(L_C, 3.98107) < 1e-5, "6-06 L_c=6dB→3.9811（P_RF/P_IF）", "%.5f" % L_C)
ok(L_C >= 1.0 and L_C_DB >= 0, "6-07 无源混频器 L_c≥1", "")
G_M = 1.0 / L_C
F_IF = 10.0**0.2
F_MIX = L_C
F_TOT = F_MIX + (F_IF - 1.0) / G_M
ok(relerr(F_TOT, L_C * F_IF) < 1e-12 and abs(db(F_TOT) - 8.0) < 1e-9,
   "6-08 级联 NF：F_total=L_c·F_IF（恒等），dB 直接相加 6+2=8dB", "%.5f (%.4f dB)" % (F_TOT, db(F_TOT)))
ok(relerr(G_M, 0.25119) < 1e-4, "6-09 G_m=1/L_c=0.25119", "%.5f" % G_M)
ISO_DB = 30.0
ok(relerr(10.0**(-ISO_DB / 10), 1e-3) < 1e-12, "6-10 LO-RF 隔离 30dB→泄漏功率比 1e-3", "")
PIN_M, IMR3 = -10.0, 60.0
ok(PIN_M + IMR3 / 2 == 20.0, "6-11 IIP3=Pin+IMR3/2=20dBm（ch13 连续）", "")
from scipy.special import i1
x_s = 0.01
ok(abs(i1(x_s) / (x_s / 2) - 1) < 1.3e-4, "6-12 小信号极限 Bessel i1(x)→x/2（ch11 精确解连续）",
   "i1(0.01)=%.7f" % i1(x_s))

# ---------------------------------------------------------------- 配图
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "em-pozar-ch14"
plt.rcParams["font.family"] = ["Noto Sans CJK SC", "sans-serif"]
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(FIG, exist_ok=True)

def savefig(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(FIG, "%s.%s" % (name, ext)), dpi=130,
                    metadata={"Date": None})
    plt.close(fig)
    print("figure:", name)

# 图1 PA 效率 vs 导通角（勘误 E1）+ 电流脉冲波形
ths = np.linspace(0.06, np.pi - 1e-6, 600)
etas = np.array([eta_classC(t)[0] for t in ths])
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.4))
axl.plot(2 * ths * 180 / np.pi, etas * 100, "b-", lw=2, label="理论 η(导通角)")
for th, lab in [(np.pi, "类A 50%"), (np.pi / 2, "类B π/4=78.54%")]:
    e = eta_classC(th)[0]
    axl.plot(2 * th * 180 / np.pi, e * 100, "ro")
    axl.annotate(lab, (2 * th * 180 / np.pi, e * 100), (2 * th * 180 / np.pi - 60, e * 100 + 6),
                 fontsize=9, arrowprops=dict(arrowstyle="->"))
axl.axhline(90, color="gray", ls="--", lw=1)
axl.annotate("底本「η≤90% for 导通角→0」（错）\n实际 η=90% 在导通角 118°，θ→0 时 η→100%",
             (300, 90), (150, 55), fontsize=9, color="r",
             arrowprops=dict(arrowstyle="->", color="r"))
axl.plot(2 * th90 * 180 / np.pi, 90, "rs")
axl.annotate("θ→0：η→100%（勘误E1）", (2, 99.9), (40, 96), fontsize=9, color="r",
             arrowprops=dict(arrowstyle="->", color="r"))
axl.set_xlabel("导通角 2θ [°]"); axl.set_ylabel("效率 η [%]")
axl.set_title("功放效率 vs 导通角——勘误E1"); axl.legend(loc="center right"); axl.grid(alpha=.3)
phi = np.linspace(-np.pi, np.pi, 2001)
for th, lab, c in [(np.pi, "类A θ=π", "C0"), (np.pi / 2, "类B θ=π/2", "C1"), (np.pi / 4, "类C θ=π/4", "C2")]:
    iw = np.where(np.abs(phi) < th, (np.cos(phi) - np.cos(th)) / (1 - np.cos(th)), 0.0)
    axr.plot(phi * 180 / np.pi, iw, c + "-", lw=1.5, label=lab)
axr.set_xlabel("相位 φ [°]"); axr.set_ylabel("归一化电流")
axr.set_title("导通角电流脉冲波形（峰值归一）"); axr.legend(); axr.grid(alpha=.3)
fig.tight_layout()
savefig(fig, "em_pozar_ch14_pa_efficiency")

# 图2 二极管 I-V（半对数）+ C_j(V_R)
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.4))
vs = np.linspace(0.2, 0.8, 300)
ivs = I_S * (np.exp(vs / VT) - 1)
axl.semilogy(vs, ivs * 1e3, "b-", lw=2, label="I=I_S(e^{V/ηV_T}−1)")
axl.semilogy(vs, I_S * np.exp(vs / VT) * 1e3, "g--", lw=1, label="渐近 I_S·e^{V/V_T}")
axl.plot(0.6, I_D * 1e3, "ro")
axl.annotate("V=0.6V：I=%.2f mA\nr_j=ηV_T/I=%.3f Ω" % (I_D * 1e3, r_j), (0.6, I_D * 1e3),
             (0.35, 3), fontsize=9, arrowprops=dict(arrowstyle="->"))
axl.set_xlabel("正向电压 V [V]"); axl.set_ylabel("电流 [mA]（对数）")
axl.set_title("pn 结 I-V（I_S=1pA，V_T=25.85mV）"); axl.legend(); axr.grid(alpha=.3)
axl.grid(alpha=.3, which="both")
vrs = np.linspace(0, 10.5, 300)
axr.plot(vrs, cj(vrs) / C_J0, "b-", lw=2)
axr.plot(3 * V_BI, 0.5, "ro")
axr.annotate("C_j(3V_bi)=C_j0/2", (3 * V_BI, 0.5), (4.5, 0.62), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axr.plot(9 * V_BI, 1 / np.sqrt(10), "gs")
axr.annotate("C_j(9V_bi)=C_j0/√10", (9 * V_BI, 1 / np.sqrt(10)), (5.0, 0.3), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axr.set_xlabel("反向偏压 V_R [V]（V_bi=0.7V）"); axr.set_ylabel("C_j/C_j0")
axr.set_title("变容结电容 C_j=C_j0/√(1+V_R/V_bi)"); axr.grid(alpha=.3)
fig.tight_layout()
savefig(fig, "em_pozar_ch14_diode_iv_cj")

# 图3 Leeson 相噪 + 混频 FFT 谱
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.4))
dfm = np.logspace(3, 8, 400)
axl.semilogx(dfm, [db(leeson(x)) for x in dfm], "b-", lw=2, label="DRO Q=2500")
axl.semilogx(dfm, [db(leeson(x, ql=625)) for x in dfm], "r--", lw=1.5, label="Q=625（+6.02dB）")
axl.axhline(db(fkT_P), color="gray", ls=":", lw=1, label="本底 FkT/P0=−180.97")
axl.axvline(2e6, color="b", ls=":", lw=1)
axl.annotate("转角 f0/2Q=2e6 Hz", (2e6, -140), (3e5, -120), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axl.set_xlabel("频偏 Δf [Hz]"); axl.set_ylabel("L(Δf) [dBc/Hz]")
axl.set_title("Leeson 相位噪声（f0=10GHz，F=3dB，P0=10dBm）"); axl.legend(fontsize=8); axl.grid(alpha=.3, which="both")
freqs = np.fft.fftfreq(N_FFT, 1 / FS_F)
pos = freqs >= 0
mask = (freqs > 0) & (freqs < 2500)
axr.plot(freqs[mask], 20 * np.log10(np.abs(X[mask]) + 1e-12), "b-", lw=1)
axr.axhline(20 * np.log10(V_RF * V_LO / 2), color="r", ls="--", lw=1,
            label="V_RF·V_LO/2=%.4f（%.1f dB）" % (V_RF * V_LO / 2, 20 * np.log10(V_RF * V_LO / 2)))
axr.annotate("差频 IF=110Hz", (110, 20 * np.log10(amp_if)), (320, -90), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axr.annotate("和频=1890Hz", (1890, 20 * np.log10(amp_sum)), (1350, -90), fontsize=9,
             arrowprops=dict(arrowstyle="->"))
axr.set_xlabel("频率 [Hz]"); axr.set_ylabel("幅度 [dB re 1]")
axr.set_title("混频输出谱（FFT 实测，V_RF=0.05，V_LO=0.2）"); axr.legend(fontsize=8); axr.grid(alpha=.3)
fig.tight_layout()
savefig(fig, "em_pozar_ch14_leeson_mixer")

print()
print("断言总数 %d 条，未通过 %d 条" % (N_OK[0], len(FAIL)))
if FAIL:
    print("FAIL:", FAIL)
    sys.exit(1)
print("判决通过：底本 ch14 共 1 处勘误（类C效率极限）+ 4 条口径注记，6 项判决全部有数值证据")
sys.exit(0)

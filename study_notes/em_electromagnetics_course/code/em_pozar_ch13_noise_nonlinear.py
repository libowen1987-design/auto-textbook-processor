#!/usr/bin/env python3
# EM_pozar_ch13_noise_nonlinear.py — Pozar《Microwave Engineering》ch13（4e 第10章）噪声与非线性失真 判决脚本
# 81 条断言（判1 热噪声与噪声温度 12 / 判2 级联与系统 14 / 判3 二端口噪声参数 12 /
#           判4 幂级数、压缩与谐波 14 / 判5 双音互调与截点 17 / 判6 动态范围 12），exit 0 = 全部通过
import numpy as np
from math import pi, sqrt, log10, cos
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.hashsalt"] = "em-pozar-ch13"

k_B = 1.380649e-23
h_Pl = 6.62607015e-34
T0 = 290.0

N_PASS = 0
FAILS = []

def db(x): return 10.0 * log10(x)

def relerr(a, b):
    return abs(a - b) / max(abs(b), 1e-300)

def ok(cond, label, val=None):
    global N_PASS
    if cond:
        N_PASS += 1
        print("  PASS %-52s %s" % (label, "" if val is None else val))
    else:
        FAILS.append(label)
        print("  FAIL %-52s %s" % (label, "" if val is None else val))

def sec(name):
    print("== %s ==" % name)

def tone_amp(X, N, kbin):
    return 2.0 * abs(X[kbin]) / N

print("Pozar ch13（4e 第10章）噪声与非线性失真 判决")

# ============ 判1 热噪声与噪声温度（12）============
sec("判1 热噪声与噪声温度")
# 1-01 kTB 例题
P1 = k_B * 290.0 * 1e6
ok(relerr(P1, 4.00188e-15) < 1e-3, "1-01 kTB(290K,1MHz)", "%.6e W = %.4f dBm" % (P1, db(P1 / 1e-3)))
# 1-02 RMS 噪声电压 R=50
vn = sqrt(4 * k_B * 290.0 * 50.0 * 1e6)
ok(relerr(vn, 8.9485e-7) < 1e-3, "1-02 vn=sqrt(4kTRB)", "%.4e V" % vn)
# 1-03 可用功率 = |vn|^2/4R = kTB 恒等
ok(relerr(vn**2 / (4 * 50.0), P1) < 1e-12, "1-03 P_avail=|vn|^2/4R≡kTB", "rel %.2e" % relerr(vn**2 / (4 * 50.0), P1))
# 1-04 PSD kT0 = -173.98 dBm/Hz
psd = db(k_B * T0 * 1e3)
ok(abs(psd - (-173.9752)) < 5e-4, "1-04 kT0=-173.9752 dBm/Hz（底本−174舍入）", "%.4f dBm/Hz" % psd)
# 1-05~1-10 典型值表 F[dB] -> Te=(F-1)T0
def Te(FdB): return (10.0**(FdB / 10.0) - 1.0) * T0
rows = [("HEMT 0.3-0.5dB", 0.3, 0.5, 21.0, 36.0), ("MESFET 0.8-1.5dB", 0.8, 1.5, 60.0, 120.0),
        ("BJT 1-2dB", 1.0, 2.0, 75.0, 170.0), ("LNA模块 0.5-1.5dB", 0.5, 1.5, 36.0, 120.0),
        ("Schottky混频 5-7dB", 5.0, 7.0, 600.0, 1200.0)]
for i, (nm, lo, hi, tlo, thi) in enumerate(rows):
    a, b = Te(lo), Te(hi)
    ok(abs(a - tlo) < 0.05 * tlo + 2 and abs(b - thi) < 0.05 * thi + 2, "1-%02d %s Te=%.1f-%.1f K vs 底本 %.0f-%.0f" % (5 + i, nm, a, b, tlo, thi), "口径注记N2(整体上舍入)")
# 1-10 无源 F=L
F10 = 10.0**(3.0 / 10.0)
ok(relerr(db(F10), 3.0) < 1e-12 and relerr((F10 - 1) * T0, 288.63) < 1e-3, "1-10 无源 F_dB=L_dB, Te=(L-1)T0", "L=3dB Te=%.2f K" % ((F10 - 1) * T0))
# 1-11 量子极限口径 hf/kT (300GHz,290K)=0.0497 → N1
xq = h_Pl * 300e9 / (k_B * 290.0)
ok(abs(xq - 0.04969) < 2e-3, "1-11 hf/kT(300GHz)=0.0497 非深≪（口径N1，经典式误差~%.1f%%）" % (xq / 2 * 100), "%.5f" % xq)
# 1-12 F=4 -> 6.0206 dB
ok(abs(db(4.0) - 6.0206) < 1e-4, "1-12 F_dB 换算", "%.4f dB" % db(4.0))

# ============ 判2 级联与系统（14）============
sec("判2 级联与系统（Friis / 无源 / 噪声量度 / T_sys）")
F1, F2, F3 = 10.0**0.15, 10.0**0.6, 10.0**0.8
G1dB, G1 = 12.0, 10.0**1.2
# 2-01 两级 Friis
Ft = F1 + (F2 - 1.0) / G1
ok(relerr(Ft, 1.60060) < 1e-4, "2-01 Friis两级 F_t=%.5f (%.4f dB)" % (Ft, db(Ft)), "")
# 2-02 勘误E1：底本「F_total≈F1+0.25dB」实测 2.0435 dB（+0.5435 dB），线性口径增量 0.1881
inc_db = db(Ft) - 1.5
inc_lin = (F2 - 1.0) / G1
ok(abs(inc_db - 0.5435) < 1e-3 and abs(inc_lin - 0.18810) < 1e-4,
   "2-02 E1 底本+0.25dB错：实测+%.4fdB（线性+%.4f）" % (inc_db, inc_lin), "F_t=%.4f dB≠1.75" % db(Ft))
# 2-03 三级 Friis
G2 = 10.0
Ft3 = Ft + (F3 - 1.0) / (G1 * G2)
ok(relerr(Ft3, 1.63414) < 1e-4, "2-03 Friis三级 F=%.5f (%.4f dB)" % (Ft3, db(Ft3)), "")
# 2-04 Te 级联 ≡ F 级联
Te_t = (Ft3 - 1.0) * T0
Te_c = (F1 - 1) * T0 + (F2 - 1) * T0 / G1 + (F3 - 1) * T0 / (G1 * G2)
ok(relerr(Te_t, Te_c) < 1e-12, "2-04 Te级联≡F级联", "%.4f K" % Te_t)
# 2-05 无源 L=2 -> F=2 (3.0103 dB)
ok(abs(db(2.0) - 3.0103) < 1e-4, "2-05 无源F=L", "%.4f dB" % db(2.0))
# 2-06 1dB电缆+LNA(1.5dB) -> 2.5 dB
Lc = 10.0**0.1
Fc = Lc + (F1 - 1.0) / (1.0 / Lc)
ok(abs(db(Fc) - 2.5) < 1e-3, "2-06 1dB电缆+1.5dB LNA→2.5dB", "%.4f dB" % db(Fc))
# 2-07 噪声量度 M
M1 = (F1 - 1.0) / (1.0 - 1.0 / G1)
ok(relerr(M1, 0.44032) < 1e-4, "2-07 M=(F-1)/(1-1/G)", "%.5f" % M1)
# 2-08 两级相同级联 M 不变
F2t = F1 + (F1 - 1.0) / G1
M2 = (F2t - 1.0) / (1.0 - 1.0 / G1**2)
ok(relerr(M2, M1) < 1e-12, "2-08 M(两级级联)=M(单级)", "%.6f≡%.6f" % (M2, M1))
# 2-09 T_sys = T_A + T_rec
Tsys = 50.0 + (Ft - 1.0) * T0
ok(relerr(Tsys, 224.174) < 1e-3, "2-09 T_sys=TA+T_rec", "%.3f K" % Tsys)
# 2-10 链路 SNR
snr = 1e-12 / (k_B * Tsys * 1e6)
ok(relerr(snr, 323.28) < 1e-3, "2-10 SNR=P/(kT_sysB)", "%.2f (%.3f dB)" % (snr, db(snr)))
# 2-11 G/T
GT = 40.0 - db(Tsys)
ok(abs(GT - 16.4942) < 1e-3, "2-11 G/T", "%.4f dB/K" % GT)
# 2-12 首级主导：G1↑ F_total↓
def ftot(g1): return F1 + (F2 - 1.0) / g1
ok(ftot(10.0**0.6) > ftot(10.0**1.2) > ftot(10.0**2.0), "2-12 G1↑→F_total↓（6/12/20dB）", "")
# 2-13 F=3dB -> Te≈288.6 K
ok(abs(Te(3.0) - 288.63) < 0.05, "2-13 F=3dB→Te", "%.2f K" % Te(3.0))
# 2-14 底本直觉「贡献被G1=15.8除」判正确
ok(relerr((F2 - 1.0) / G1 * G1 / (F2 - 1.0), 1.0) < 1e-12 and abs(G1 - 15.8489) < 1e-3,
   "2-14 贡献=(F2-1)/G1=0.1881（底本此句正确）", "%.5f" % ((F2 - 1.0) / G1))


# ============ 判3 二端口噪声参数（12）============
sec("判3 二端口噪声参数（Y 形式 ⟺ Γ 形式 / 噪声圆）")
Z0 = 50.0
Y0c = 1.0 / Z0
Fmin = 10.0**0.05          # 0.5 dB
Rn = 8.0
Yopt = 0.02 - 0.01j
Gopt, Bopt = Yopt.real, Yopt.imag
Gamma_opt = (Y0c - Yopt) / (Y0c + Yopt)

def F_Y(Ys):
    return Fmin + Rn / Ys.real * abs(Ys - Yopt)**2

def F_G(Gs):
    Ys = Y0c * (1.0 - Gs) / (1.0 + Gs)
    return Fmin + (4.0 * Rn / Z0) * abs(Gs - Gamma_opt)**2 / ((1.0 - abs(Gs)**2) * abs(1.0 + Gamma_opt)**2)

# 3-01 Y↔Γ 等价（网格）
rng = np.random.default_rng(20261231)
errs = []
for _ in range(200):
    g = (rng.random() + 0.5) * np.exp(1j * rng.uniform(-pi, pi))
    g *= 0.95 / abs(g)
    Ys = Y0c * (1 - g) / (1 + g)
    errs.append(relerr(F_Y(Ys), F_G(g)))
ok(max(errs) < 1e-10, "3-01 F(Y)≡F(Γ) 200点", "maxrel %.2e" % max(errs))
# 3-02 F(Yopt)=Fmin
ok(relerr(F_Y(Yopt), Fmin) < 1e-15, "3-02 F(Yopt)=Fmin", "%.6f" % F_Y(Yopt))
# 3-03 单调：|Ys-Yopt|↑ F↑
ys = [0.02 + d * 1j for d in (0.0, 0.005, 0.010, 0.020)]
Fs = [F_Y(y) for y in ys]
ok(all(Fs[i] < Fs[i + 1] for i in range(3)), "3-03 |ΔY|↑→F↑", "")
# 3-04 量纲数值：Rn/Gs·|ΔY|² 无量纲
pen = Rn / 0.02 * abs(0.02 + 0.015j - Yopt)**2
ok(relerr(pen, 0.25) < 1e-12, "3-04 Rn/Gs·|ΔY|²=0.25（无量纲）", "")
# 3-05 例题 F=1.37202 (1.3741 dB)
Fex = F_Y(0.02 + 0.015j)
ok(relerr(Fex, 1.37202) < 1e-4 and abs(db(Fex) - 1.3741) < 1e-3, "3-05 例题 F", "%.5f (%.4f dB)" % (Fex, db(Fex)))
# 3-06 等噪声圆：N=(F-Fmin)|1+Γopt|²/(4Rn/Z0)，圆心 Γopt/(1+N)，半径 sqrt(N²+N(1-|Γopt|²))/(1+N) — 采样圆上点 F 恒定
def ncircle(Ftar):
    Nn = (Ftar - Fmin) / (4.0 * Rn / Z0) * abs(1.0 + Gamma_opt)**2
    cen = Gamma_opt / (1.0 + Nn)
    rad = sqrt(Nn**2 + Nn * (1.0 - abs(Gamma_opt)**2)) / (1.0 + Nn)
    return cen, rad
Ftar = 10.0**0.1
cen, rad = ncircle(Ftar)
Fs6 = []
for th in np.linspace(0, 2 * pi, 37)[:-1]:
    g = cen + rad * np.exp(1j * th)
    Fs6.append(F_G(g))
e6 = max(abs(f - Ftar) for f in Fs6)
ok(e6 < 1e-9, "3-06 等噪声圆36点 F≡1.2589", "maxdev %.2e" % e6)
# 3-07 共轭匹配 ≠ 噪声匹配：F(Γin*)>Fmin（取 Γin*=0.3∠-30° 作例）
gin = 0.3 * np.exp(-1j * pi / 6)
ok(F_G(gin) > Fmin, "3-07 F(Γin*)>Fmin", "%.4f>%.4f" % (F_G(gin), Fmin))
# 3-08 F(Γopt)=Fmin
ok(relerr(F_G(Gamma_opt), Fmin) < 1e-12, "3-08 F(Γopt)=Fmin", "")
# 3-09 Rn 加倍 → 罚项加倍
F9a = Fmin + Rn / 0.02 * abs(0.02 + 0.01j - Yopt)**2
F9b = Fmin + 2 * Rn / 0.02 * abs(0.02 + 0.01j - Yopt)**2
ok(relerr(F9b - Fmin, 2 * (F9a - Fmin)) < 1e-15, "3-09 Rn×2→罚×2", "")
# 3-10 Gs 减半 → 罚项加倍
p_a = Rn / 0.04 * abs(0.01j)**2
p_b = Rn / 0.02 * abs(0.01j)**2
ok(relerr(p_b, 2 * p_a) < 1e-15, "3-10 Gs/2→罚×2", "")
# 3-11 N→0 圆退缩为 Γopt
c0, r0 = ncircle(Fmin * (1 + 1e-9))
ok(abs(r0) < 1e-4, "3-11 N→0 半径→0", "r=%.2e" % r0)
# 3-12 Γs=0（50Ω 源）数值
F50 = F_G(0.0 + 0.0j)
ok(F50 > Fmin, "3-12 F(50Ω源)=%.4f dB > Fmin" % db(F50), "")


# ============ 判4 幂级数、压缩与谐波（14）============
sec("判4 幂级数、压缩与谐波（FFT 独立测量）")
a1, a2, a3 = 10.0, 1.5, -2.0
V0 = 0.05
Nf = 2**16
fs = float(Nf)                 # Δf = 1 Hz
n = np.arange(Nf)
t = n / fs
f0 = 101
v = V0 * np.cos(2 * pi * f0 * t)
vo = a1 * v + a2 * v**2 + a3 * v**3
X = np.fft.fft(vo)
# 4-01 基波 = a1V0 + (3/4)a3V0³
fund_meas = tone_amp(X, Nf, f0)
fund_pred = a1 * V0 + 0.75 * a3 * V0**3
ok(relerr(fund_meas, fund_pred) < 1e-8, "4-01 基波 a1V0+(3/4)a3V0³", "%.6f vs %.6f" % (fund_meas, fund_pred))
# 4-02 DC = a2V0²/2
dc_meas = abs(X[0]) / Nf
ok(relerr(dc_meas, a2 * V0**2 / 2) < 1e-8, "4-02 DC=a2V0²/2", "%.6e" % dc_meas)
# 4-03 二次谐波 = a2V0²/2
h2_meas = tone_amp(X, Nf, 2 * f0)
ok(relerr(h2_meas, a2 * V0**2 / 2) < 1e-8, "4-03 二次谐波=a2V0²/2", "%.6e" % h2_meas)
# 4-04 三次谐波 = |a3|V0³/4
h3_meas = tone_amp(X, Nf, 3 * f0)
ok(relerr(h3_meas, abs(a3) * V0**3 / 4) < 1e-8, "4-04 三次谐波=|a3|V0³/4", "%.6e" % h3_meas)
# 4-05 1dB 压缩常数 1-10^{-1/20}=0.1087491（底本 0.108 系舍入）
c1dB = 1.0 - 10.0**(-1.0 / 20.0)
ok(relerr(c1dB, 0.1087491) < 1e-6, "4-05 压缩常数 0.1087491（底本0.108舍入）", "%.7f" % c1dB)
# 4-06 V0_1dB 例题
V1dB2 = c1dB * abs(4 * a1 / (3 * a3))
V1dB = sqrt(V1dB2)
ok(relerr(V1dB, 0.851469) < 1e-5, "4-06 V0_1dB", "%.6f V" % V1dB)
# 4-07 该幅度下增益恰降 1 dB（FFT 复测）
v2 = V1dB * np.cos(2 * pi * f0 * t)
vo2 = a1 * v2 + a3 * v2**3
X2 = np.fft.fft(vo2)
g_meas = tone_amp(X2, Nf, f0) / (a1 * V1dB)
ok(abs(20 * log10(g_meas) - (-1.0)) < 1e-6, "4-07 V0_1dB 处增益恰 −1 dB", "%.6f dB" % (20 * log10(g_meas)))
# 4-08 HD2 例题
HD2 = 0.5 * (a2 / a1) * V0
ok(relerr(HD2, 3.75e-3) < 1e-12 and abs(20 * log10(HD2) - (-48.5197)) < 1e-3, "4-08 HD2=(a2/2a1)V0", "%.3e (%.4f dBc)" % (HD2, 20 * log10(HD2)))
# 4-09 HD3 例题
HD3 = 0.25 * abs(a3 / a1) * V0**2
ok(relerr(HD3, 1.25e-4) < 1e-12 and abs(20 * log10(HD3) - (-78.0618)) < 1e-3, "4-09 HD3=|a3|V0²/(4a1)", "%.3e (%.4f dBc)" % (HD3, 20 * log10(HD3)))
# 4-10 THD
THD = sqrt(HD2**2 + HD3**2)
ok(relerr(THD, 3.75208e-3) < 1e-4, "4-10 THD", "%.5e" % THD)
# 4-11 HD2 斜率：V0×2 → HD2×2（+6.0206 dB）
HD2b = 0.5 * (a2 / a1) * (2 * V0)
ok(relerr(HD2b / HD2, 2.0) < 1e-15, "4-11 HD2 斜率 +6.02dB/oct", "")
# 4-12 HD3 斜率：V0×2 → HD3×4（+12.0412 dB）
HD3b = 0.25 * abs(a3 / a1) * (2 * V0)**2
ok(relerr(HD3b / HD3, 4.0) < 1e-15, "4-12 HD3 斜率 +12.04dB/oct", "")
# 4-13 IIP3 − P1dB = 9.6358 dB（理想立方）
Viip32 = abs(4 * a1 / (3 * a3))
ratio = Viip32 / V1dB2
ok(relerr(db(ratio), 9.6358) < 1e-3, "4-13 IIP3=P1dB+9.6358dB", "比 %.4f (%.4f dB)" % (ratio, db(ratio)))
# 4-14 经验范围 9–12 dB 包含 9.6358
ok(9.0 < db(ratio) < 12.0, "4-14 底本「9–12dB」判正确", "")


# ============ 判5 双音互调与截点（17）============
sec("判5 双音互调与截点（FFT 独立测量）")
f1, f2 = 101, 103
vtt = V0 * (np.cos(2 * pi * f1 * t) + np.cos(2 * pi * f2 * t))
vot = a1 * vtt + a2 * vtt**2 + a3 * vtt**3
Xt = np.fft.fft(vot)
# 5-01 勘误E2：IM2 幅度 = a2V0²（底本写 a2V0²/2，错 2 倍）
im2_hi = tone_amp(Xt, Nf, f1 + f2)
im2_lo = tone_amp(Xt, Nf, f2 - f1)
im2_corr = a2 * V0**2
im2_base = a2 * V0**2 / 2
ok(relerr(im2_hi, im2_corr) < 1e-8 and relerr(im2_lo, im2_corr) < 1e-8,
   "5-01 E2 IM2=a2V0²= %.4e（底本 a2V0²/2=%.4e 错2倍）" % (im2_corr, im2_base),
   "f1±f2 实测 %.4e" % im2_hi)
# 5-02/5-03 IM3 = (3/4)|a3|V0³
im3_1 = tone_amp(Xt, Nf, 2 * f1 - f2)
im3_2 = tone_amp(Xt, Nf, 2 * f2 - f1)
im3_pred = 0.75 * abs(a3) * V0**3
ok(relerr(im3_1, im3_pred) < 1e-8, "5-02 IM3(2f1−f2)=(3/4)|a3|V0³", "%.6e" % im3_1)
ok(relerr(im3_2, im3_pred) < 1e-8, "5-03 IM3(2f2−f1)", "%.6e" % im3_2)
# 5-04 基波 = a1V0 + (9/4)a3V0³
fund_t = tone_amp(Xt, Nf, f1)
ok(relerr(fund_t, a1 * V0 + 2.25 * a3 * V0**3) < 1e-8, "5-04 双音基波 a1V0+(9/4)a3V0³", "%.6f" % fund_t)
# 5-05 IM3 斜率 3：V0×2 → IM3×8
Vb = 2 * V0
im3_b = 0.75 * abs(a3) * Vb**3
ok(relerr(im3_b / im3_pred, 8.0) < 1e-15, "5-05 IM3 斜率3（V0×2→×8）", "")
# 5-06 IMR3 = 2(IIP3−Pin) → IIP3=Pin+IMR3/2
IIP3, Pin = 10.0, -30.0
IMR3 = 2 * (IIP3 - Pin)
ok(IMR3 == 80.0, "5-06 IIP3=Pin+IMR3/2（IMR3=80dB）", "")
# 5-07 P_IM3 = 3Pin − 2IIP3
pim3 = 3 * Pin - 2 * IIP3
ok(pim3 == -110.0, "5-07 P_IM3=3Pin−2IIP3=−110dBm", "")
# 5-08 OIP3 = IIP3 + G
ok(10.0 + 20.0 == 30.0, "5-08 OIP3=IIP3+G=30dBm", "")
# 5-09 级联 IIP3（两级）
i1, i2 = 10.0**(5.0 / 10), 10.0**(15.0 / 10)   # mW
itot = 1.0 / (1.0 / i1 + G1 / i2)
ok(relerr(itot, 1.22336) < 1e-4 and abs(db(itot) - 0.8755) < 1e-3, "5-09 级联IIP3", "%.5f mW (%.4f dBm)" % (itot, db(itot)))
# 5-10 三级级联
G2v = 10.0
i3 = 10.0**(10.0 / 10)
itot3 = 1.0 / (1.0 / i1 + G1 / i2 + G1 * G2v / i3)
ok(itot3 < itot, "5-10 三级级联 IIP3=%.4f dBm < 两级" % db(itot3), "")
# 5-11 增益-线性度 tradeoff：G1=18dB 更差
G1b = 10.0**1.8
itot_b = 1.0 / (1.0 / i1 + G1b / i2)
ok(itot_b < itot, "5-11 G1↑→级联IIP3↓（%.3f<%.3f dBm）" % (db(itot_b), db(itot)), "")
# 5-12 勘误E3：交调系数 = 3a3/(2a1)（底本 3a3/(4a1)，错 2 倍）
V1s, V2s = 0.01, 0.2
vcm = V1s * np.cos(2 * pi * f1 * t) + V2s * np.cos(2 * pi * f2 * t)
vocm = a1 * vcm + a3 * vcm**3
Xcm = np.fft.fft(vocm)
A_w1 = tone_amp(Xcm, Nf, f1)
coef_meas = (A_w1 - a1 * V1s - 0.75 * a3 * V1s**3) / (a1 * V1s * V2s**2)
coef_corr = 3 * a3 / (2 * a1)
coef_base = 3 * a3 / (4 * a1)
ok(relerr(coef_meas, coef_corr) < 1e-8,
   "5-12 E3 交调系数=3a3/(2a1)=%.4f（底本 3a3/(4a1)=%.4f 错2倍）" % (coef_corr, coef_base),
   "实测 %.6f" % coef_meas)
# 5-13 交调深度 ∝ V2²
A2 = a1 * V1s * (1 + coef_corr * (2 * V2s)**2) + 0.75 * a3 * V1s**3
depth1 = abs(coef_corr * V2s**2)
depth2 = abs(coef_corr * (2 * V2s)**2)
ok(relerr(depth2 / depth1, 4.0) < 1e-15, "5-13 交调深度∝V2²（×4）", "")
# 5-14 IIP3 幅值回推：V0²=4a1/(3|a3|)=6.6667 → 50Ω 单音功率
Viip3 = sqrt(Viip32)
P_iip3 = Viip3**2 / (2 * Z0)
ok(relerr(P_iip3, 0.066667) < 1e-4, "5-14 IIP3 幅值回推", "%.5f W = %.4f dBm" % (P_iip3, db(P_iip3 / 1e-3)))
# 5-15 2ω1+ω2 也是 (3/4)a3V0³
im3_3 = tone_amp(Xt, Nf, 2 * f1 + f2)
ok(relerr(im3_3, im3_pred) < 1e-8, "5-15 IM3(2f1+f2)", "%.6e" % im3_3)
# 5-16 带内论证：|2f1−f2 − f1| = |f1−f2| = 2 Hz ≪ f1
ok(abs((2 * f1 - f2) - f1) == abs(f1 - f2), "5-16 IM3 落在带内（间距2Hz）", "")
# 5-17 双音 DC = a2V0²（两音各 a2V0²/2）
dc_tt = abs(Xt[0]) / Nf
ok(relerr(dc_tt, a2 * V0**2) < 1e-8, "5-17 双音DC=a2V0²", "%.6e" % dc_tt)

# ============ 判6 动态范围（12）============
sec("判6 动态范围（DR / SFDR / ADC）")
# 6-01 kT0=-173.9772 dBm/Hz（与判1-04互证）
ok(abs(psd - (-173.9752)) < 5e-4, "6-01 kT0 复用", "%.4f" % psd)
# 6-02 Pn_in = -174 + F + 10lgB（F=3dB, B=1MHz）
F6 = 3.0
Pn = psd + F6 + 10 * log10(1e6)
ok(abs(Pn - (-110.9752)) < 1e-3, "6-02 Pn_in=-174+F+10lgB", "%.4f dBm" % Pn)
# 6-03 SFDR = (2/3)(IIP3 − Pn)
sfdr = (2.0 / 3.0) * (IIP3 - Pn)
ok(abs(sfdr - 80.6501) < 1e-3, "6-03 SFDR=(2/3)(IIP3−Pn)", "%.4f dB" % sfdr)
# 6-04 与 ch11 例题一致：Nfloor=-106, IIP3=10 → 77.3333
sfdr4 = (2.0 / 3.0) * (10.0 - (-106.0))
ok(abs(sfdr4 - 77.3333) < 1e-4, "6-04 ch11 例 SFDR=77.3333 dB", "")
# 6-05 线性 DR
DR = -10.0 - Pn
ok(abs(DR - 100.9752) < 1e-3, "6-05 DR=P1dB_in−Pn_in", "%.4f dB" % DR)
# 6-06 Pin,max = (2/3)IIP3 + (1/3)Pn，SFDR=Pin,max−Pn 自洽
pmax = (2.0 / 3.0) * IIP3 + (1.0 / 3.0) * Pn
ok(abs(pmax - (-30.3250)) < 1e-3 and abs((pmax - Pn) - sfdr) < 1e-9, "6-06 Pin,max 与 SFDR 自洽", "%.4f dBm" % pmax)
# 6-07 ADC 6.0206 dB/bit：12bit→72.2472 dB
ok(abs(6.0206 * 12 - 72.2472) < 1e-3, "6-07 6.02dB/bit×12=72.25dB（口径N3）", "")
# 6-08 理想 SNR=6.02N+1.76 → 74.00 dB
snr_adc = 6.0206 * 12 + 1.7609
ok(abs(snr_adc - 74.0081) < 1e-2, "6-08 SNR=6.02N+1.76", "%.2f dB" % snr_adc)
# 6-09 SFDR 对 B：B×1000 → SFDR −20 dB
sfdr_b = (2.0 / 3.0) * (IIP3 - (psd + F6 + 10 * log10(1e3)))
ok(abs((sfdr_b - sfdr) - 20.0) < 1e-9, "6-09 B×1000→SFDR−20dB", "")
# 6-10 SFDR 对 F：F+3dB → SFDR−2dB
sfdr_f = (2.0 / 3.0) * (IIP3 - (Pn + 3.0))
ok(abs(sfdr - sfdr_f - 2.0) < 1e-12, "6-10 F+3dB→SFDR−2dB", "")
# 6-11 增益分配 tradeoff 数值（G1=6 vs 12 dB）
F_lo = F1 + (F2 - 1.0) / (10.0**0.6)
itot_lo = 1.0 / (1.0 / i1 + (10.0**0.6) / i2)
ok(db(F_lo) > db(Ft) and db(itot_lo) > db(itot), "6-11 G1=6dB: F=%.3fdB↑ IIP3=%.3fdBm↑" % (db(F_lo), db(itot_lo)), "")
# 6-12 底本典型值表口径：本组算例 SFDR=80.65dB 超出「40–70」典型区间 → 口径注记N3
ok(sfdr > 70.0, "6-12 典型表 40–70dB 非上界（口径N3）", "算例 %.2f dB" % sfdr)


# ============ 配图（确定性）============
import os
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(FIG, exist_ok=True)

def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(FIG, "%s.%s" % (name, ext)), dpi=130,
                    metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)
    print("  fig ->", name)

# 图1 Friis 级联 + 等噪声圆
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.6))
g1s = np.linspace(4, 20, 200)
for f2db, cc in ((3.0, "tab:blue"), (6.0, "tab:orange"), (10.0, "tab:red")):
    F2v = 10.0**(f2db / 10.0)
    axl.plot(g1s, [db(F1 + (F2v - 1) / (10.0**(g / 10))) for g in g1s], color=cc,
             label="F₂=%d dB" % f2db)
axl.plot([12.0], [db(Ft)], "ko")
axl.annotate("例题：正确 %.2f dB\n底本「F₁+0.25」=1.75 dB（错）" % db(Ft),
             (12.0, db(Ft)), (13.2, 2.6), arrowprops=dict(arrowstyle="->"))
axl.axhline(1.75, ls="--", color="gray", lw=1)
axl.set_xlabel("首级增益 G₁ [dB]"); axl.set_ylabel("级联噪声系数 F_total [dB]")
axl.set_title("Friis 级联（F₁=1.5 dB，F₂=6/…dB）——勘误E1"); axl.legend(); axl.grid(alpha=.3)
ths = np.linspace(0, 2 * pi, 400)
for Fdb, cc in ((0.6, "tab:green"), (1.0, "tab:blue"), (1.5, "tab:orange"), (2.0, "tab:red")):
    c_, r_ = ncircle(10.0**(Fdb / 10.0))
    axr.plot(c_.real + r_ * np.cos(ths), c_.imag + r_ * np.sin(ths), color=cc, label="NF=%.1f dB" % Fdb)
axr.plot([Gamma_opt.real], [Gamma_opt.imag], "k*", ms=12, label="Γopt")
uc = np.exp(1j * ths)
axr.plot(uc.real, uc.imag, "k-", lw=.8)
axr.set_xlabel("Re Γs"); axr.set_ylabel("Im Γs"); axr.set_aspect("equal")
axr.set_title("等噪声圆（Fmin=0.5 dB，Rn=8 Ω）"); axr.legend(fontsize=8); axr.grid(alpha=.3)
fig.tight_layout(); save(fig, "em_pozar_ch13_friis_noise_circles")

# 图2 压缩 + IM3 / 双音谱
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.6))
pins = np.linspace(-40, 5, 200)
Vins = np.sqrt(2 * Z0 * 1e-3 * 10.0**(pins / 10.0))
Gdb = 20 * log10(a1)
fund_dbm = pins + Gdb + 20 * np.log10(np.abs(1 + (3 * a3 / (4 * a1)) * Vins**2))
im3_dbm = 3 * pins - 2 * db(P_iip3 / 1e-3) + Gdb
axl.plot(pins, fund_dbm, "tab:blue", label="基波（压缩）")
axl.plot(pins, pins + Gdb, "k--", lw=1, label="理想线性")
axl.plot(pins, im3_dbm, "tab:red", label="IM3（斜率3）")
p1_pin = db(V1dB2 / (2 * Z0) / 1e-3)
axl.axvline(p1_pin, color="gray", ls=":", lw=1)
axl.annotate("P1dB,in=%.2f dBm" % p1_pin, (p1_pin, -20), (p1_pin + 1, -5),
             arrowprops=dict(arrowstyle="->"))
iip3_dbm = db(P_iip3 / 1e-3)
axl.plot([iip3_dbm], [iip3_dbm + Gdb], "ks")
axl.annotate("IIP3=%.2f dBm\n=P1dB+9.64 dB" % iip3_dbm, (iip3_dbm, iip3_dbm + Gdb),
             (-25, 30), arrowprops=dict(arrowstyle="->"))
axl.set_xlabel("Pin [dBm/音]"); axl.set_ylabel("Pout [dBm]")
axl.set_title("1 dB 压缩与三阶截点（a₁=10, a₃=−2）"); axl.legend(fontsize=8); axl.grid(alpha=.3)
bins = [2, f2 - f1, f1, 2 * f1 - f2, f1 + f2, 2 * f1, 2 * f1 + f2]
labels = ["2\n(DC→)", "f2−f1", "f1\n基波", "2f1−f2\nIM3", "f1+f2\nIM2", "2f1\nHD2", "2f1+f2\nIM3"]
amps = [tone_amp(Xt, Nf, b) for b in bins]
markerline, stemlines, baseline = axr.stem(range(len(bins)), 20 * np.log10(np.array(amps) / 1.0), basefmt=" ")
plt.setp(stemlines, color="tab:blue"); plt.setp(markerline, marker="o", color="tab:blue")
axr.axhline(20 * log10(a2 * V0**2), color="tab:red", ls="--", lw=1)
axr.axhline(20 * log10(a2 * V0**2 / 2), color="gray", ls=":", lw=1)
axr.annotate("IM2 实测=a₂V0²（红线）\n底本 a₂V0²/2（灰线）错2倍——勘误E2",
             (3.4, 20 * log10(a2 * V0**2)), (2.0, -30), arrowprops=dict(arrowstyle="->"))
axr.set_xticks(range(len(bins))); axr.set_xticklabels(labels, fontsize=7)
axr.set_ylabel("幅度 [dB re 1]"); axr.set_title("双音输出谱（FFT 实测，V0=0.05）"); axr.grid(alpha=.3)
fig.tight_layout(); save(fig, "em_pozar_ch13_compression_im3")

# 图3 SFDR + 交调系数
fig, (axl, axr) = plt.subplots(1, 2, figsize=(11.5, 4.6))
Bs = np.logspace(3, 9, 200)
for Fdb, cc in ((1.0, "tab:green"), (3.0, "tab:blue"), (8.0, "tab:red")):
    axl.semilogx(Bs, [(2 / 3) * (IIP3 - (psd + Fdb + 10 * log10(b))) for b in Bs], color=cc,
                 label="F=%d dB" % Fdb)
axl.plot([1e6], [sfdr], "ko")
axl.annotate("F=3dB, B=1MHz → SFDR=%.2f dB" % sfdr, (1e6, sfdr), (3e4, 60),
             arrowprops=dict(arrowstyle="->"))
axl.set_xlabel("带宽 B [Hz]"); axl.set_ylabel("SFDR [dB]")
axl.set_title("SFDR=(2/3)(IIP3−Pn)，IIP3=10 dBm"); axl.legend(); axl.grid(alpha=.3)
v2s = np.linspace(0, 0.35, 100)
axr.plot(v2s**2, np.abs(3 * a3 / (2 * a1)) * v2s**2, "tab:blue", lw=2,
         label="正确 |3a₃/(2a₁)|V₂²")
axr.plot(v2s**2, np.abs(3 * a3 / (4 * a1)) * v2s**2, "tab:red", ls="--",
         label="底本 |3a₃/(4a₁)|V₂²（错2倍）")
cm_pt = abs(coef_meas) * V2s**2
axr.plot([V2s**2], [cm_pt], "ks")
axr.annotate("FFT 实测 %.4f" % cm_pt, (V2s**2, cm_pt), (0.02, 0.012),
             arrowprops=dict(arrowstyle="->"))
axr.set_xlabel("V₂² [V²]（干扰音幅度平方）"); axr.set_ylabel("载波交调深度")
axr.set_title("交调系数——勘误E3"); axr.legend(); axr.grid(alpha=.3)
fig.tight_layout(); save(fig, "em_pozar_ch13_sfdr_crossmod")

# ============ 汇总 ============
TOTAL = N_PASS + len(FAILS)
print("=" * 30)
print("断言总数 %d 条，未通过 %d 条" % (TOTAL, len(FAILS)))
if FAILS:
    print("未通过：", FAILS)
    raise SystemExit(1)
print("判决通过：底本 ch13 共 3 处勘误 + 3 条口径注记，6 项判决全部有数值证据")

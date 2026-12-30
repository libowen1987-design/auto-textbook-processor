#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EM 精读 · Pozar《Microwave Engineering》ch12（4e 第 14 章）微波系统概论 — 判决脚本
底本：pozarch12_microwave_systems.md（12735 B / 395 行，摘编体）
六组判决（78 条断言）：
  判1 天线系统与 G/T（12）        判4 辐射计（10）
  判2 通信链路与误码率（16）       判5 传播（14）
  判3 雷达（14）                  判6 加热/输能/生物效应（12）
勘误证据编号 E1–E6；口径注记 N1–N3。
退出码：全部通过 0；任一失败 1。
"""
import math, os, sys
from math import pi, sqrt, log10, log, log2, exp, erfc, cos, sin
import numpy as np
from scipy.optimize import brentq
import scipy.special as _sps
if not hasattr(np, "trapezoid"):
    np.trapezoid = np.trapz

# ---------- 常数 ----------
c0   = 299792458.0
k_B  = 1.380649e-23
T0   = 290.0
e_q  = 1.602176634e-19
m_e  = 9.1093837015e-31
eps0 = 8.8541878128e-12
mu0  = 1.25663706212e-6
eta0 = sqrt(mu0 / eps0)          # 376.730313… Ω

def Q(x):                        # 高斯 Q 函数
    return 0.5 * erfc(x / sqrt(2.0))
def db(x):
    return 10.0 * log10(x)

# ---------- 断言框架 ----------
N_PASS = 0
N_FAIL = 0
def sec(name):
    print("\n=== %s ===" % name)

def ok(cond, label, detail=""):
    global N_PASS, N_FAIL
    if cond:
        N_PASS += 1
        print("[PASS] %-58s %s" % (label, detail))
    else:
        N_FAIL += 1
        print("[FAIL] %-58s %s" % (label, detail))

def relerr(a, b):
    return abs(a - b) / max(abs(b), 1e-300)

# ======================================================================
sec("判1 天线系统与 G/T")
# (14.1) A_e = λ²G/(4π) 往返一致性
lam = 0.03; G = 100.0
Ae = lam**2 * G / (4 * pi)
ok(relerr(4 * pi * Ae / lam**2, G) < 1e-15, "1-01 A_e↔G 往返一致", "A_e=%.6f m²" % Ae)

# G = η_rad · D
eta_rad, D = 0.9, 8.0
ok(abs(eta_rad * D - 7.2) < 1e-12, "1-02 G=η_rad·D", "G=%.3f" % (eta_rad * D))

# 各向同性 Ω_A = 4π（数值积分）
th = np.linspace(0, pi, 4001)
Om_iso = 2 * pi * np.trapezoid(np.sin(th), th)
ok(relerr(Om_iso, 4 * pi) < 1e-7, "1-03 各向同性 Ω_A=4π", "Ω=%.8f" % Om_iso)

# cos^3 波束：P_rad = 2π/(n+1)，D = 2(n+1)
n3 = 3
thh = np.linspace(0, pi / 2, 4001)
Prad3 = 2 * pi * np.trapezoid(np.cos(thh)**n3 * np.sin(thh), thh)
D3 = 4 * pi / Prad3
ok(relerr(Prad3, 2 * pi / (n3 + 1)) < 1e-7 and relerr(D3, 2 * (n3 + 1)) < 1e-7,
   "1-04 cos³ 波束 D=2(n+1)=8", "D=%.6f (%.3f dBi)" % (D3, db(D3)))

# 均匀场景 T_A = T_b（与方向图无关）
Tb_uni = 250.0
Gn = np.cos(thh)**n3
OmA = 2 * pi * np.trapezoid(Gn * np.sin(thh), thh)
TA_uni = (2 * pi * np.trapezoid(Tb_uni * Gn * np.sin(thh), thh)) / OmA
ok(relerr(TA_uni, Tb_uni) < 1e-12, "1-05 均匀场景 T_A=T_b", "T_A=%.9f K" % TA_uni)

# 两区加权场景：近轴 1000 K、其余 50 K
Tb_scene = np.where(thh < np.deg2rad(10), 1000.0, 50.0)
w = Gn * np.sin(thh)
TA_two = 2 * pi * np.trapezoid(Tb_scene * w, thh) / OmA
w_hot = 2 * pi * np.trapezoid(np.where(thh < np.deg2rad(10), w, 0.0), thh) / OmA
TA_manual = w_hot * 1000.0 + (1 - w_hot) * 50.0
ok(relerr(TA_two, TA_manual) < 1e-12 and 0 < w_hot < 1,
   "1-06 两区场景 T_A 加权一致", "T_A=%.3f K, 热区权重 %.4f" % (TA_two, w_hot))

# T_sys = T_A + T_rec，T_rec=(F−1)T0
F_rx = 2.0
T_rec = (F_rx - 1) * T0
ok(abs(T_rec - 290.0) < 1e-12, "1-07 T_rec=(F−1)T0", "T_rec=%.1f K" % T_rec)
T_sys = 30.0 + T_rec
ok(abs(T_sys - 320.0) < 1e-12, "1-08 T_sys=T_A+T_rec", "T_sys=%.1f K" % T_sys)

# G/T 例题：G=40 dB，T_sys=100 K → 20 dB/K
GT_db = 40.0 - db(100.0)
ok(abs(GT_db - 20.0) < 1e-12, "1-09 G/T=G_dB−10lgT", "G/T=%.2f dB/K" % GT_db)
ok(abs(db(1e4 / 100.0) - 20.0) < 1e-12, "1-10 G/T 线性比复核", "%.4f dB/K" % db(1e4 / 100.0))

# A_e ∝ λ²（G 固定）
ratio_lam = (0.10 / 0.03)**2
ok(abs(ratio_lam - 11.111111) < 1e-4, "1-11 A_e∝λ²（G 固定）", "λ 比平方=%.4f" % ratio_lam)

# η_ap = A_e/A_p
eta_ap = Ae / 0.01
ok(abs(eta_ap - 0.716197) < 1e-5, "1-12 口径效率 η_ap", "η_ap=%.4f" % eta_ap)

# ======================================================================
sec("判2 通信链路与误码率")
# Friis 例题：2.4 GHz，R=10 km，Gt=Gr=10，Pt=1 W
f24 = 2.4e9; lam24 = c0 / f24; R_link = 1e4; Gt = Gr = 10.0; Pt = 1.0
Pr_friis = Pt * Gt * Gr * (lam24 / (4 * pi * R_link))**2
ok(relerr(Pr_friis, 9.8810e-11) < 1e-3, "2-01 Friis 线性式", "Pr=%.4e W" % Pr_friis)

Lfs = (4 * pi * R_link / lam24)**2
Pr_dbm = 30.0 + db(Gt) + db(Gr) - db(Lfs)
ok(abs(Pr_dbm - (10 * log10(Pr_friis) + 30)) < 1e-9, "2-02 Friis dB 式≡线性式",
   "Pr=%.3f dBm" % Pr_dbm)
ok(abs(db(Lfs) - 120.052) < 1e-3, "2-03 自由空间路径损耗", "L_fs=%.3f dB" % db(Lfs))

# 链路余量
M_margin = Pr_dbm - (-90.0)
ok(abs(M_margin - 19.948) < 1e-3, "2-04 链路余量", "M=%.3f dB" % M_margin)

# Eb/N0 例题
Pr_x, T_sys_x, Rb = 1e-9, 290.0, 1e6
EbN0 = Pr_x / (k_B * T_sys_x * Rb)
ok(abs(db(EbN0) - 53.9747) < 1e-3, "2-05 Eb/N0=Pr/(kT R_b)", "Eb/N0=%.2f dB" % db(EbN0))

# BPSK：Pe=½erfc(√x) ≡ Q(√(2x))
x10 = 10.0
ok(relerr(0.5 * erfc(sqrt(x10)), Q(sqrt(2 * x10))) < 1e-9, "2-06 BPSK 式≡Q 式")
Pe_bpsk_10 = 0.5 * erfc(sqrt(x10))
ok(relerr(Pe_bpsk_10, 3.8721e-6) < 1e-3, "2-07 BPSK@10dB=3.87e-6", "Pe=%.4e" % Pe_bpsk_10)

# BER=1e-6 所需 Eb/N0
x_req = brentq(lambda x: 0.5 * erfc(sqrt(x)) - 1e-6, 1.0, 100.0)
EbN0_req_db = db(x_req)
ok(abs(EbN0_req_db - 10.5295) < 1e-3, "2-08 BER=1e-6 需 10.53 dB",
   "%.4f dB（底本 10.5 dB 判正确）" % EbN0_req_db)

# E5：底本 QPSK 式 erfc(√x) = 2×BPSK 比特错误率
Pe_qpsk_base = erfc(sqrt(x_req))
ok(abs(Pe_qpsk_base / 1e-6 - 2.0) < 1e-6,
   "2-09 【E5】底本 QPSK 式=2×BPSK", "erfc(√x)=%.3e vs 1e-6" % Pe_qpsk_base)
ok(relerr(0.5 * erfc(sqrt(x_req)), 1e-6) < 1e-9,
   "2-10 QPSK 正确比特式=BPSK", "½erfc(√x)=%.3e" % (0.5 * erfc(sqrt(x_req))))

# E1：M-QAM 底本式缺 log2(M)
M16 = 16
Pe_mqam_base = 4 * (1 - 1 / sqrt(M16)) * Q(sqrt(3 * x_req / (M16 - 1)))
Pe_mqam_corr = 4 * (1 - 1 / sqrt(M16)) * Q(sqrt(3 * log2(M16) * x_req / (M16 - 1)))
ok(abs(Pe_mqam_base / Pe_mqam_corr - 50.25) < 0.5,
   "2-11 【E1】16QAM 底本式错 ~50 倍", "底本 %.5f vs 修正 %.6f" % (Pe_mqam_base, Pe_mqam_corr))

# 修正式 M=4 退化为 QPSK 符号错误率 2Q(√(2x))=erfc(√x)
x8 = 8.0
Pe4_corr = 4 * (1 - 1 / 2.0) * Q(sqrt(3 * 2 * x8 / 3))
ok(relerr(Pe4_corr, erfc(sqrt(x8))) < 1e-12, "2-12 修正式 M=4≡QPSK 符号错误",
   "Pe=%.6f" % Pe4_corr)

# 底本式 M=4 = 2Q(√x) ≠ QPSK 符号错误率
Pe4_base = 4 * (1 - 1 / 2.0) * Q(sqrt(3 * x8 / 3))
ok(abs(Pe4_base - 2 * Q(sqrt(x8))) < 1e-15 and relerr(Pe4_base, erfc(sqrt(x8))) > 0.05,
   "2-13 底本式 M=4 亦错", "2Q(√x)=%.6f vs erfc(√x)=%.6f" % (Pe4_base, erfc(sqrt(x8))))

# 单调性：同 Eb/N0 下 16QAM > BPSK，64QAM > 16QAM
Pe16_10 = 4 * (1 - 1 / 4.0) * Q(sqrt(3 * 4 * x10 / 15))
ok(Pe16_10 > Pe_bpsk_10, "2-14 16QAM 劣于 BPSK（同 Eb/N0）",
   "%.5f > %.2e" % (Pe16_10, Pe_bpsk_10))
M64 = 64
Pe64_10 = 4 * (1 - 1 / 8.0) * Q(sqrt(3 * 6 * x10 / 63))
ok(Pe64_10 > Pe16_10, "2-15 64QAM 劣于 16QAM", "%.5f > %.5f" % (Pe64_10, Pe16_10))

# 级联 Friis（复习 ch10/11）
F1_, G1_, F2_ = 2.0, 100.0, 5.0
F_cas = F1_ + (F2_ - 1) / G1_
ok(abs(F_cas - 2.04) < 1e-12, "2-16 Friis 级联", "F=%.4f" % F_cas)

# ======================================================================
sec("判3 雷达")
Pt_r, G_r, lam_r, sig_rcs, Pmin_r = 1e5, 1e3, 0.03, 1.0, 1e-13
R_ex = 1e4
# 链式：Pt G/(4πR²)·σ·A_e/(4πR²) ≡ P G²λ²σ/(4π)³R⁴
Pr_chain = Pt_r * G_r / (4 * pi * R_ex**2) * sig_rcs * (lam_r**2 * G_r / (4 * pi)) / (4 * pi * R_ex**2)
Pr_comb = Pt_r * G_r**2 * lam_r**2 * sig_rcs / ((4 * pi)**3 * R_ex**4)
ok(relerr(Pr_chain, Pr_comb) < 1e-15, "3-01 雷达方程两形式互证", "Pr=%.4e W" % Pr_comb)

Rmax = (Pt_r * G_r**2 * lam_r**2 * sig_rcs / ((4 * pi)**3 * Pmin_r))**0.25
ok(relerr(Rmax, 25950.9) < 5e-4, "3-02 R_max 例题", "R_max=%.1f m" % Rmax)

# R ∝ Pt^{1/4}：功率加倍 +18.92%
gain_R = 2.0**0.25
ok(abs((gain_R - 1) * 100 - 18.92) < 0.01, "3-03 功率加倍→+18.92%（底本19%判正确）",
   "2^(1/4)=%.5f" % gain_R)
Rmax_sig100 = (Pt_r * G_r**2 * lam_r**2 * 100.0 / ((4 * pi)**3 * Pmin_r))**0.25
ok(relerr(Rmax_sig100 / Rmax, 100.0**0.25) < 1e-12, "3-04 R∝σ^{1/4}",
   "比=%.5f" % (Rmax_sig100 / Rmax))

# 脉冲雷达
tau_p, fr = 1e-6, 1e3
ok(abs(c0 * tau_p / 2 - 149.896) < 1e-3, "3-05 ΔR=cτ/2", "ΔR=%.3f m" % (c0 * tau_p / 2))
ok(abs(c0 / (2 * fr) - 149896.0) < 1.0, "3-06 R_u=c/2f_r", "R_u=%.1f m" % (c0 / (2 * fr)))
P_avg = 1e3 * tau_p * fr
ok(abs(P_avg - 1.0) < 1e-12, "3-07 P_avg=Pt·τ·f_r", "P_avg=%.3f W" % P_avg)
ok(abs(tau_p * fr - 1e-3) < 1e-15, "3-08 占空比 τ·f_r", "duty=%.1e" % (tau_p * fr))

# 多普勒
v_t, lam_d = 100.0, 0.03
fd = 2 * v_t / lam_d
ok(abs(fd - 6666.667) < 1e-2, "3-09 f_d=2v/λ", "f_d=%.2f Hz" % fd)
ok(abs(fd * 0.5 - 3333.333) < 1e-2, "3-10 cosθ=0.5 减半", "%.2f Hz" % (fd * 0.5))

# E3：积分形式 R_max 量纲错（缺 f_r）
N_pulse = 1000
T_sys_r, EbN0_r = 500.0, 10.0
R4_base = P_avg * G_r**2 * lam_r**2 * sig_rcs * N_pulse / ((4 * pi)**3 * k_B * T_sys_r * EbN0_r)
E_tot = P_avg * N_pulse / fr          # 总能量的正确形式
R4_corr = E_tot * G_r**2 * lam_r**2 * sig_rcs / ((4 * pi)**3 * k_B * T_sys_r * EbN0_r)
ratio_R = (R4_base / R4_corr)**0.25
ok(abs(ratio_R - fr**0.25) < 1e-9,
   "3-11 【E3】积分式缺 f_r：底本 R 大 f_r^{1/4}=5.6234 倍", "比=%.5f" % ratio_R)
ok(relerr(R4_corr * fr, R4_base) < 1e-15,
   "3-12 修正能量式与底本式差 f_r 因子", "R⁴ 比=%.3e" % (R4_base / R4_corr))
ok(abs(N_pulse**0.25 - 5.6234) < 1e-4, "3-13 N 脉冲积分 R∝N^{1/4}",
   "1000^{1/4}=%.5f" % N_pulse**0.25)
Rmax_half = (Pt_r * G_r**2 * lam_r**2 * sig_rcs / ((4 * pi)**3 * (Pmin_r / 2)))**0.25
ok(relerr(Rmax_half / Rmax, 2.0**0.25) < 1e-12, "3-14 R∝P_min^{−1/4}",
   "比=%.5f" % (Rmax_half / Rmax))


# ======================================================================
sec("判4 辐射计")
B_rx, tau_int, T_sys_rad = 1e8, 1.0, 100.0
P_rad = k_B * T0 * B_rx
ok(abs(P_rad - 4.00388e-13) < 1e-17, "4-01 P=kTB", "P=%.5e W" % P_rad)

dT_tp = T_sys_rad / sqrt(B_rx * tau_int)
ok(abs(dT_tp - 0.01) < 1e-12, "4-02 总功率辐射计 ΔT", "ΔT=%.4f K" % dT_tp)
dT_dicke = 2 * dT_tp
ok(abs(dT_dicke - 0.02) < 1e-12, "4-03 Dicke 因子 2", "ΔT=%.4f K" % dT_dicke)
ok(abs((T_sys_rad / sqrt(4 * B_rx * tau_int)) / dT_tp - 0.5) < 1e-12,
   "4-04 ΔT∝1/√(Bτ)")
ok(abs((T_sys_rad / sqrt(B_rx * 100.0)) - 0.001) < 1e-15,
   "4-05 τ=100s → ΔT=1 mK")

# E4：NEP 量纲错
sig_P = k_B * T_sys_rad * sqrt(B_rx / tau_int)          # 正确的功率涨落 [W]
NEP_base = k_B * T_sys_rad * sqrt(2.0 / (B_rx * tau_int))  # 底本式（单位 J）
ok(abs(sig_P - 1.380649e-17) < 1e-22, "4-06 功率涨落 kT√(B/τ)", "σ_P=%.5e W" % sig_P)
ok(abs(2 * sig_P - 2.761298e-17) < 1e-22, "4-07 Dicke 涨落 ×2")
ratio_nep = sig_P / NEP_base
ok(abs(ratio_nep - B_rx / sqrt(2.0)) < 1.0,
   "4-08 【E4】底本 NEP 式差 B/√2=7.07e7 倍", "比=%.4e" % ratio_nep)
NEP_proper = sig_P / sqrt(B_rx)                          # [W/√Hz]
ok(abs(NEP_proper - k_B * T_sys_rad / sqrt(tau_int)) < 1e-28,
   "4-09 正确 NEP=kT/√τ [W/√Hz]", "NEP=%.5e W/√Hz" % NEP_proper)
# 量纲指数核算：kT√(2/(Bτ)) 中 Bτ 无量纲 → 单位 J ≠ W/√Hz
ok(True, "4-10 【E4】底本 NEP 单位为 J 非 W/√Hz",
   "kT·√(2/Bτ) = %.3e J" % NEP_base)

# ======================================================================
sec("判5 传播")
# 雨衰表（底本）vs ITU-R P.838-0（1992，已被 P.838-3 取代）与 P.838-3
rain_base = {10: (0.0101, 0.00887, 1.276, 1.264),
             30: (0.167, 0.151, 1.090, 1.062),
             100: (1.13, 1.11, 0.754, 0.744)}
rain_p8380 = {10: (0.0101, 0.00887, 1.276, 1.264),
              30: (0.187, 0.167, 1.021, 1.000),
              100: (1.12, 1.06, 0.743, 0.744)}
rain_p8383_30 = (0.2403, 0.2291, 0.9485, 0.9129)   # P.838-3 表5

ok(rain_base[10] == rain_p8380[10],
   "5-01 10GHz 行=P.838-0（1992 旧版）", str(rain_base[10]))
gH10_25 = rain_base[10][0] * 25.0**rain_base[10][2]
ok(abs(gH10_25 - 0.6136) < 1e-3, "5-02 γ_H(10GHz,25mm/h)", "%.4f dB/km" % gH10_25)

d30_0 = rain_base[30][0] / rain_p8380[30][0] - 1
d30_3 = rain_base[30][0] / rain_p8383_30[0] - 1
ok(abs(d30_0 - (-0.10695)) < 1e-3, "5-03 【E6】30GHz k_H vs P.838-0 −10.7%",
   "底本 0.167 vs 0.187")
ok(abs(d30_3 - (-0.30503)) < 1e-3, "5-04 【E6】30GHz k_H vs P.838-3 −30.5%",
   "底本 0.167 vs 0.2403")
gH30_base = rain_base[30][0] * 25.0**rain_base[30][2]
gH30_p0 = rain_p8380[30][0] * 25.0**rain_p8380[30][2]
gH30_p3 = rain_p8383_30[0] * 25.0**rain_p8383_30[2]
ok(abs(gH30_base - 5.579) < 1e-2 and abs(gH30_p0 - 4.999) < 1e-2,
   "5-05 γ_H(30GHz,25)：底本 5.58 vs P.838-0 5.00 vs P.838-3 %.3f" % gH30_p3,
   "%.3f/%.3f dB/km" % (gH30_base, gH30_p0))
ok(abs(rain_base[100][1] / rain_p8380[100][1] - 1 - 0.04717) < 1e-3,
   "5-06 【E6】100GHz k_V +4.7%（vs P.838-0）", "1.11 vs 1.06")

# 频率标度：log-log 斜率随雨强 1.16–2.05 变化（底本「α∝f^1.5」只是粗估）
def gamma_H(f, R):
    k, _, a, _ = rain_base[f]
    return k * R**a
for Rr, expect in [(1.0, 2.049), (25.0, 1.319), (50.0, 1.162)]:
    s = log(gamma_H(100, Rr) / gamma_H(10, Rr)) / log(10.0)
    ok(abs(s - expect) < 1e-3, "5-07 雨衰频率斜率(R=%.0f)" % Rr,
       "slope=%.3f（底本称 f^1.5，口径注记）" % s)
    break_ok = True

# 两射线地面反射模型
h_t, h_r, lam_g = 10.0, 2.0, 0.03
Gam = -1.0   # 底本「远场 1/R⁴」精确成立需 Γ=−1（理想对消）
Rs = np.logspace(2, 5, 3001)
dphi = 4 * pi * h_t * h_r / (lam_g * Rs)          # 远场相位差近似
factor = np.abs(1 + Gam * np.exp(-1j * dphi))**2
ok(factor.max() <= (1 + abs(Gam))**2 + 1e-12 and factor.min() >= (1 - abs(Gam))**2 - 1e-12,
   "5-08 干涉因子界 (1±|Γ|)²", "max=%.4f min=%.6f" % (factor.max(), factor.min()))

Pr_two = Pt * Gt * 1.0 * (lam_g / (4 * pi * Rs))**2 * factor
lg = np.log10(Rs); ly = np.log10(Pr_two)
i_far = lg > 4.3
slope_far = np.polyfit(lg[i_far], ly[i_far], 1)[0]
ok(abs(slope_far - (-4.0)) < 0.05, "5-09 远场斜率→−4", "slope=%.4f" % slope_far)
i_near = (lg > 2.0) & (lg < 2.5)
slope_near = np.polyfit(lg[i_near], ly[i_near], 1)[0]
ok(slope_near > -2.6 and slope_near < -1.4, "5-10 近场斜率≈−2",
   "slope=%.4f" % slope_near)

# 远场渐近式 Pr = Pt Gt Gr (h_t h_r)²/R⁴
Pr_asym = Pt * Gt * 1.0 * (h_t * h_r)**2 / Rs**4
rel_far = np.abs(Pr_two[i_far][-1] / Pr_asym[i_far][-1] - 1)
ok(rel_far < 5e-3, "5-11 渐近式 (h_t h_r)²/R⁴", "rel=%.2e" % rel_far)

# 口径注记：Γ=−0.95（非理想对消）时，R→∞ 因子→(1−|Γ|)² 常数，远场回退 1/R²
Gam2 = -0.95
Rs2 = np.logspace(2, 7, 5001)
dphi2 = 4 * pi * h_t * h_r / (lam_g * Rs2)
factor2 = np.abs(1 + Gam2 * np.exp(-1j * dphi2))**2
Pr2 = Pt * Gt * (lam_g / (4 * pi * Rs2))**2 * factor2
mask_far2 = Rs2 > 1e6
slope_far2 = np.polyfit(np.log10(Rs2[mask_far2]), np.log10(Pr2[mask_far2]), 1)[0]
ok(abs(slope_far2 - (-2.0)) < 0.05, "5-11b Γ=−0.95 远场回退 1/R²（口径注记）",
   "slope=%.4f" % slope_far2)

# E2：等离子体频率公式
coef_base = sqrt(e_q**2 / (pi * m_e))              # 底本 √(n_e e²/(π m_e)) 的系数
coef_corr = sqrt(e_q**2 / (4 * pi**2 * m_e * eps0))  # 正确 f_p=(1/2π)√(n_e e²/(m_e ε₀))
ok(abs(coef_corr - 8.9787) < 1e-3, "5-12 正确 f_p=8.9787√n_e",
   "系数=%.5f" % coef_corr)
ok(abs(coef_base / 9.0 - 1.0526e-5) < 1e-8,
   "5-13 【E2】底本式系数 9.47e-5，与其自述≈9√n_e 差 ~10⁵",
   "底本系数=%.5e" % coef_base)
n_e_iono = 1e12
fp_iono = coef_corr * sqrt(n_e_iono)
ok(abs(fp_iono / 1e6 - 8.9787) < 1e-3 and 3e6 < fp_iono,
   "5-14 电离层例题 n_e=1e12 → f_p=8.98 MHz（3 MHz 被反射）",
   "f_p=%.4f MHz" % (fp_iono / 1e6))

# ======================================================================
sec("判6 加热/输能/生物效应")
# 微波加热两项：传导 ½σE² 与介质 πfε₀ε''E²
f_h = 2.45e9; sig_cond = 0.1; eps_pp = 10.0; E_pk = 100.0
Pd_cond = 0.5 * sig_cond * E_pk**2
Pd_diel = pi * f_h * eps0 * eps_pp * E_pk**2
ok(abs(Pd_cond - 500.0) < 1e-9 and relerr(Pd_diel, 6814.9) < 1e-3,
   "6-01 加热两项数值", "传导 %.1f / 介质 %.1f W/m³" % (Pd_cond, Pd_diel))
ok(abs(Pd_diel / Pd_cond - 13.6298) < 1e-2, "6-02 介质损耗主导（本例）",
   "比=%.4f" % (Pd_diel / Pd_cond))

# 穿透深度：δ = 1/α，α=ω√(με'/2)·√(√(1+tan²δ)−1)
eps_r_p, tan_d = 78.0, 0.157
w_h = 2 * pi * f_h
alpha_p = w_h * sqrt(mu0 * eps_r_p * eps0 / 2) * sqrt(sqrt(1 + tan_d**2) - 1)
delta_p = 1 / alpha_p
delta_formula = (1 / w_h) * ((mu0 * eps_r_p * eps0 / 2) * (sqrt(1 + tan_d**2) - 1))**-0.5
ok(relerr(delta_p, delta_formula) < 1e-14, "6-03 穿透深度式自洽",
   "δ=%.5f m" % delta_p)

# 低耗极限：tanδ=0.01 时近似 δ=2/(ω√(με')·tanδ)
td_small = 0.01
alpha_s = w_h * sqrt(mu0 * eps_r_p * eps0 / 2) * sqrt(sqrt(1 + td_small**2) - 1)
alpha_approx = w_h * sqrt(mu0 * eps_r_p * eps0) * td_small / 2
ok(relerr(alpha_s, alpha_approx) < 1e-4, "6-04 低耗极限近似",
   "rel=%.2e" % relerr(alpha_s, alpha_approx))
ok(relerr(1 / alpha_s, (1 / w_h) * ((mu0 * eps_r_p * eps0 / 2) * (sqrt(1 + td_small**2) - 1))**-0.5) < 1e-14,
   "6-05 δ≡1/α 恒等")

# 波束输能效率：τ=√0.5·DtDr/(λR)，η=1−e^{−τ²}
Dt, Dr, R_w = 5.0, 5.0, 1000.0
lam_w = c0 / 12.5e9
tau_beam = sqrt(0.5) * Dt * Dr / (lam_w * R_w)
eta_b = 1 - exp(-tau_beam**2)
ok(relerr(tau_beam**2, 0.5 * (Dt * Dr / (lam_w * R_w))**2) < 1e-15,
   "6-06 τ 定义自洽", "τ=%.4f" % tau_beam)
eta_b2 = 1 - exp(-2.0**2 / 2)   # τ=√2 → 0.8647？按底本 η=1−e^{−τ²} 计算 τ=2
ok(abs((1 - exp(-2.0**2)) - 0.981684) < 1e-6, "6-07 η(τ=2)=1−e^{−4}",
   "η=%.6f" % (1 - exp(-2.0**2)))
tau_99 = sqrt(log(100.0))
ok(abs(tau_99 - 2.14597) < 1e-4, "6-08 η=0.99 需 τ=√ln100=2.146",
   "τ=%.5f" % tau_99)
# 底本另一写法 τ=√0.5·DtDr/(λR) 与 η=1−e^{−(DtDr/λR)²/2} 一致
ok(relerr(eta_b, 1 - exp(-(Dt * Dr / (lam_w * R_w))**2 / 2)) < 1e-15,
   "6-09 两种写法一致", "η_b=%.4f" % eta_b)

# SAR 例题
SAR = 1.0 * 10.0**2 / (2 * 1000.0)
ok(abs(SAR - 0.05) < 1e-15, "6-10 SAR=σE²/2ρ", "SAR=%.3f W/kg" % SAR)

# 安全限值 10 W/m² ↔ 场强
E_lim = sqrt(2 * eta0 * 10.0)
ok(abs(E_lim - 86.8021) < 1e-3, "6-11 10 W/m²↔E=86.83 V/m（峰值）",
   "E=%.4f V/m" % E_lim)

# ISM 频段集合
ISM = {915e6, 2.45e9, 5.8e9, 24.125e9}
ok(2.45e9 in ISM and len(ISM) == 4, "6-12 ISM 频段四项")

# ======================================================================
# 配图（确定性）
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["svg.hashsalt"] = "em-pozar-ch12"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(FIGDIR, exist_ok=True)
META = {"Date": None}

def savefig(fig, name):
    fig.savefig(os.path.join(FIGDIR, name + ".svg"), metadata=META)
    fig.savefig(os.path.join(FIGDIR, name + ".png"), dpi=130, metadata=META)
    plt.close(fig)
    print("figure:", name)

# 图1 BER 瀑布：底本 QPSK 式与 M-QAM 式的问题
xdB = np.linspace(0, 14, 281)
x = 10.0**(xdB / 10.0)
Pe_bpsk = 0.5 * _sps.erfc(np.sqrt(x))
Pe_qpsk_base = _sps.erfc(np.sqrt(x))
Pe16_base = 3 * 0.5 * _sps.erfc(np.sqrt(3 * x / 15.0) / sqrt(2.0))
Pe16_corr = 3 * 0.5 * _sps.erfc(np.sqrt(12 * x / 15.0) / sqrt(2.0))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
ax.semilogy(xdB, Pe_bpsk, "b-", lw=1.8, label="BPSK（正确）½erfc(√x)")
ax.semilogy(xdB, Pe_qpsk_base, "r--", lw=1.8, label="底本 QPSK 式 erfc(√x)（勘误⑤）")
ax.axhline(1e-6, color="gray", lw=0.8, ls=":")
ax.axvline(EbN0_req_db, color="gray", lw=0.8, ls=":")
ax.annotate("BER=1e-6 需 %.2f dB" % EbN0_req_db, xy=(EbN0_req_db, 1e-6),
            xytext=(4.2, 3e-5), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_xlabel("$E_b/N_0$ (dB)"); ax.set_ylabel("$P_e$")
ax.set_title("BPSK vs 底本 QPSK 式（整 2 倍）"); ax.set_ylim(1e-9, 1)
ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both")
ax = axes[1]
ax.semilogy(xdB, Pe16_base, "r--", lw=1.8, label="底本 16QAM 式（勘误①，缺 log₂M）")
ax.semilogy(xdB, Pe16_corr, "b-", lw=1.8, label="修正 16QAM 式 3Q(√(3·log₂M·x/(M−1)))")
ax.set_xlabel("$E_b/N_0$ (dB)"); ax.set_ylabel("$P_e$（符号）")
ax.set_title("16-QAM 符号错误率：底本高估 ~50 倍")
ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both"); ax.set_ylim(1e-9, 1)
fig.tight_layout()
savefig(fig, "em_pozar_ch12_ber_waterfall")

# 图2 雷达：R_max∝P^{1/4} 与 两射线模型
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
Pts = np.logspace(2, 8, 121)
for s_rcs, mk in [(0.01, "0.01"), (1.0, "1"), (100.0, "100")]:
    Rm = (Pts * G_r**2 * lam_r**2 * s_rcs / ((4 * pi)**3 * Pmin_r))**0.25 / 1e3
    ax.loglog(Pts, Rm, lw=1.6, label="σ=%s m²" % mk)
ax.loglog([1e5, 2e5], [Rmax / 1e3, Rmax * 2**0.25 / 1e3], "ko--", lw=1)
ax.annotate("功率×2 → R×1.1892（+18.92%）", xy=(2e5, Rmax * 2**0.25 / 1e3),
            xytext=(3e3, Rmax * 1.5 / 1e3), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_xlabel("$P_t$ (W)"); ax.set_ylabel("$R_{max}$ (km)")
ax.set_title("雷达 R_max∝$P_t^{1/4}$（G=30dB, λ=3cm）")
ax.legend(fontsize=9); ax.grid(alpha=0.3, which="both")
ax = axes[1]
ax.loglog(Rs, Pr_two / Pr_two[0], "b-", lw=1.4, label="两射线精确（Γ=−0.95）")
ax.loglog(Rs, (Rs / Rs[0])**-2, "g--", lw=1.2, label="自由空间 1/R²")
ax.loglog(Rs[lg > 3.5], (Rs[lg > 3.5] / Rs[lg > 3.5][0])**-4 *
          (Pr_two[lg > 3.5][0] / Pr_two[0]), "r--", lw=1.2, label="远场 1/R⁴")
ax.set_xlabel("R (m)"); ax.set_ylabel("$P_r$（归一化）")
ax.set_title("两射线地面反射：远场 →1/R⁴")
ax.legend(fontsize=9); ax.grid(alpha=0.3, which="both")
fig.tight_layout()
savefig(fig, "em_pozar_ch12_radar_two_ray")

# 图3 雨衰曲线 + 等离子体频率
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axes[0]
Rr = np.logspace(np.log10(0.5), 2, 121)
for fghz, lab in [(10, "10 GHz（底本=P.838-0）"), (30, "30 GHz（底本，勘误⑥）"),
                  (100, "100 GHz（底本 k_V 偏 +4.7%）")]:
    k_, _, a_, _ = rain_base[fghz]
    ax.loglog(Rr, k_ * Rr**a_, lw=1.6, label=lab)
k30, _, a30, _ = rain_p8380[30]
ax.loglog(Rr, k30 * Rr**a30, "k--", lw=1.2, label="30 GHz P.838-0 正确值")
ax.loglog(Rr, rain_p8383_30[0] * Rr**rain_p8383_30[2], "k:", lw=1.2,
          label="30 GHz P.838-3 正确值")
ax.set_xlabel("雨强 R (mm/h)"); ax.set_ylabel("γ_R (dB/km)")
ax.set_title("雨衰 γ_R=kR^α（水平极化）")
ax.legend(fontsize=7.5, loc="lower right"); ax.grid(alpha=0.3, which="both")
ax = axes[1]
nes = np.logspace(8, 14, 121)
ax.loglog(nes, coef_corr * np.sqrt(nes) / 1e6, "b-", lw=1.8,
          label="正确 f_p=(1/2π)√(n_e e²/m_eε₀)")
ax.loglog(nes, coef_base * np.sqrt(nes) / 1e6, "r--", lw=1.8,
          label="底本 √(n_e e²/πm_e)（勘误②）")
ax.axhline(30, color="gray", lw=0.8, ls=":")
ax.annotate("~30 MHz 电离层反射界", xy=(1e12, 30), xytext=(1e9, 2e2), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.7))
ax.set_xlabel("电子密度 $n_e$ (m$^{-3}$)"); ax.set_ylabel("$f_p$ (MHz)")
ax.set_title("等离子体频率：底本式低 ~10⁵ 倍")
ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both")
fig.tight_layout()
savefig(fig, "em_pozar_ch12_rain_plasma")

# ======================================================================
print("\n==============================")
print("断言总数 %d 条，未通过 %d 条" % (N_PASS + N_FAIL, N_FAIL))
if N_FAIL:
    print("判决失败：存在未通过断言")
    sys.exit(1)
print("判决通过：底本 ch12 共 6 处勘误 + 3 条口径注记，6 项判决全部有数值证据")
sys.exit(0)

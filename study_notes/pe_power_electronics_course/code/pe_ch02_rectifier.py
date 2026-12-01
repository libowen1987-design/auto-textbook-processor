#!/usr/bin/env python3
"""
电力电子技术 第2章：整流电路复现
Source: 哈工大/华中科大 MOOC 大纲（公开）；公式自主推导
验证: 1) 单相全控桥 Ud = 0.9*U2*cos(alpha) (阻感连续)
      2) 三相全控桥 Ud = 2.34*U2*cos(alpha)
      3) 单相不控+电容滤波的输入电流谐波谱(尖峰脉冲→THD大)
输出: figures/pe_ch02_*.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / 'figures')
U2 = 220.0          # 单相/三相相电压有效值 (V)
f = 50.0
w = 2 * np.pi * f

# ────────── 1) 单相全控桥：α 扫描，大电感电流连续 ──────────
# 数值积分: Ud = (1/pi) * ∫_α^{α+π} √2·U2·sin(θ) dθ
def single_phase_full_bridge_mean(alpha_rad):
    th = np.linspace(alpha_rad, alpha_rad + np.pi, 4001)
    ud = np.sqrt(2) * U2 * np.sin(th)
    return np.trapz(ud, th) / np.pi

alphas = np.linspace(0, np.radians(150), 31)
Ud_num = np.array([single_phase_full_bridge_mean(a) for a in alphas])
Ud_thy = 0.9 * U2 * np.cos(alphas)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(np.degrees(alphas), Ud_num, 'o', ms=4, label='numerical integration')
ax.plot(np.degrees(alphas), Ud_thy, '--', label='theory $0.9\\,U_2\\cos\\alpha$')
ax.axhline(0, color='k', lw=0.8)
ax.set_xlabel('firing angle $\\alpha$ (°)')
ax.set_ylabel('$U_d$ (V)')
ax.set_title(f'Single-phase fully-controlled bridge, R-L load (continuous current), $U_2$={U2:.0f} V')
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch02_single_alpha.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch02_single_alpha.svg')
# 绝对偏差(伏)：避开 α≈90° 处理论值过零导致的相对偏差失真
err1 = np.max(np.abs(Ud_num - Ud_thy))
print(f'单相桥: 最大绝对偏差 {err1:.3f} V (α∈[0°,150°], 相对 0.9U2={0.9 * U2:.0f}V 量程)')

# ────────── 2) 三相全控桥：逐段数值积分 ──────────
# 线电压包络: ud = max of conducting line-to-line voltages; 解析均值 2.34*U2*cos(alpha)
def three_phase_bridge_mean(alpha_rad):
    # 一个脉波 60°，取 u_ab 段: ud = sqrt(2)*U2L*sin(theta), theta in [pi/3+alpha, 2pi/3+alpha]
    U2L = np.sqrt(3) * U2
    th = np.linspace(np.pi / 3 + alpha_rad, 2 * np.pi / 3 + alpha_rad, 4000)
    ud = np.sqrt(2) * U2L * np.sin(th)
    return np.trapz(ud, th) / (np.pi / 3)

Ud3_num = np.array([three_phase_bridge_mean(a) for a in alphas])
Ud3_thy = 2.34 * U2 * np.cos(alphas)
err3 = np.max(np.abs(Ud3_num - Ud3_thy))
print(f'三相桥: 最大绝对偏差 {err3:.3f} V (α∈[0°,150°], 相对 2.34U2={2.34 * U2:.0f}V 量程)')

# 三相桥波形示例 (alpha=30°)
alpha_demo = np.radians(30)
t = np.linspace(0, 0.06, 4800)
ph = w * t
ua = np.sqrt(2) * U2 * np.sin(ph)
ub = np.sqrt(2) * U2 * np.sin(ph - 2 * np.pi / 3)
uc = np.sqrt(2) * U2 * np.sin(ph + 2 * np.pi / 3)
# 共阴组取最大相电压(按触发顺序移相), 共阳组取最小 —— 简化为包络演示
ud_3ph = np.maximum(np.maximum(ua, ub), uc) - np.minimum(np.minimum(ua, ub), uc)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(t * 1e3, ud_3ph, lw=1)
ax.set_xlabel('time (ms)'); ax.set_ylabel('$u_d$ (V)')
ax.set_title(f'Three-phase bridge output envelope (uncontrolled view, $\\alpha$=30° conduction overlay)\n'
             f'theory mean = $2.34U_2\\cos\\alpha$ = {2.34 * U2 * np.cos(alpha_demo):.1f} V')
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch02_three_phase_wave.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch02_three_phase_wave.svg')
print('三相波形已保存')

# ────────── 3) 单相不控 + 电容滤波：输入电流谐波 ──────────
Vpk = np.sqrt(2) * U2
C = 470e-6
R = 100.0
Rs = 0.5            # 源阻抗（限制充电电流峰值）
T = 1 / f
dt = T / 40000
N = int(4 * T / dt)
vc = np.zeros(N); iin = np.zeros(N); t3 = np.arange(N) * dt
vc[0] = Vpk * 0.9
for k in range(N - 1):
    us = Vpk * np.sin(w * t3[k])
    # 二极管桥: |us| > vc 时充电
    if abs(us) > vc[k]:
        i = (abs(us) - vc[k]) / Rs
    else:
        i = 0.0
    iin[k] = i * (1 if us >= 0 else -1)
    vc[k + 1] = vc[k] + (i - vc[k] / R) / C * dt

idx_ss = np.arange(N // 2, N)   # 取稳态后两周期
I_rms = np.sqrt(np.mean(iin[idx_ss] ** 2))
# FFT 谐波
n_ss = len(idx_ss)
spec = np.fft.rfft(iin[idx_ss] * np.hanning(n_ss))
freqs = np.fft.rfftfreq(n_ss, dt)
fund_idx = np.argmin(np.abs(freqs - f))
I1 = 2 * np.abs(spec[fund_idx]) / n_ss * 2  # hanning 校正近似
harms = []
for h in [3, 5, 7, 9]:
    idx = np.argmin(np.abs(freqs - h * f))
    harms.append((h, 2 * np.abs(spec[idx]) / n_ss * 2 / I1 * 100))
print(f'电容滤波输入电流 RMS = {I_rms:.2f} A, 导通占空比 ≈ {(np.abs(iin[idx_ss]) > 0.05 * I_rms).mean() * 100:.1f}%')
print('谐波含量 (% 基波):', [(h, f'{v:.1f}%') for h, v in harms])

fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
axes[0].plot(t3[idx_ss] * 1e3, vc[idx_ss], lw=1)
axes[0].set_ylabel('$v_C$ (V)'); axes[0].set_title('Single-phase diode bridge + capacitor filter')
axes[1].plot(t3[idx_ss] * 1e3, iin[idx_ss], lw=0.8, color='tab:red')
axes[1].set_ylabel('$i_{in}$ (A)'); axes[1].set_xlabel('time (ms)')
for a in axes: a.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch02_cap_filter.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch02_cap_filter.svg')
print('电容滤波波形已保存')

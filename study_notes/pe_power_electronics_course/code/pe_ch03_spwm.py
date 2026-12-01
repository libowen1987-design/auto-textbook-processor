#!/usr/bin/env python3
"""
电力电子技术 第3章：逆变电路复现 —— SPWM 生成与谐波分析
Source: 哈工大/华中科大 MOOC 第3/4章大纲（公开）；公式自主推导
验证:
 1) 双极性 SPWM 基波幅值 U_o1m = m_a * U_d (线性区)
 2) 单极性倍频调制等效开关频率翻倍（首个谐波簇位置对比）
 3) 三相方波线电压基波 = 0.78 * U_d，谐波谱 6k±1
输出: figures/pe_ch03_*.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / 'figures')

U_d = 400.0        # 直流母线电压 (V)
f1 = 50.0          # 基波频率 (Hz)
f_c = 2000.0       # 载波频率 (Hz)，N=40

T_span = 0.04      # 2 个基波周期
fs = 500e3
t = np.arange(0, T_span, 1 / fs)

mod_wave = np.sin(2 * np.pi * f1 * t)                 # 调制波
carrier = 2 * (f_c * t % 1.0) - 1.0                   # 三角载波 [-1,1]
ma_list = [0.3, 0.6, 0.9]

# ────────── 1) 双极性 SPWM：基波幅值线性验证 ──────────
U1_num, U1_thy = [], []
for ma in ma_list:
    pwm = np.where(ma * mod_wave > carrier, 1.0, -1.0) * U_d
    # FFT 取基波幅值（取中间一个整周期窗口）
    idx_win = np.arange(len(t) // 4, 3 * len(t) // 4)  # 中间 1 个基波周期
    n_win = len(idx_win)
    spec = np.fft.rfft(pwm[idx_win])
    freqs = np.fft.rfftfreq(n_win, 1 / fs)
    i1 = np.argmin(np.abs(freqs - f1))
    U1_num.append(2 * np.abs(spec[i1]) / n_win)
    U1_thy.append(ma * U_d)

fig, ax = plt.subplots(figsize=(6, 4.5))
ax.plot(ma_list, U1_num, 'o', ms=7, label='FFT fundamental amplitude')
ax.plot(ma_list, U1_thy, '--', label='theory $m_a \\cdot U_d$')
ax.set_xlabel('modulation index $m_a$')
ax.set_ylabel('fundamental amplitude (V)')
ax.set_title(f'Bipolar SPWM fundamental gain, $U_d$={U_d:.0f} V, $f_c$={f_c:.0f} Hz')
ax.grid(alpha=0.3); ax.legend()
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch03_spwm_gain.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch03_spwm_gain.svg')
err_gain = [abs(n - th) / th * 100 for n, th in zip(U1_num, U1_thy)]
print('基波幅值验证 (m_a, 数值V, 理论V, 偏差%):')
for ma, n, th, e in zip(ma_list, U1_num, U1_thy, err_gain):
    print(f'  ma={ma}: {n:.1f} V vs {th:.1f} V, err={e:.2f}%')

# ────────── 2) 双极性 vs 单极性倍频：谐波簇位置 ──────────
ma = 0.9
# 双极性
pwm_bi = np.where(ma * mod_wave > carrier, 1.0, -1.0) * U_d
# 单极性倍频（H桥）：左臂 sign(mod>carrier)，右臂 sign(-mod>carrier)
leg_a = np.where(ma * mod_wave > carrier, 1.0, 0.0) + np.where(ma * mod_wave > carrier, 0.0, 0.0)
va = np.where(ma * mod_wave > carrier, 1.0, 0.0)      # 左桥臂上管
vb = np.where(-ma * mod_wave > carrier, 1.0, 0.0)     # 右桥臂上管(反向调制波)
u_leg_a = np.where(va > 0.5, U_d / 2, -U_d / 2)       # 对直流中点
u_leg_b = np.where(vb > 0.5, U_d / 2, -U_d / 2)
pwm_uni = u_leg_a - u_leg_b                           # H桥输出: +Ud / 0 / -Ud

def spectrum(sig, fs, n_max):
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(len(sig), 1 / fs)
    mag = 2 * np.abs(spec) / len(sig)
    keep = freqs < n_max
    return freqs[keep], mag[keep]

fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
for ax, sig, name in [(axes[0], pwm_bi, 'Bipolar SPWM'),
                      (axes[1], pwm_uni, 'Unipolar (frequency-doubled) SPWM')]:
    fr, mg = spectrum(sig, fs, 6000)
    ax.vlines(fr, 0, mg, lw=0.7)
    ax.set_ylabel('amplitude (V)')
    ax.set_title(f'{name}, $m_a$=0.9 — harmonic clusters around $f_c$ / $2f_c$')
    ax.grid(alpha=0.3)
axes[1].set_xlabel('frequency (Hz)')
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch03_spwm_spectrum.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch03_spwm_spectrum.svg')

def first_cluster(sig, fs):
    fr, mg = spectrum(sig, fs, 6000)
    above = (fr > 3 * f1) & (mg > 0.05 * U_d)
    return fr[above][0] if above.any() else float('nan')

fc_bi, fc_uni = first_cluster(pwm_bi, fs), first_cluster(pwm_uni, fs)
print(f'首个谐波簇中心: 双极性 {fc_bi:.0f} Hz (≈fc={f_c:.0f}), 单极性倍频 {fc_uni:.0f} Hz (≈2fc={2 * f_c:.0f})')

# ────────── 3) 三相方波（180°导通）：线电压基波 0.78*Ud ──────────
ph = 2 * np.pi * f1 * t
def square180(theta):
    return np.where(np.sin(theta) >= 0, 1.0, -1.0)

# 相对直流中点的桥臂电压（180°方波），相电压 = 桥臂电压组合
ua = square180(ph)
ub = square180(ph - 2 * np.pi / 3)
uc = square180(ph + 2 * np.pi / 3)
u_uv = (ua - ub) * U_d / 2        # 线电压

fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(t * 1e3, u_uv, lw=1)
ax.set_xlabel('time (ms)'); ax.set_ylabel('$u_{UV}$ (V)')
ax.set_title('Three-phase VSI, 180° conduction — line voltage six-step waveform')
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch03_three_phase_sixstep.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch03_three_phase_sixstep.svg')

idx_win3 = np.arange(len(t) // 4, 3 * len(t) // 4)
n_win3 = len(idx_win3)
spec3 = np.fft.rfft(u_uv[idx_win3])
fr3 = np.fft.rfftfreq(n_win3, 1 / fs)
mg3 = 2 * np.abs(spec3) / n_win3
i1_3 = np.argmin(np.abs(fr3 - f1))
U1_3_num = mg3[i1_3] / np.sqrt(2)      # 有效值
U1_3_thy = 0.78 * U_d
harm = {}
for h in [5, 7, 11, 13]:
    ih = np.argmin(np.abs(fr3 - h * f1))
    harm[h] = mg3[ih] / mg3[i1_3] * 100
print(f'三相方波线电压基波有效值: 数值 {U1_3_num:.1f} V vs 理论 0.78*Ud = {U1_3_thy:.1f} V'
      f' (偏差 {abs(U1_3_num - U1_3_thy) / U1_3_thy * 100:.2f}%)')
print('谐波含量 (% 基波, 理论 100/h):', {h: f'{v:.1f}% (理论 {100 / h:.1f}%)' for h, v in harm.items()})

#!/usr/bin/env python3
"""
电力电子技术 第1章：功率半导体器件能力图 + Buck 伏秒平衡数值验证
Source: 哈工大/华中科大《电力电子技术》MOOC 第1-2章大纲（公开）；
        公式为自主推导（伏秒平衡：稳态电感电压周期积分为零）
输出: figures/pe_ch01_device_map.png, figures/pe_ch01_buck_voltsec.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / 'figures')

# ────────────────────── Part 1: 器件能力谱系图 ──────────────────────
devices = {
    # 名称: (典型最高耐压 V, 典型可用开关频率 Hz)
    'Power Diode':      (6500, 1e5),
    'SCR (Thyristor)':  (8500, 1e3),
    'GTO':              (6500, 2e3),
    'Si IGBT':          (6500, 5e4),
    'IGCT':             (6500, 1e4),
    'Si MOSFET':        (1000, 1e6),
    'SiC MOSFET':       (3300, 5e5),
    'GaN HEMT':         (650,  5e6),
}

fig, ax = plt.subplots(figsize=(8, 5))
for name, (v, f) in devices.items():
    ax.scatter(v, f, s=90, zorder=3)
    ax.annotate(name, (v, f), textcoords='offset points', xytext=(6, 6), fontsize=9)
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('Blocking voltage (V)')
ax.set_ylabel('Usable switching frequency (Hz)')
ax.set_title('Power semiconductor device capability map\n(typical classes, order-of-magnitude)')
ax.grid(True, which='both', alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch01_device_map.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch01_device_map.svg')
print('saved device map')

# ────────────────────── Part 2: Buck 斩波器 —— 伏秒平衡数值验证 ──────────────────────
# 参数（工程口径：48V 车载/电源母线降 24V）
V_in  = 48.0       # 输入电压 (V)
D     = 0.5        # 占空比
f_sw  = 100e3      # 开关频率 (Hz)
L     = 100e-6     # 电感 (H)
C     = 47e-6      # 电容 (F)
R     = 10.0       # 负载 (Ω)

T = 1.0 / f_sw
t = np.linspace(0, 3 * T, 3000)

# 开关函数与开关节点电压（理想器件）
s = ((t % T) < D * T).astype(float)
v_sw = s * V_in

# 数值积分求解 (v_L = v_sw - v_out), i_L' = v_L/L, v_out' = (i_L - v_out/R)/C
i_L = np.zeros_like(t)
v_out = np.zeros_like(t)
v_out[0] = D * V_in          # 从稳态猜测起步
i_L[0] = v_out[0] / R
dt = t[1] - t[0]
for k in range(len(t) - 1):
    v_L = v_sw[k] - v_out[k]
    i_L[k + 1]   = i_L[k]   + v_L / L * dt
    v_out[k + 1] = v_out[k] + (i_L[k] - v_out[k] / R) / C * dt

# 解析值
V_out_theory = D * V_in                          # 伏秒平衡: D*(V_in-V_out)*T = V_out*(1-D)*T
dI_L = (V_in - V_out_theory) * D * T / L         # 电感电流纹波
dV_out = dI_L / (8 * C * f_sw)                   # 输出纹波近似（电容主导）
R_crit = 2 * L / ((1 - D) * T)                   # CCM/DCM 临界负载
V_out_num = v_out[int(2 * T / dt):].mean()       # 第三个周期的数值平均

print(f'V_out 理论(D·Vin)      = {V_out_theory:.3f} V')
print(f'V_out 数值(周期3均值)  = {V_out_num:.3f} V  (误差 {abs(V_out_num - V_out_theory) / V_out_theory * 100:.3f}%)')
print(f'电感电流纹波 ΔI_L      = {dI_L * 1e3:.2f} mA (理论)')
print(f'临界负载(连续边界)     = {R_crit:.1f} Ω')

fig, axes = plt.subplots(3, 1, figsize=(8, 8), sharex=True)
axes[0].plot(t * 1e6, v_sw, lw=1)
axes[0].set_ylabel('$v_{sw}$ (V)'); axes[0].set_title(f'Buck converter, $V_{{in}}$={V_in:.0f} V, D={D}, $f_{{sw}}$={f_sw/1e3:.0f} kHz')
axes[1].plot(t * 1e6, i_L * 1e3, lw=1)
axes[1].axhline(V_out_theory / R * 1e3, color='r', ls='--', lw=1, label='$I_{L,avg}=V_{out}/R$')
axes[1].set_ylabel('$i_L$ (mA)'); axes[1].legend(fontsize=8)
axes[2].plot(t * 1e6, v_out, lw=1)
axes[2].axhline(V_out_theory, color='r', ls='--', lw=1, label='$D \\cdot V_{in}$ (volt-second balance)')
axes[2].set_ylabel('$v_{out}$ (V)'); axes[2].set_xlabel('time (µs)'); axes[2].legend(fontsize=8)
for a in axes: a.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch01_buck_voltsec.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch01_buck_voltsec.svg')
print('saved buck waveform')

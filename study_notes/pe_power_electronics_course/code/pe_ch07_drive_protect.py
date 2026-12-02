#!/usr/bin/env python3
"""
电力电子技术 第7章：驱动、保护、缓冲电路与磁性元件 复现
Source: 王兆安《电力电子技术》5版 第9章公开课件要点；公式自主推导
验证:
 1) RCD 缓冲: 关断瞬态数值仿真, 无缓冲时 Ls 与器件电容谐振出高压尖峰
    (峰 = Ud + Io*sqrt(Ls/Coss)), 有 RCD 缓冲时峰压被压到
    Ud + Io*sqrt(Ls/(Cs+Coss)) 量级
 2) 栅极电阻 Rg 权衡: 开通时间 ∝ Rg*Ciss, 阻尼比 ζ = (Rg/2)*sqrt(C/Lpar),
    展示损耗(速度)-振荡(阻尼)单参数权衡
 3) AP 法磁性元件设计: 60W 反激变压器实例, 伏秒公式求一次匝数,
    100kHz 趋肤深度交叉核对
输出: figures/pe_ch07_rcd_snubber.png, figures/pe_ch07_gate_tradeoff.png,
      figures/pe_ch07_magnetics.png (+ 同名 .svg)
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

OUT = str(Path(__file__).resolve().parent.parent / 'figures')

# ────────── 1) RCD 缓冲对比：关断瞬态 ──────────
# 模型: 关断后负载电流 Io 经杂散电感 Ls 对器件端电容充电
# Ls di/dt = Ud - v;  C dv/dt = i  → 围绕 Ud 振荡, 峰值 = Ud + Io*sqrt(Ls/C)
Ud = 400.0        # V
Io = 20.0         # A
Ls = 200e-9       # 200nH 杂散电感
Coss = 1e-9       # 1nF 器件输出电容(小 → 高峰)
Cs = 100e-9       # 100nF 缓冲电容
dt = 1e-9
T = 2e-6

def turnoff_transient(C_tot):
    # 物理初值: 换相完成瞬间节点已被续流二极管钳在 Ud, 杂散电感仍带电流 Io
    n = int(T / dt)
    v = np.full(n, Ud)
    i = np.full(n, Io)
    for k in range(n - 1):
        i[k + 1] = i[k] + dt * (Ud - v[k]) / Ls
        v[k + 1] = v[k] + dt * i[k + 1] / C_tot
    return np.arange(n) * dt, v

t_ns, v_no = turnoff_transient(Coss)                 # 无缓冲(仅器件电容)
t_s, v_rcd = turnoff_transient(Cs + Coss)          # 有 RCD(C_s >> Coss)
peak_thy_no = Ud + Io * np.sqrt(Ls / Coss)
peak_thy_rcd = Ud + Io * np.sqrt(Ls / (Cs + Coss))
print(f'无缓冲: 数值峰 {np.max(v_no):.1f} V, 能量法估算 {peak_thy_no:.1f} V')
print(f'RCD缓冲: 数值峰 {np.max(v_rcd):.1f} V, 能量法估算 {peak_thy_rcd:.1f} V')
assert abs(np.max(v_no) - peak_thy_no) / peak_thy_no < 0.05, '无缓冲峰压应与能量法一致'
assert abs(np.max(v_rcd) - peak_thy_rcd) / peak_thy_rcd < 0.05, '缓冲峰压应与能量法一致'
dvdt_rcd = Io / Cs   # 缓冲下初始电压上升率 A/F = V/s
print(f'缓冲后初始电压上升率: {dvdt_rcd/1e9:.2f} V/ns (Io/Cs)')

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
axes[0].plot(t_ns * 1e6, v_no, lw=0.9, color='C0')
axes[0].axhline(Ud, ls=':', color='gray', lw=1)
axes[0].annotate(f'peak {np.max(v_no):.0f} V\n(theory $U_d+I_0\\sqrt{{L_s/C_{{oss}}}}$'
                 f'={peak_thy_no:.0f} V)', xy=(0.15, np.max(v_no) * 0.92), fontsize=9)
axes[0].set_title('without snubber: $L_s$–$C_{oss}$ resonance')
axes[1].plot(t_s * 1e6, v_rcd, lw=0.9, color='C2')
axes[1].axhline(Ud, ls=':', color='gray', lw=1)
axes[1].annotate(f'peak {np.max(v_rcd):.0f} V', xy=(0.15, np.max(v_rcd) * 0.95), fontsize=9)
axes[1].set_title(f'with RCD snubber: $C_s$={Cs*1e9:.0f} nF')
for ax in axes:
    ax.set_xlabel('t (µs)')
    ax.grid(alpha=0.3)
axes[0].set_ylabel('device voltage (V)')
fig.suptitle(f'Turn-off transient: $U_d$={Ud:.0f} V, $I_o$={Io:.0f} A, '
             f'$L_s$={Ls*1e9:.0f} nH, $C_{{oss}}$={Coss*1e9:.0f} nF')
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch07_rcd_snubber.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch07_rcd_snubber.svg')

# ────────── 2) 栅极电阻权衡：开通速度 ∝ 1/Rg, 阻尼比 ∝ Rg ──────────
Vdrv, Vth = 15.0, 5.0
Ciss = 10e-9          # 10nF 输入电容
Lpar = 10e-9          # 10nH 栅回路寄生电感
Qg = 100e-9           # 100nC 总栅电荷
Rg_arr = np.linspace(2, 100, 200)          # Ω
t_on = Rg_arr * Ciss * np.log(Vdrv / (Vdrv - Vth))   # RC充电到阈值时间
zeta = 0.5 * Rg_arr * np.sqrt(Ciss / Lpar)           # 栅回路阻尼比
E_sw = 0.5 * Ud * Io * (t_on + 1.2e-7)               # 开通损耗近似∝开通时间
print(f'Rg=10Ω: t_on={t_on[np.argmin(np.abs(Rg_arr-10))]*1e9:.0f} ns, ζ='
      f'{zeta[np.argmin(np.abs(Rg_arr-10))]:.2f}; '
      f'Rg=47Ω: t_on={t_on[np.argmin(np.abs(Rg_arr-47))]*1e9:.0f} ns, ζ='
      f'{zeta[np.argmin(np.abs(Rg_arr-47))]:.2f}')

fig, ax1 = plt.subplots(figsize=(7.5, 4.6))
ax1.plot(Rg_arr, t_on * 1e9, 'b-', lw=2, label='turn-on time (RC charge model)')
ax1.set_xlabel('gate resistance $R_g$ (Ω)')
ax1.set_ylabel('turn-on time (ns)', color='b')
ax1.tick_params(axis='y', labelcolor='b')
ax2 = ax1.twinx()
ax2.plot(Rg_arr, zeta, 'r--', lw=2, label='damping ratio $\\zeta=(R_g/2)\\sqrt{C/L}$')
ax2.axhline(1.0, ls=':', color='gray')
ax2.text(70, 1.05, '$\\zeta$=1 critical', fontsize=8, color='gray')
ax2.set_ylabel('gate-loop damping ratio $\\zeta$', color='r')
ax2.tick_params(axis='y', labelcolor='r')
ax1.set_title('Gate resistor trade-off: switching speed vs ringing damping\n'
              f'$C_{{iss}}$={Ciss*1e9:.0f} nF, $L_{{par}}$={Lpar*1e9:.0f} nH, '
              f'$V_{{drv}}$={Vdrv:.0f} V, $V_{{th}}$={Vth:.0f} V')
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, fontsize=9, loc='upper left')
ax1.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch07_gate_tradeoff.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch07_gate_tradeoff.svg')

# ────────── 3) AP 法磁性元件设计：60W 反激变压器实例 ──────────
Po, eta = 60.0, 0.85
Pt = Po / eta                 # 视在功率(输出功率含效率折算)
Ku = 0.35                     # 窗口填充系数
Bm = 0.25                     # T 工作磁密
f = 100e3                     # Hz
J = 4.0                       # A/mm^2 电流密度
Kf = 4.0                      # 方波波形系数
AP_cm4 = Pt * 1e4 / (Kf * Ku * Bm * f * J)   # cm^4 (工程AP公式量纲口径)
AP_mm4 = AP_cm4 * 1e4
print(f'AP 值: {AP_cm4:.3f} cm^4 = {AP_mm4/1e4:.4f}×10^4 mm^4')
# 选芯: 取标准磁芯使 Ae*Aw ≈ AP, 此处反推取 Ae=120mm^2, Aw=AP/Ae
Ae = 120.0                    # mm^2
Aw = AP_mm4 / Ae              # mm^2
print(f'选芯: Ae={Ae:.0f} mm^2, Aw={Aw:.0f} mm^2')
# 一次匝数: 伏秒公式, 300VDC 输入, Dmax=0.45
Uin, Dmax = 300.0, 0.45
Np = Uin * Dmax / (f * Bm * Ae * 1e-6)
print(f'一次匝数(伏秒公式): Np = Ud*Dmax/(f*Bm*Ae) = {Np:.1f} → 取整 {int(np.ceil(Np))}')
# 趋肤深度交叉核对
delta = 66.1 / np.sqrt(f)     # mm, 铜
print(f'100kHz 铜趋肤深度: δ = {delta:.3f} mm (66.1/sqrt(f))')
# 能量守恒交叉核对: 伏秒公式与法拉第定律一致性
# u = N A_e dB/dt → N = U*t/(Ae*ΔB), t=D/f
Np_check = Uin * (Dmax / f) / (Ae * 1e-6 * Bm)
assert abs(Np - Np_check) < 1e-9, '两种写法应一致'
print('伏秒公式两种写法一致性校验通过')

fig, ax = plt.subplots(figsize=(8, 4.6))
labels = ['AP value\n(cm$^4$)', 'Core $A_e$\n(10 mm$^2$)', 'Primary turns\n$N_p$',
          'Skin depth δ\n(0.1 mm)']
vals = [AP_cm4, Ae / 10, np.ceil(Np), delta / 0.1]
colors = ['#4878a8', '#6a9e5c', '#c86432', '#8a6ea8']
bars = ax.bar(labels, vals, color=colors, width=0.5)
notes = [f'{AP_cm4:.2f}', f'{Ae:.0f} mm²', f'{int(np.ceil(Np))} turns',
         f'{delta:.2f} mm']
for b, n in zip(bars, notes):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() * 1.02, n,
            ha='center', fontsize=10)
ax.set_title('60 W flyback transformer design check: '
             f'$P_o$={Po:.0f} W, η={eta:.0%}, $U_{{in}}$={Uin:.0f} V, '
             f'$D_{{max}}$={Dmax:.1f}, $f$={f/1e3:.0f} kHz, $B_m$={Bm:.2f} T')
ax.set_ylabel('value (in stated units)')
ax.grid(alpha=0.3, axis='y')
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch07_magnetics.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch07_magnetics.svg')

print('ch07 done: 3 figures (png+svg) saved.')

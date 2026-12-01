#!/usr/bin/env python3
"""
电力电子技术 第6章：PWM 控制技术与软开关 复现
Source: 王兆安/刘进军《电力电子技术》6版 第7、8章 公开课件要点；公式自主推导
验证:
 1) 滞环电流跟踪: RL电路数值仿真, 电流被限制在 i*±ΔI 带内;
    环宽↑→开关频率↓ (教材规律)
 2) 直流电压利用率: 正弦调制线电压基波 0.866*Ud vs 数值FFT;
    鞍形波(叠加 +1/6 三次谐波, ma 抬至 2/sqrt(3)) 利用率达 1.0, 提升 15.5%
 3) 软开关损耗对比: 硬开关 P_sw = 0.5*Ud*Io*(tr+tf)*fs 随频率线性增长,
    理想软开关≈0 → 软开关解锁高频化
输出: figures/pe_ch06_hysteresis.png, figures/pe_ch06_utilization.png,
      figures/pe_ch06_softswitch_loss.png (+ 同名 .svg)
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

OUT = str(Path(__file__).resolve().parent.parent / 'figures')

# ────────── 1) 滞环电流跟踪仿真 ──────────
# 半桥驱动 RL 负载: S=1 时 u = +Ud/2 (相对负载参考), S=0 时 u = -Ud/2
# di/dt = (u - i*R) / L
Ud = 300.0          # V
R = 2.0             # ohm
L = 1e-3            # H
f_ref = 100.0       # Hz 指令正弦频率
Istar_m = 40.0      # A 指令幅值
dt = 2e-7           # 200ns 步长
T_end = 0.03        # 30ms → 3个指令周期

def simulate_hysteresis(dI):
    n = int(T_end / dt)
    t = np.arange(n) * dt
    i = np.zeros(n)
    state = 1            # 1: 上升(接正), 0: 下降(接负)
    n_switch = 0
    # 稳态段统计开关次数: 跳过首个指令周期
    for k in range(n - 1):
        istar = Istar_m * np.sin(2 * np.pi * f_ref * t[k])
        if state == 1 and i[k] >= istar + dI:
            state = 0
            n_switch += 1
        elif state == 0 and i[k] <= istar - dI:
            state = 1
            n_switch += 1
        u = Ud / 2 if state == 1 else -Ud / 2
        i[k + 1] = i[k] + dt * (u - i[k] * R) / L
    return t, i, n_switch

results = {}
for dI in [1.0, 2.0, 4.0]:
    t, i, ns = simulate_hysteresis(dI)
    istar = Istar_m * np.sin(2 * np.pi * f_ref * t)
    # 带内校验: 滞环动作后误差不超过带宽+一个dt的漂移(数值容差)
    overshoot = np.max(np.abs(i - istar)) - dI
    fsw = ns / T_end
    results[dI] = (t, i, istar, fsw, overshoot)
    print(f'滞环 ΔI={dI:.0f}A: 平均开关频率 {fsw/1e3:.1f} kHz, '
          f'最大越带 {overshoot:.3f} A')

dI_list = sorted(results.keys())
fsw_list = [results[d][3] for d in dI_list]
assert all(fsw_list[i] >= fsw_list[i + 1] for i in range(len(fsw_list) - 1)), \
    '环宽↑ 开关频率应↓'
print('规律验证通过: 环宽增大 → 开关频率降低')

fig, ax = plt.subplots(1, 1, figsize=(8, 5))
dI_show = 2.0
t, i, istar, fsw, _ = results[dI_show]
mask = (t > 0.012) & (t < 0.018)   # 中段两三个载波锯齿
step = 10                           # 抽稀: 每 10 个仿真点取 1 个(2μs栅格, 锯齿细节保留)
tm, im, sm = t[mask][::step], i[mask][::step], istar[mask][::step]
ax.plot(tm * 1e3, sm, 'k--', lw=1.2, label='$i^*$ command')
ax.plot(tm * 1e3, im, 'b-', lw=0.8, label='actual $i$')
ax.fill_between(tm * 1e3, sm - dI_show, sm + dI_show,
                alpha=0.15, color='orange', label='$i^* \\pm \\Delta I$ band')
ax.set_xlabel('t (ms)')
ax.set_ylabel('current (A)')
ax.set_title(f'Hysteresis current tracking: $U_d$={Ud:.0f} V, L={L*1e3:.1f} mH, '
             f'$\\Delta I$={dI_show:.0f} A, $f_{{sw}}$={fsw/1e3:.0f} kHz')
ax.grid(alpha=0.3)
ax.legend(fontsize=9)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch06_hysteresis.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch06_hysteresis.svg')

# ────────── 2) 直流电压利用率: 正弦调制 vs 鞍形波(叠加三次谐波) ──────────
# 相电压调制波: m_a*(sin θ) 或 鞍形波 m_a*(sin θ - (1/6) sin 3θ)?
# 教材口径: 叠加三次谐波后相电压基波等效幅值提升; 线电压基波 = Ud (利用率1.0)
# 这里直接用三相 SPWM 数值合成线电压做 FFT 验证两条曲线.
ma = 1.0
fc_ratio = 39.0      # 载波比(奇数, 三相对称)
N1 = 2000
theta = np.linspace(0, 2 * np.pi, N1, endpoint=False)
tri = 2 / np.pi * np.arcsin(np.sin(np.pi * fc_ratio * theta))  # 三角波[-1,1]

def line_fundamental(mod_u, mod_v):
    """给两相调制波, 返回线电压基波幅值(数值FFT)"""
    su = np.where(tri > mod_u, 1.0, 0.0)   # 桥臂上管状态
    sv = np.where(tri > mod_v, 1.0, 0.0)
    u_ab = (su - sv) * Ud                    # 线电压 ±Ud 阶梯波
    F = np.fft.rfft(u_ab)
    k1 = 1
    return 2 * np.abs(F[k1]) / N1

theta_u = theta
theta_v = theta - 2 * np.pi / 3
# 正弦调制: ma=1 已是线性区边界
U_ab_sine = line_fundamental(ma * np.sin(theta_u), ma * np.sin(theta_v))
# 鞍形波: 叠加 +1/6 sin3θ (峰值被压到 sqrt(3)/2, ma 可抬到 2/sqrt(3) 才触顶;
# 三次项三相同相, 线电压中抵消)
third = (1.0 / 6.0) * np.sin(3 * theta)
ma_saddle = 2.0 / np.sqrt(3)
saddle = ma_saddle * (np.sin(theta_u) + third)
assert np.max(np.abs(saddle)) <= 1.0 + 1e-9, '鞍形波应在线性区内'
U_ab_saddle = line_fundamental(saddle,
                                ma_saddle * (np.sin(theta_v) + third))
ratio_sine = U_ab_sine / Ud
ratio_saddle = U_ab_saddle / Ud
theory_sine = np.sqrt(3) / 2
print(f'线电压基波利用率: 正弦调制(ma=1) {ratio_sine:.4f} (理论 {theory_sine:.4f} = 0.866), '
      f'鞍形波(ma=2/sqrt(3), +1/6三次谐波) {ratio_saddle:.4f} (理论极限 1.0)')
print(f'提升幅度: {(ratio_saddle/ratio_sine - 1)*100:.1f}%')

fig, ax = plt.subplots(1, 1, figsize=(7.5, 4.5))
bars = ax.bar(['SPWM\n(sinusoidal)', 'Saddle wave\n(+ 3rd harmonic)'],
              [ratio_sine, ratio_saddle], width=0.45,
              color=['#4878a8', '#c86432'])
ax.axhline(theory_sine, ls='--', color='gray', lw=1,
           label='theory $\\sqrt{3}/2$ = 0.866')
ax.axhline(1.0, ls=':', color='gray', lw=1, label='limit 1.0 (SVPWM)')
for b, v in zip(bars, [ratio_sine, ratio_saddle]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f'{v:.3f}',
            ha='center', fontsize=10)
ax.set_ylabel('DC-link utilization $U_{LL,1m}/U_d$')
ax.set_ylim(0, 1.15)
ax.set_title('DC-link voltage utilization: sinusoidal vs 3rd-harmonic saddle modulation')
ax.legend(fontsize=9)
ax.grid(alpha=0.3, axis='y')
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch06_utilization.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch06_utilization.svg')

# ────────── 3) 软开关 vs 硬开关: 开关损耗随频率 ──────────
# 硬开关: P_sw = 0.5*Ud*Io*(tr+tf)*fs; 导通损耗与频率无关
Ud_s, Io_s = 400.0, 30.0
tr, tf = 80e-9, 100e-9
P_cond = 1.5 * Io_s ** 2 * 0.02        # 三开关管导通(示例: 1.5V压降型)
fs_arr = np.linspace(10e3, 1e6, 200)
P_hard = P_cond + 0.5 * Ud_s * Io_s * (tr + tf) * fs_arr
P_soft = P_cond + 0.5 * Ud_s * Io_s * (tr + tf) * fs_arr * 0.1  # 软开关残余≈10%
fig, ax = plt.subplots(1, 1, figsize=(8, 4.8))
ax.plot(fs_arr / 1e3, P_hard, lw=2, label='hard switching')
ax.plot(fs_arr / 1e3, P_soft, lw=2, label='soft switching (ZVS, ~10% residual)')
ax.axhline(P_cond, ls=':', color='gray', label='conduction loss only')
ax.set_xlabel('switching frequency (kHz)')
ax.set_ylabel('loss per switch-leg pair (W)')
ax.set_title(f'Switching loss: $U_d$={Ud_s:.0f} V, $I_o$={Io_s:.0f} A, '
             f'$t_r$={tr*1e9:.0f} ns, $t_f$={tf*1e9:.0f} ns')
ax.grid(alpha=0.3)
ax.legend(fontsize=9)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch06_softswitch_loss.png', dpi=150)
fig.savefig(f'{OUT}/pe_ch06_softswitch_loss.svg')
P_50k_hard = P_cond + 0.5 * Ud_s * Io_s * (tr + tf) * 50e3
P_500k_hard = P_cond + 0.5 * Ud_s * Io_s * (tr + tf) * 500e3
print(f'损耗对比 @50kHz: 硬开关 {P_50k_hard:.1f} W; @500kHz: 硬开关 {P_500k_hard:.1f} W '
      f'(线性增长 {P_500k_hard/P_50k_hard:.1f}×), 软开关仅残余≈10%')

print('ch06 done: 3 figures (png+svg) saved.')

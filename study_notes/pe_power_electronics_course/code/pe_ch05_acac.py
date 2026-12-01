#!/usr/bin/env python3
"""
电力电子技术 第5章：AC-AC 变换复现
Source: 哈工大/华中科大 MOOC 第5/6章大纲（公开）；公式自主推导
验证:
 1) 单相交流调压(阻性)输出有效值: 数值积分对照
    U_o = U1*sqrt(sin(2α)/(2π) + (π-α)/π)
 2) 位移/总功率因数随 α 变化（阻性负载，位移因数=1，总PF=基波畸变因数）
 3) 周波变流器输出合成: 低频正弦参考调制双桥片段拼接, 演示输出频率上限
输出: figures/pe_ch05_ac_regulator.png, figures/pe_ch05_cyclo.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / 'figures')
U1_rms = 220.0
f1 = 50.0
w1 = 2 * np.pi * f1

# ────────── 1) 交流调压有效值曲线：数值积分对照解析式 ──────────
alphas = np.linspace(0, np.pi, 61)
Uo_num, Uo_thy = [], []
for a in alphas:
    # 半个周期内 θ∈[α, π] 导通，波形关于原点奇对称 → 有效值用全周期积分
    th = np.linspace(0, np.pi, 4001)
    u = np.where(th >= a, np.sqrt(2) * U1_rms * np.sin(th), 0.0)
    # 全周期: 正半周[α,π]导通 + 负半周对称 → 2倍半周能量
    energy = np.trapz(u ** 2, th)
    energy = energy if np.isfinite(energy) else 0.0   # α=π 时积分区间退化
    Uo_num.append(np.sqrt(2 * energy / (2 * np.pi)))
    Uo_thy.append(U1_rms * np.sqrt(np.maximum(np.sin(2 * a) / (2 * np.pi) + (np.pi - a) / np.pi, 0.0)))
Uo_num, Uo_thy = np.array(Uo_num), np.array(Uo_thy)
err_rms = np.max(np.abs(Uo_num - Uo_thy))
print(f'调压有效值: 数值积分与解析式最大偏差 {err_rms:.4f} V (量程 {U1_rms:.0f} V)')

# ────────── 2) 功率因数随 α（阻性: 位移因数=1，总PF=畸变因数） ──────────
# 总PF = Uo/U1 (阻性负载，基波位移角0，THD 由波形缺角引入)
PF = Uo_thy / U1_rms

fig, axes = plt.subplots(2, 1, figsize=(7, 7), sharex=True)
ax = axes[0]
ax.plot(np.degrees(alphas), Uo_num, 'o', ms=3, label='numerical integration')
ax.plot(np.degrees(alphas), Uo_thy, '--', lw=1.5,
        label='theory $U_1\\sqrt{\\sin 2\\alpha/(2\\pi) + (\\pi-\\alpha)/\\pi}$')
ax.set_ylabel('$U_o$ (V)')
ax.set_title(f'Single-phase AC voltage controller, resistive load, $U_1$={U1_rms:.0f} V, 50 Hz')
ax.grid(alpha=0.3); ax.legend(fontsize=8)
ax = axes[1]
ax.plot(np.degrees(alphas), PF, lw=1.5, color='tab:red')
ax.set_ylabel('total power factor')
ax.set_xlabel('firing angle $\\alpha$ (°)')
ax.set_ylim(0, 1.05)
ax.grid(alpha=0.3)
ax.annotate('PF → 0 as $\\alpha$ → 180°\n(waveform becomes chopped)',
            xy=(150, 0.35), fontsize=9)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch05_ac_regulator.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch05_ac_regulator.svg')
print(f'功率因数: α=0 → {PF[0]:.3f}, α=90° → {PF[30]:.3f}, α=150° → {PF[50]:.3f}')

# ────────── 3) 周波变流器输出合成（三相6脉波双桥片段拼接演示） ──────────
# 输出低频正弦参考: uo_ref = A*sin(wo t); 正组在参考正半周工作, 负组负半周
# 输出由电网线电压片段包络逼近 —— 简化演示: 每电网半波取一次采样保持
fo = 12.5                 # 输出频率 (Hz): 50/4, 满足 ≤50/3 的整数比
A = 0.9                   # 调制幅值(相对线电压峰值)
T_span = 0.4              # 8 个输出周期中的 5 个
fs = 200e3
t = np.arange(0, T_span, 1 / fs)

# 电网三相线电压
uab = np.sqrt(2) * U1_rms * np.sqrt(3) * np.sin(w1 * t + np.pi / 6)
ubc = np.sqrt(2) * U1_rms * np.sqrt(3) * np.sin(w1 * t + np.pi / 6 - 2 * np.pi / 3)
uca = np.sqrt(2) * U1_rms * np.sqrt(3) * np.sin(w1 * t + np.pi / 6 + 2 * np.pi / 3)
line_v = np.stack([uab, ubc, uca])

# 参考波
u_ref = A * np.sqrt(2) * U1_rms * np.sin(2 * np.pi * fo * t)

# 6脉波自然换相点分段(每60°一段), 每段选最接近参考的线电压片段(近似相控调制)
seg_len = int((1 / f1 / 6) * fs)
u_out = np.zeros_like(t)
for i in range(0, len(t) - seg_len, seg_len):
    seg = t[i:i + seg_len]
    ref_mid = A * np.sqrt(2) * U1_rms * np.sin(2 * np.pi * fo * seg[len(seg) // 2])
    cands = line_v[:, i:i + seg_len]
    # 正组取能逼近正参考的最大正片段, 负组取最负片段
    if ref_mid >= 0:
        best = np.argmax(np.abs(cands.mean(axis=1) - ref_mid) * -1)
        u_out[i:i + seg_len] = cands[best]
    else:
        best = np.argmin(np.abs(cands.mean(axis=1) - ref_mid) * -1)
        u_out[i:i + seg_len] = cands[best]

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(t * 1e3, u_ref, 'k--', lw=1.2, label=f'reference {fo:.1f} Hz sine')
ax.plot(t * 1e3, u_out, lw=0.8, color='tab:blue', label='synthesized (line-voltage segments)')
ax.set_xlabel('time (ms)'); ax.set_ylabel('voltage (V)')
ax.set_title(f'Cycloconverter output synthesis: $f_o$={fo:.1f} Hz from {f1:.0f} Hz grid\n'
             f'($f_o = f_1/4$ — within the $\\leq f_1/3$ practical limit)')
ax.grid(alpha=0.3); ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch05_cyclo.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch05_cyclo.svg')

# 数值验证: 合成波基波频率与幅值
spec = np.fft.rfft(u_out)
fr = np.fft.rfftfreq(len(u_out), 1 / fs)
mag = 2 * np.abs(spec) / len(u_out)
i_fo = np.argmin(np.abs(fr - fo))
print(f'周波变流器: 合成波基波峰值 {mag[i_fo]:.1f} V vs 参考 {A * np.sqrt(2) * U1_rms:.1f} V, '
      f'基波频率 {fr[i_fo]:.2f} Hz (目标 {fo:.2f} Hz)')

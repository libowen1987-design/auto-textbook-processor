#!/usr/bin/env python3
"""
电力电子技术 第4章：DC-DC 斩波复现
Source: 哈工大/华中科大 MOOC 第4/3章大纲（公开）；公式自主推导（伏秒平衡）
验证:
 1) 四拓扑开关仿真增益: Buck D / Boost 1/(1-D) / Buck-Boost D/(1-D) / 反激 D/(N(1-D))
 2) Buck CCM/DCM 临界负载电流 IoB = (1-D)Vo/(2Lfs)
输出: figures/pe_ch04_gain_curves.png, figures/pe_ch04_ccm_dcm.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pathlib import Path
OUT = str(Path(__file__).resolve().parent.parent / 'figures')
Vin = 48.0
fs = 100e3
Ts = 1 / fs
PPC = 1200          # 每周期积分点数


def sim_buck(D, L, C, R, n_cyc=120):
    dt = Ts / PPC
    N = n_cyc * PPC
    vo = np.zeros(N); il = np.zeros(N)
    vo[0] = D * Vin; il[0] = vo[0] / R
    for k in range(N - 1):
        s = (k % PPC) < D * PPC
        vL = (Vin - vo[k]) if s else (-vo[k])
        il[k + 1] = il[k] + vL / L * dt
        vo[k + 1] = vo[k] + (il[k] - vo[k] / R) / C * dt
    return vo[-PPC:].mean()


def sim_boost(D, L, C, R, n_cyc=200):
    dt = Ts / PPC
    N = n_cyc * PPC
    vo = np.zeros(N); il = np.zeros(N)
    vo[0] = Vin / (1 - D); il[0] = vo[0] ** 2 / (Vin * R)
    for k in range(N - 1):
        s = (k % PPC) < D * PPC
        if s:
            il[k + 1] = il[k] + Vin / L * dt
            vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
        else:
            if il[k] > 0:
                il[k + 1] = il[k] + (Vin - vo[k]) / L * dt
                if il[k + 1] < 0:          # 本步内电流过零 → DCM 段
                    il[k + 1] = 0.0
                vo[k + 1] = vo[k] + (max(il[k], 0) - vo[k] / R) / C * dt
            else:
                il[k + 1] = 0.0
                vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
    return vo[-PPC:].mean()


def sim_buckboost(D, L, C, R, n_cyc=200):
    dt = Ts / PPC
    N = n_cyc * PPC
    vo = np.zeros(N); il = np.zeros(N)          # vo 为电容电压幅值(输出负压的绝对值)
    vo[0] = D / (1 - D) * Vin; il[0] = vo[0] ** 2 / (Vin * R)
    for k in range(N - 1):
        s = (k % PPC) < D * PPC
        if s:
            il[k + 1] = il[k] + Vin / L * dt
            vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
        else:
            if il[k] > 0:
                il[k + 1] = il[k] - vo[k] / L * dt
                if il[k + 1] < 0:
                    il[k + 1] = 0.0
                vo[k + 1] = vo[k] + (max(il[k], 0) - vo[k] / R) / C * dt
            else:
                vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
    return vo[-PPC:].mean()


def sim_flyback(D, Nt, Lp, C, R, n_cyc=200):
    """反激: 开关导通期原级储能, 关断期次级释放。Ls = Lp/N^2, 变比电流 i_s = N*i_p。"""
    dt = Ts / PPC
    N = n_cyc * PPC
    vo = np.zeros(N); ip = np.zeros(N)
    vo[0] = D / (Nt * (1 - D)) * Vin
    ip[0] = vo[0] ** 2 / (Vin * R) / D * (1 - D) if D > 0 else 0.0
    Ls = Lp / Nt ** 2
    for k in range(N - 1):
        s = (k % PPC) < D * PPC
        if s:
            ip[k + 1] = ip[k] + Vin / Lp * dt
            vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
        else:
            isec = ip[k] * Nt
            if isec > 0:
                disec = -vo[k] / Ls * dt
                isec_new = isec + disec
                if isec_new < 0:
                    isec_new = 0.0
                ip[k + 1] = isec_new / Nt
                vo[k + 1] = vo[k] + (max(isec, 0) - vo[k] / R) / C * dt
            else:
                ip[k + 1] = 0.0
                vo[k + 1] = vo[k] - vo[k] / (R * C) * dt
    return vo[-PPC:].mean()


# ────────── 1) 增益曲线：数值仿真 vs 伏秒平衡理论 ──────────
Ds = np.array([0.2, 0.3, 0.4, 0.5, 0.6])
L, C, R = 100e-6, 100e-6, 10.0
Nt = 2.0          # 反激匝比

res = {'Buck': [], 'Boost': [], 'Buck-Boost': [], 'Flyback': []}
for D in Ds:
    res['Buck'].append(sim_buck(D, L, C, R))
    res['Boost'].append(sim_boost(D, L, C, R))
    res['Buck-Boost'].append(sim_buckboost(D, L, C, R))
    res['Flyback'].append(sim_flyback(D, Nt, L * Nt ** 2, C, R))
res = {k: np.array(v) for k, v in res.items()}

thy = {
    'Buck': Ds * Vin,
    'Boost': Vin / (1 - Ds),
    'Buck-Boost': Ds / (1 - Ds) * Vin,
    'Flyback': Ds / (Nt * (1 - Ds)) * Vin,
}

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for ax, (name, vals) in zip(axes.flat, res.items()):
    ax.plot(Ds, thy[name], 'k--', lw=1.2, label='volt-second balance theory')
    ax.plot(Ds, vals, 'o', ms=6, label='switching simulation')
    ax.set_xlabel('duty cycle $D$')
    ax.set_ylabel('$V_o$ (V)')
    ax.set_title(f'{name} gain, $V_{{in}}$={Vin:.0f} V' + (f', N={Nt:g}' if name == 'Flyback' else ''))
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch04_gain_curves.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch04_gain_curves.svg')

print(f'{"拓扑":<12} {"D":>4} {"数值V":>9} {"理论V":>9} {"偏差%":>7}')
for name, vals in res.items():
    for D, v, th in zip(Ds, vals, thy[name]):
        print(f'{name:<12} {D:>4.2f} {v:>9.2f} {th:>9.2f} {abs(v - th) / th * 100:>7.2f}')

# ────────── 2) Buck CCM/DCM 临界负载验证 ──────────
D = 0.5
Vo = D * Vin
IoB = (1 - D) * Vo / (2 * L * fs)         # 临界输出电流（理论）
R_crit = Vo / IoB                          # 对应临界负载电阻

def buck_boundary_check(R_load):
    """返回电感电流谷值（最后一周期）"""
    dt = Ts / PPC
    N = 300 * PPC
    vo = np.zeros(N); il = np.zeros(N)
    vo[0] = Vo; il[0] = Vo / R_load
    for k in range(N - 1):
        s = (k % PPC) < D * PPC
        vL = (Vin - vo[k]) if s else (-vo[k])
        il[k + 1] = max(il[k] + vL / L * dt, 0.0)
        vo[k + 1] = vo[k] + (il[k] - vo[k] / R_load) / C * dt
    return il[-PPC:].min()

Rs = np.linspace(R_crit * 0.5, R_crit * 2.0, 7)
valleys = np.array([buck_boundary_check(r) for r in Rs])

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(Rs, valleys, 'o-', ms=6)
ax.axvline(R_crit, color='r', ls='--', lw=1.2,
           label=f'$R_{{crit}}$ = {R_crit:.1f} Ω (theory, $I_{{oB}}$={IoB * 1e3:.2f} mA)')
ax.axhline(0, color='k', lw=0.8)
ax.set_xlabel('load resistance (Ω)')
ax.set_ylabel('inductor current valley (A)')
ax.set_title('Buck CCM/DCM boundary: valley current vs load\n(valley→0 marks DCM onset)')
ax.grid(alpha=0.3); ax.legend()
fig.tight_layout()
fig.savefig(f'{OUT}/pe_ch04_ccm_dcm.png', dpi=130)
fig.savefig(f'{OUT}/pe_ch04_ccm_dcm.svg')
print(f'\n临界负载验证: 理论 R_crit = {R_crit:.1f} Ω, IoB = {IoB * 1e3:.2f} mA')
print('  谷值电流:', [f'{v * 1e3:.1f}mA' for v in valleys])

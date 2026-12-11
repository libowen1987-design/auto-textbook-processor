#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EM 精读轨道第 8 轮（电磁学总第 16 轮）：Paul《Introduction to EMC》2nd ed. ch9 Crosstalk 串扰
底本: study_notes/paul_emc/notes/paul_ch9_Crosstalk.md (15333 B)

断言 7 组：
  [1] 传播速度 (§9.2.3): v = c/sqrt(eps_r), eps_r=4.7 → 1.38e8 m/s = 5.45 in/ns
  [2] 三线排线参数 (§9.4.2, (9.28)-(9.30)): Neumann 四线对求和自推 + 邻近效应 5:1 阈值量化
  [3] 地平面上方双线 (§9.4.2, (9.31)/(9.35)): 镜像法 Neumann 恒等式
  [4] 主导判据 (§9.5.5, 勘误①): 由 (9.66a) 推 容性/感性比 = R_FE*R_L/Z_C^2,
      底本电感主导一式方向印反（与自身文字矛盾），数值证明
  [5] 齐次介质远端抵消判决 (§9.9 工程直觉 + (9.66b)):
      弱耦合 → FEXT 严格抵消 + L_m/C_m = Z_C^2；紧排线 (k=0.33) 集总模型残差 ~11%
  [6] 时域导数模型 (§9.6): peak = M*V_PP/t_r；CI 基底低频主导（交越频率）；
      有效性判据对应关系 λ/6 ↔ ωT_D = π/3 vs t_r ≥ 10·T_D
  [7] 屏蔽体内双线 (9.36): 中心极限 → 同轴公式 + 单调性
"""
import numpy as np

MU0  = 4*np.pi*1e-7
C0   = 299792458.0
EPS0 = 1/(MU0*C0**2)
ETA0 = MU0*C0
IN_PER_M = 1/0.0254

print("="*72)
print("Paul ch9 Crosstalk 数值验证（EM 精读第 8 轮 / 电磁学总第 16 轮）")
print("="*72)

# ----------------------------------------------------------------------
# [1] §9.2.3 传播速度: v = c0/sqrt(eps_r); eps_r = 4.7
#     底本: 1.38e8 m/s = 5.45 in/ns
# ----------------------------------------------------------------------
eps_r = 4.7
v_exact = C0/np.sqrt(eps_r)
v_book  = 3e8/np.sqrt(eps_r)          # 底本采用 c=3e8 约定
vinns   = v_book*IN_PER_M*1e-9
assert abs(v_book/1.38e8 - 1) < 0.005, "v 数值"
assert abs(vinns/5.45 - 1) < 0.005, "in/ns 数值"
print(f"[1] v(eps_r=4.7): 底本口径(c=3e8) {v_book:.4e} m/s = {vinns:.3f} in/ns ✓ "
      f"(精确 c 口径 {v_exact:.4e} m/s = {v_exact*IN_PER_M*1e-9:.3f} in/ns)")

# ----------------------------------------------------------------------
# [2] 三线排线（中间参考）: l_G = (mu0/pi)ln(d/r_w);  l_m = (mu0/2pi)ln(d/(2r_w))
#     自推（Neumann, 4 线对）: l_m = (mu0/2pi)[-ln(2d)+ln(d)+ln(d)-ln(r_w)]
#     邻近效应: 宽间距式 vs 精确 arcosh(d/(2r_w))
# ----------------------------------------------------------------------
d_rw = np.array([3.0, 5.0, 10.0, 20.0])
lG_ws  = (MU0/np.pi)*np.log(d_rw)              # 宽间距 (9.28)
lG_ex  = (MU0/np.pi)*np.arccosh(d_rw/2)        # 精确双圆线回路
err    = lG_ws/lG_ex - 1
err_at_5 = float((MU0/np.pi*np.log(5.0))/((MU0/np.pi)*np.arccosh(2.5)) - 1)
assert abs(err_at_5 - 0.0272) < 5e-4, "5:1 阈值误差量化"
assert np.all(np.diff(err) < 0), "间距越大误差越小"
# Neumann 自推恒等式（符号约定: 同号电流对 +, 异号 -; 公共参考线自项截到 r_w）
def lm_neumann(d, r_w):
    return MU0/(2*np.pi)*( -np.log(2*d) + np.log(d) + np.log(d) - np.log(r_w) )
d_test, rw_test = 1.27e-3, 1.6e-4
lm_push = lm_neumann(d_test, rw_test)
lm_book = MU0/(2*np.pi)*np.log(d_test/(2*rw_test))
assert abs(lm_push/lm_book - 1) < 1e-12, "排线 l_m Neumann 自推恒等"
print(f"[2] 排线 l_m Neumann 自推 == (9.30) ✓; 邻近效应: 宽间距式在 d/r_w=5 偏高 "
      f"{err_at_5*100:.2f}%（d/r_w=3 时 {float(lG_ws[0]/lG_ex[0]-1)*100:.1f}%）→ 5:1 阈值合理")

# ----------------------------------------------------------------------
# [3] 地平面上方双线: l_G = (mu0/2pi)ln(2h/r_w) (镜像);
#     l_m = (mu0/4pi)ln(1+4h_G h_R/s^2) == (mu0/4pi)ln[(s^2+(hG+hR)^2)/(s^2+(hG-hR)^2)]
# ----------------------------------------------------------------------
hG, hR, s = 5e-3, 5e-3, 50e-3
lm_img  = MU0/(4*np.pi)*np.log((s**2+(hG+hR)**2)/(s**2+(hG-hR)**2))
lm_book = MU0/(4*np.pi)*np.log(1 + 4*hG*hR/s**2)
assert abs(lm_img/lm_book - 1) < 1e-12, "镜像法恒等"
lG_gp = MU0/(2*np.pi)*np.log(2*hG/4e-4)   # r_w = 0.4 mm
assert lG_gp > 0
print(f"[3] 地平面双线: 镜像法 Neumann ≡ (9.35) ✓; l_G(9.31) = {lG_gp*1e6:.3f} µH/m")

# ----------------------------------------------------------------------
# [4] 主导判据（勘误①）: 由 (9.66a) 两项之比
#     |V_NE^CAP / V_NE^IND| = R_FE*R_L/(L_m/C_m) = R_FE*R_L/Z_C^2   （齐次、弱耦合）
#     底本电感主导一式印成 "Z_C^2 ≪ R_NE*R_FE"（方向反，与其文字"低阻端接"矛盾）
# ----------------------------------------------------------------------
# 双线+地平面, 空气介质, 弱耦合: Z_C = l_G*c0 (l_G*c_G = mu0*eps0)
ZC = lG_gp*C0
ratio_low  = 50.0*50.0/ZC**2          # 容性/感性 @ 50 Ω 端接
ratio_high = 1e3*1e3/ZC**2            # @ 1 kΩ 端接
assert ratio_low < 0.1, "低阻 → 感性主导"
assert ratio_high > 10, "高阻 → 容性主导"
# 底本不等式方向检查: 若按底本 "Z_C^2 ≪ R_NE*R_FE" 判感性主导, 则 50Ω 情形被误判
book_ineq_50 = ZC**2 < 50*50          # 底本判据 @50Ω → False（判为非感性）
assert not book_ineq_50, "底本判据把 50Ω 感性主导情形判错"
print(f"[4] Z_C = {ZC:.1f} Ω; 容/感比: 50Ω 端接 {ratio_low:.3f}（感性 {1/ratio_low:.1f}× 主导）, "
      f"1kΩ 端接 {ratio_high:.1f}（容性主导）")
print(f"    勘误①: 底本电感主导条件印作 'Z_C²≪R_NE·R_FE'（方向反）; 按此式 50Ω 低阻情形被误判 ✗ "
      f"→ 应为 R_NE·R_FE ≪ Z_C²")

# ----------------------------------------------------------------------
# [5] 齐次介质 + 全匹配 → 远端串扰抵消判决
#     (9.66b) 匹配时: V_FE/(jw*V_S) = -L_m/(4Z_C) + Z_C*C_m/4 = 0 ⟺ L_m/C_m = Z_C^2
#     弱耦合(地平面, k≈0.006) 严格成立; 紧排线(k≈0.33) 集总模型残差
# ----------------------------------------------------------------------
def homogeneous_params(lG, lm):
    L = np.array([[lG, lm],[lm, lG]])
    C = MU0*EPS0*np.linalg.inv(L)      # (9.10): C = (1/v^2) L^-1
    cG = C[0,0] - (-C[0,1]); cm = -C[0,1]
    return cm, cG

# (a) 弱耦合: 地平面双线
cm_gp, cG_gp = homogeneous_params(lG_gp, lm_book)
# 电路特性阻抗（受扰线浮空时 G 回路电容）
cG_eff = (cG_gp**2 + 2*cG_gp*cm_gp)/(cG_gp + cm_gp)
ZC_c   = np.sqrt(lG_gp/cG_eff)
res    = lm_book/cm_gp/ZC_c**2 - 1
assert abs(res) < 1e-2, "弱耦合 L_m/C_m = Z_C^2"
# FEXT 抵消（匹配端接）
fe_ind = -lm_book/(4*ZC_c)
fe_cap = ZC_c*cm_gp/4
assert abs(fe_ind + fe_cap) < 1e-2*abs(fe_ind), "弱耦合 FEXT 抵消"
print(f"[5a] 弱耦合 (k={lm_book/lG_gp:.4f}): L_m/C_m / Z_C² = {1+res:.6f} → FEXT 抵消 ✓")
# (b) 紧排线: d/r_w = 7.94
lG_rib = (MU0/np.pi)*np.log(d_test/rw_test)
lm_rib = MU0/(2*np.pi)*np.log(d_test/(2*rw_test))
cm_rib, cG_rib = homogeneous_params(lG_rib, lm_rib)
cG_eff_r = (cG_rib**2 + 2*cG_rib*cm_rib)/(cG_rib + cm_rib)
ZC_r     = np.sqrt(lG_rib/cG_eff_r)
res_r    = lm_rib/cm_rib/ZC_r**2 - 1
fe_resid = abs(-lm_rib/(4*ZC_r) + ZC_r*cm_rib/4)/abs(lm_rib/(4*ZC_r))
assert abs(fe_resid - (-res_r)/(1+res_r)) < 1e-10, "残差 = k²/(1−k²), 与 L_m/C_m 偏离一致"
print(f"[5b] 紧排线 (k={lm_rib/lG_rib:.3f}): L_m/C_m 偏离 Z_C² {res_r*100:.1f}% → "
      f"集总式 (9.66) FEXT 残差 {fe_resid*100:.1f}%（抵消结论属分布参数精确解/弱耦合极限）")

# ----------------------------------------------------------------------
# [6] 时域导数模型 (§9.6)
#     peak = M_NE * V_PP/t_r;  CI 基底交越频率;  判据对应
# ----------------------------------------------------------------------
LL = 0.1                     # 线长 0.1 m
RS = RL = ZC_c               # 源端/负载匹配
RNE = RFE = ZC_c
Lm_tot = lm_book*LL; Cm_tot = cm_gp*LL
M_NE = (RNE/(RNE+RFE))*Lm_tot/(RS+RL) + (RNE*RFE/(RNE+RFE))*Cm_tot*RL/(RS+RL)
VPP, tr = 5.0, 10e-9
peak = M_NE*VPP/tr
assert peak > 0
# 公共阻抗: r_0 = 0.1 Ω/m（细参考线）→ R_0 = 0.01 Ω
R0 = 0.1*LL
M_CI = (RNE/(RNE+RFE))*R0/(RS+RL)
f_cross = M_CI/(2*np.pi*M_NE)
v_air = C0; TD = LL/v_air
wT_D_knee = 2*np.pi*(v_air/(6*LL))*TD     # λ/6 处的 ωT_D
assert abs(wT_D_knee - np.pi/3) < 1e-12
# tr ≥ 10·T_D 判据
assert tr >= 10*TD*0.99, "本例满足电短判据"
print(f"[6] M_NE = {M_NE:.3e} s → peak = M·Vpp/tr = {peak*1e3:.3f} mV (Vpp=5V, tr=10ns)")
print(f"    CI 基底 (R_0={R0*1e3:.0f} mΩ): f_cross = {f_cross/1e3:.1f} kHz 以下公共阻抗主导")
print(f"    判据对应: λ/6 ↔ ωT_D = π/3 = {np.pi/3:.3f}; 本例 tr/T_D = {tr/TD:.1f} ≥ 10 ✓")

# ----------------------------------------------------------------------
# [7] 屏蔽体内双线 (9.36): l_G = (mu0/2pi)ln[(r_SH^2-d_G^2)/(r_SH*r_wG)]
#     d_G → 0 极限 == 同轴公式 (mu0/2pi)ln(r_SH/r_wG);  对 d_G 单调增
# ----------------------------------------------------------------------
r_SH, rwG = 5e-3, 4e-4
def lG_shield(d_G):
    return MU0/(2*np.pi)*np.log((r_SH**2 - d_G**2)/(r_SH*rwG))
lG_coax = MU0/(2*np.pi)*np.log(r_SH/rwG)
assert abs(lG_shield(1e-9)/lG_coax - 1) < 1e-3, "中心极限 = 同轴公式"
dg = np.linspace(0.5e-3, 4.5e-3, 50)
assert np.all(np.diff(lG_shield(dg)) < 0), "单调性: 靠近屏蔽体回路面积减小, l_G 递减"
print(f"[7] (9.36) 中心极限 → 同轴 (mu0/2pi)ln(r_SH/r_w) = {lG_coax*1e6:.3f} µH/m ✓; "
      f"随偏心（靠近屏蔽体）单调减 ✓（回路面积收缩）")

# ----------------------------------------------------------------------
# 配图
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["axes.unicode_minus"] = False
# 中文字体尽力而为
for f in ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "SimHei", "DejaVu Sans"]:
    plt.rcParams["font.sans-serif"] = [f]
    break

FFIG = "../figures"
import os; os.makedirs(FFIG, exist_ok=True)

# 图 1: NE 串扰频响 +20dB/dec + 主导切换 + λ/6 拐点
Lline = 0.1
freq = np.logspace(6, 9, 600)
w = 2*np.pi*freq
def VNE_over_VS(RNE_, RFE_, RS_, RL_, ZC_=ZC_c, Lm=Lm_tot, Cm=Cm_tot):
    IG = 1/(RS_+RL_); VG = RL_/(RS_+RL_)
    ind = (RNE_/(RNE_+RFE_))*1j*w*Lm*IG
    cap = (RNE_*RFE_/(RNE_+RFE_))*1j*w*Cm*VG
    return ind, cap
ind50, cap50 = VNE_over_VS(50, 50, 50, 50)
ind1k, cap1k = VNE_over_VS(1e3, 1e3, 1e3, 1e3)
f_knee = C0/(6*Lline)
fig, ax = plt.subplots(figsize=(8, 5))
ax.loglog(freq, np.abs(ind50+cap50), color="#C6000B", lw=2, label="NE (50 Ω 端接) — 感性主导")
ax.loglog(freq, np.abs(ind1k+cap1k), color="#2B579A", lw=2, label="NE (1 kΩ 端接) — 容性主导")
ax.loglog(freq, np.abs(ind50), color="#C6000B", ls="--", lw=1)
ax.loglog(freq, np.abs(cap50), color="#C6000B", ls=":", lw=1)
# +20dB/dec 参考线
f0 = 1e6; y0 = np.abs(ind50+cap50)[0]
ax.loglog(freq, y0*freq/f0, color="#888888", ls="-.", lw=1, label="+20 dB/dec 参考")
ax.axvline(f_knee, color="#444444", ls="--", lw=1)
ax.text(f_knee*1.1, y0*3, f"L = λ/6 → {f_knee/1e6:.0f} MHz\n(其上出现谐振)", fontsize=9)
ax.annotate("勘误①: 底本将感性主导条件印反", xy=(3e6, np.abs(ind50+cap50)[10]*1.2),
            fontsize=9, color="#C6000B")
ax.set_xlabel("频率 (Hz)"); ax.set_ylabel("|V_NE / V_S|")
ax.set_title("近端串扰频响: 低阻感性主导 / 高阻容性主导 (Paul ch9, (9.66a))")
ax.legend(fontsize=9); ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
for ext in ["svg", "png"]:
    fig.savefig(f"{FFIG}/em_paul_ch09_dominance.{ext}", dpi=150)
plt.close(fig)

# 图 2: FEXT 抵消判决 — 弱耦合齐次(抵消) vs 紧排线(残差) vs 非齐次(不抵消)
def FE_over_VS(RNE_, RFE_, RS_, RL_, ZC_, Lm, Cm):
    IG = 1/(RS_+RL_); VG = RL_/(RS_+RL_)
    return -(RFE_/(RNE_+RFE_))*1j*w*Lm*IG + (RNE_*RFE_/(RNE_+RFE_))*1j*w*Cm*VG
fe_weak  = FE_over_VS(ZC_c, ZC_c, ZC_c, ZC_c, ZC_c, Lm_tot, Cm_tot)
fe_rib   = FE_over_VS(ZC_r, ZC_r, ZC_r, ZC_r, ZC_r, lm_rib*Lline, cm_rib*Lline)
# 非齐次: C 乘 eps_eff=2.5（微带类）, L 不变
fe_inhom = FE_over_VS(ZC_c, ZC_c, ZC_c, ZC_c, ZC_c, Lm_tot, Cm_tot*2.5)
fig, ax = plt.subplots(figsize=(8, 5))
ax.loglog(freq, np.abs(fe_weak),  color="#2E7D32", lw=2,
          label="齐次+弱耦合 (k=0.006): 抵消至数值底")
ax.loglog(freq, np.abs(fe_rib),   color="#E65100", lw=2,
          label=f"齐次+紧排线 (k=0.33): 残差 {fe_resid*100:.0f}%")
ax.loglog(freq, np.abs(fe_inhom), color="#6A1B9A", lw=2,
          label="非齐次 (ε_eff=2.5): 不抵消")
ax.loglog(freq, np.abs(ind50)*0+np.abs(fe_rib)[0]*freq/f0, color="#888888", ls="-.", lw=1,
          label="+20 dB/dec")
ax.set_xlabel("频率 (Hz)"); ax.set_ylabel("|V_FE / V_S|")
ax.set_title("远端串扰: 齐次介质抵消判决 (Paul ch9, (9.66b))")
ax.legend(fontsize=9); ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
for ext in ["svg", "png"]:
    fig.savefig(f"{FFIG}/em_paul_ch09_fext.{ext}", dpi=150)
plt.close(fig)

# 图 3: 时域 — 梯形波 + 导数尖峰 + CI 基底
T = 100e-9; t = np.linspace(0, 3*T, 3000)
def trap(tt):
    ph = np.mod(tt, T); vr = VPP*np.clip(ph/tr, 0, 1)*np.clip((0.5*T-ph)/tr+1, 0, 1)
    return vr
vs = trap(t)
dvdt = np.gradient(vs, t)
R0v = 0.1*Lline
M_CIv = (RNE/(RNE+RFE))*R0v/(RS+RL)
vne = M_NE*dvdt + M_CIv*vs
fig, axes = plt.subplots(2, 1, figsize=(8, 6.5), sharex=True)
axes[0].plot(t*1e9, vs, color="#2B579A", lw=1.6)
axes[0].set_ylabel("V_S (V)")
axes[0].annotate(f"tr = 10 ns, T_D = {TD*1e9:.2f} ns\ntr ≥ 10·T_D ✓ 电短",
                 xy=(0.52, 0.3), fontsize=9)
axes[0].set_title("串扰 = 源电压的导数 (Paul ch9, (9.80))")
axes[1].plot(t*1e9, vne*1e3, color="#C6000B", lw=1.6)
axes[1].axhline(peak*1e3, color="#888888", ls="--", lw=1)
axes[1].axhline(M_CIv*VPP*1e3, color="#E65100", ls=":", lw=1)
axes[1].text(T*1.1e9, peak*1e3*1.05, f"peak = M·Vpp/tr = {peak*1e3:.2f} mV", fontsize=9)
axes[1].text(T*1.1e9, M_CIv*VPP*1e3*1.3, f"CI 基底 {M_CIv*VPP*1e3:.3f} mV\n(f < {f_cross/1e3:.0f} kHz 主导)",
             fontsize=9, color="#E65100")
axes[1].set_xlabel("时间 (ns)"); axes[1].set_ylabel("V_NE (mV)")
axes[1].grid(alpha=0.3)
fig.tight_layout()
for ext in ["svg", "png"]:
    fig.savefig(f"{FFIG}/em_paul_ch09_timedomain.{ext}", dpi=150)
plt.close(fig)

print("="*72)
print("全部 7 组断言通过, 3 张图已生成于 ../figures/")

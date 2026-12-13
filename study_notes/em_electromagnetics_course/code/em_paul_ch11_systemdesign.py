"""
EM 精读第 10 轮 · Paul EMC ch11 System Design for EMC —— 数值验证与判决
底本: study_notes/paul_emc/paul_ch11_System_Design.md（仓库精洗版，Paul 2nd ed. ch11, pp.777-1013）
运行: python em_paul_ch11_systemdesign.py   （exit 0 = 全部断言通过；图输出到 ../figures/）

底本勘误（均有数值证据）：
  ① §11.3 过孔电感式系数印成 1.3 nH/mm，应为 μ0/2π ≈ 0.2 nH/mm（=IPC/Hall 5.08 nH/inch 折算）；
     印刷式代例（h=1.6mm, d=0.3mm）得 8.45 nH，与同页例 ≈1.2 nH 差 7×——例值反而正确。
  ② §11.4 L 型滤波器插入损耗式第二项印成 R_L/Z_b，应为 R_L/Z_c（严格电路推导，R_S=R_L 闭式）；
     印刷式在 100 kHz 偏高 26.6 dB、1 MHz 反而偏低 11.9 dB，两端皆错。
  ③ §11.8 「Maximum stub length < t_r/10」量纲错置（长度 < 时间），应为 stub 时延 < t_r/10，
     即长度上限 v_p·t_r/10（FR-4 上 1 ns 边沿 ≈ 15–17 mm）。
口径注记（非勘误）：微带例缺铜厚参数（反推 t≈56 µm）；去耦表频段上限较 SRF 口径高约 6×；
  ESD 式分母 330 Ω 实为 IEC 61000-4-2 放电电阻而非「arc+body」；机箱 SE 表是缝隙受限系统值。
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MU0 = 4*np.pi*1e-7
C0 = 299792458.0
FIG = "../figures/"
os.makedirs(FIG, exist_ok=True)

# ---------- 基础模型 ----------
def Z0_micro(h, w, t, er=4.5):
    """IPC-2141 微带特性阻抗（h, w, t 同单位）"""
    return 87/np.sqrt(er+1.41)*np.log(5.98*h/(0.8*w+t))

def L_via(h_mm, d_mm, k=0.2):
    """过孔/直导线部分电感：k nH/mm · h · [ln(4h/d)+1]；正确系数 k=μ0/2π=0.2"""
    return k*h_mm*(np.log(4*h_mm/d_mm)+1)

def srf_hz(C, L):
    return 1/(2*np.pi*np.sqrt(C*L))

def IL_exact(Zb, Zc, RS, RL):
    """L 型滤波器（串臂 Zb、负载侧并臂 Zc）插入损耗：严格电路解"""
    Zp = RL*Zc/(RL+Zc)
    VL0 = RL/(RS+RL)
    VL1 = Zp/(RS+Zb+Zp)
    return np.abs(VL0/VL1)

def IL_closed(Zb, Zc, R):
    """R_S=R_L=R 闭式：1 + (R(R+Zb)+Zb·Zc)/(Zc·2R) = 1 + (Zb/R + R/Zc + Zb/Zc)/2"""
    return np.abs(1 + 0.5*(Zb/R + R/Zc + Zb/Zc))

def IL_printed(Zb, Zc, RS, RL):
    """底本印刷式（含勘误②：R_L/Z_b）"""
    return np.abs(1 + 0.5*(Zb/RS + RL/Zb + Zb/Zc))

# ---------- [1] 微带例复算（IPC-2141） ----------
z_1oz = Z0_micro(0.2, 0.3, 0.035)
assert abs(z_1oz - 52.6) < 0.15, f"1oz 铜例应为 52.6 Ω, 得 {z_1oz:.1f}"
# 反推底本「≈50 Ω」所需铜厚
lo, hi = 1e-4, 0.5
for _ in range(80):
    mid = 0.5*(lo+hi)
    if Z0_micro(0.2, 0.3, mid) > 50: lo = mid
    else: hi = mid
t50 = 0.5*(lo+hi)
assert 0.050 < t50 < 0.062, f"反推铜厚应≈56 µm, 得 {t50*1000:.1f}"
print(f"[1] 微带例：1oz 铜 52.6 Ω；底本 ≈50 Ω 隐含 t = {t50*1000:.1f} µm ≈ 1.6 oz（例缺铜厚参数）")

# ---------- [2] 勘误①：过孔电感系数 ----------
h, d = 1.6, 0.3
L_p = L_via(h, d, k=1.3)          # 印刷式
L_c = L_via(h, d, k=0.2)          # 正确系数
assert L_p > 8.0 and abs(L_p/1.2 - 7.0) < 0.3, f"印刷式与例值矛盾应≈7×, 得 {L_p:.2f} nH"
assert abs(L_c - 1.2)/1.2 < 0.10, f"正确系数应复现例值 1.2 nH, 得 {L_c:.2f}"
assert abs(MU0/(2*np.pi)*1e6 - 0.2) < 1e-4, "μ0/2π 应为 0.2 nH/mm"
assert abs(5.08/25.4 - 0.2) < 1e-4, "IPC/Hall 5.08 nH/inch 折算应为 0.2 nH/mm"
print(f"[2] 勘误①成立：印刷式 8.45 nH ≠ 例 1.2 nH（7.0×）；k=μ0/2π=0.2 → {L_c:.2f} nH ✓")

# ---------- [3] 去耦电容 SRF 与表 11.3 口径 ----------
f01 = srf_hz(100e-9, 1e-9); f10n = srf_hz(10e-9, 1e-9); f1n = srf_hz(1e-9, 0.5e-9)
assert abs(f01/15.9e6 - 1) < 0.02, "0.1µF+1nH SRF 应为 15.9 MHz"
assert abs(f10n/50.3e6 - 1) < 0.02, "10nF+1nH SRF 应为 50.3 MHz"
assert abs(f1n/225e6 - 1) < 0.02, "1nF+0.5nH SRF 应为 225 MHz"
print(f"[3] SRF：0.1µF {f01/1e6:.1f} MHz（表给用到 100 MHz，口径高出 {100e6/f01:.1f}×）/ 10nF {f10n/1e6:.1f} / 1nF {f1n/1e6:.0f} MHz")

# ---------- [4] 勘误②：L 型滤波器插入损耗 ----------
RS = RL = 50.0; Lb, Cf = 1e-6, 100e-9
fs = np.logspace(4, 8, 401)
Zb = 1j*2*np.pi*fs*Lb; Zc = 1/(1j*2*np.pi*fs*Cf)
IL_e = IL_exact(Zb, Zc, RS, RL)
IL_f = IL_closed(Zb, Zc, 50.0)
assert np.max(np.abs(IL_f/IL_e - 1)) < 1e-9, "闭式应≡严格解"
IL_p = IL_printed(Zb, Zc, RS, RL)
i100k = np.argmin(np.abs(fs-1e5)); i1M = np.argmin(np.abs(fs-1e6))
gap_lo = 20*np.log10(IL_p[i100k]/IL_e[i100k])
gap_mid = 20*np.log10(IL_p[i1M]/IL_e[i1M])
assert gap_lo > 20, f"低频端印刷式应偏高 >20 dB, 得 {gap_lo:.1f}"
assert gap_mid < -5, f"1 MHz 处印刷式应偏低, 得 {gap_mid:.1f}"
print(f"[4] 勘误②成立：印刷式 100 kHz 偏高 {gap_lo:.1f} dB、1 MHz 偏低 {-gap_mid:.1f} dB；修正式≡严格解（R_S=R_L）")

# ---------- [5] 拓扑衰减斜率 ----------
f1, f2 = 2e6, 20e6
IL_c1 = IL_exact(0, 1/(1j*2*np.pi*f1*Cf), RS, RL); IL_c2 = IL_exact(0, 1/(1j*2*np.pi*f2*Cf), RS, RL)
slope1 = 20*np.log10(IL_c2/IL_c1)/np.log10(f2/f1)
# 二阶渐近要在 |Zb|≫R_S 之后（转折 8 MHz），取 20→200 MHz
fA, fB = 20e6, 200e6
IL_p1 = IL_exact(1j*2*np.pi*fA*Lb, 1/(1j*2*np.pi*fA*Cf), RS, RL)
IL_p2 = IL_exact(1j*2*np.pi*fB*Lb, 1/(1j*2*np.pi*fB*Cf), RS, RL)
slope2 = 20*np.log10(IL_p2/IL_p1)/np.log10(fB/fA)
IL_m1 = IL_exact(1j*2*np.pi*f1*Lb, 1/(1j*2*np.pi*f1*Cf), RS, RL)
IL_m2 = IL_exact(1j*2*np.pi*f2*Lb, 1/(1j*2*np.pi*f2*Cf), RS, RL)
slope_mix = 20*np.log10(IL_m2/IL_m1)/np.log10(f2/f1)
assert abs(slope1 - 20) < 1, f"C 型 IL 应为 +20 dB/dec, 得 {slope1:.1f}"
assert abs(slope2 - 40) < 1, f"L 型深高频应为 +40 dB/dec, 得 {slope2:.1f}"
assert 25 < slope_mix < 33, f"2-20 MHz 混合区斜率应≈28（一阶→二阶过渡）, 得 {slope_mix:.1f}"
print(f"[5] 斜率：一阶 {slope1:.1f}、二阶深高频 {slope2:.1f} dB/dec（表给 −20/−40 ✓）；2-20 MHz 混合过渡区 {slope_mix:.1f} dB/dec（源阻分流项所致）")

# ---------- [6] ESD 与线缆 ----------
I_esd = 8000/330
assert abs(I_esd - 24.2) < 0.1, "8kV/330Ω 应为 24.2 A"
L_pig = 0.2*10.0*(np.log(4*10.0/0.5)+1)   # 1 cm, φ0.5 mm
assert abs(L_pig - 10.8) < 0.5, "1 cm pigtail 应≈10.8 nH"
bw_ratio = (1/(np.pi*1e-9))/(1/(np.pi*10e-9))
assert abs(bw_ratio - 10) < 1e-6, "边沿快 10× 带宽应 ×10"
assert abs(20*np.log10(10) - 20) < 1e-9, "中频包络抬升应 20 dB"
print(f"[6] ESD：8 kV/330 Ω = {I_esd:.1f} A ✓（330 Ω 为 IEC 61000-4-2 放电电阻；Lv4 首峰规范 30 A）；pigtail {L_pig:.1f} nH ✓；tr×0.1 → BW×10、发射 +20 dB ✓")

# ---------- [7] 布线规则量纲与地环 ----------
epseff = 3.2
vp = C0/np.sqrt(epseff)
stub_max = vp*1e-9/10
assert 0.014 < stub_max < 0.018, f"FR-4 stub 上限（tr=1 ns）应 15–17 mm, 得 {stub_max*1000:.1f}"
lam20 = C0/100e6/20
assert abs(lam20 - 0.15) < 0.001, "λ/20@100 MHz 应为 0.15 m"
V_loop = MU0*0.01*(2*np.pi*1e6)*1.0   # A=100 cm², Ĥ=1 A/m @1 MHz → V̂=μ0·A·ω·Ĥ
assert abs(V_loop - 0.0790) < 0.001, f"地环感应电压应≈79 mV, 得 {V_loop*1000:.1f} mV"
print(f"[7] 勘误③量纲：stub 长度上限 = v_p·tr/10 = {stub_max*1000:.1f} mm（底本「长度<时间」量纲错置）；返回过孔 λ/20@100 MHz = {lam20*100:.1f} cm ✓；地环 V=μ0·A·dH/dt 量纲闭合（{V_loop*1000:.0f} mV @100cm²/1MHz/1A·m⁻¹）")

# ---------- 图 1：过孔电感判决 ----------
hs = np.linspace(0.2, 4.0, 200)
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.plot(hs, L_via(hs, 0.3, k=1.3), "-",  color="#b71c1c", lw=2, label="printed k=1.3 nH/mm (erratum)")
ax.plot(hs, L_via(hs, 0.3, k=0.2), "-",  color="#1565c0", lw=2, label="correct k=μ0/2π=0.2 nH/mm")
ax.plot(hs, 1.0*hs, "--", color="#616161", lw=1.5, label="rule of thumb ≈1 nH/mm")
ax.plot([1.6], [1.2], "o", color="#00695c", ms=9)
ax.annotate("base-text example\n(1.6 mm → 1.2 nH)", xy=(1.6, 1.2), xytext=(2.2, 3.2),
            fontsize=10, color="#00695c",
            arrowprops=dict(arrowstyle="->", color="#00695c"))
ax.annotate("printed formula gives\n8.45 nH here (7× off)", xy=(1.6, 8.45), xytext=(2.2, 12),
            fontsize=10, color="#b71c1c",
            arrowprops=dict(arrowstyle="->", color="#b71c1c"))
ax.set_xlabel("via height h (mm)"); ax.set_ylabel("inductance (nH)")
ax.set_title("Via inductance verdict: k must be μ0/2π ≈ 0.2 nH/mm, not 1.3 (d = 0.3 mm)")
ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(FIG + f"em_paul_ch11_via_inductance.{ext}", dpi=150)
plt.close(fig)

# ---------- 图 2：去耦电容阻抗与频段口径 ----------
f = np.logspace(4, 10, 601)
fig, ax = plt.subplots(figsize=(9, 5.5))
caps = [(100e-9, 1e-9, "0.1 µF (ESL 1 nH)"), (10e-9, 1e-9, "10 nF (ESL 1 nH)"), (1e-9, 0.5e-9, "1 nF (ESL 0.5 nH)")]
colors = ["#1565c0", "#2e7d32", "#ef6c00"]
for (C, L, lab), ccol in zip(caps, colors):
    Zcap = 1/(1j*2*np.pi*f*C) + 1j*2*np.pi*f*L
    ax.plot(f/1e6, np.abs(Zcap), "-", color=ccol, lw=2, label=lab)
    f0 = srf_hz(C, L)
    ax.axvline(f0/1e6, color=ccol, ls=":", lw=1)
    ax.annotate(f"SRF {f0/1e6:.0f} MHz", xy=(f0/1e6, 0.35), fontsize=8.5, color=ccol, rotation=90, va="bottom")
ax.axvspan(1, 100, color="#9e9e9e", alpha=0.12)
ax.annotate("base-text band for 0.01–0.1 µF: 1–100 MHz\n(≈6× above 0.1 µF SRF)", xy=(12, 2.2), fontsize=9, color="#424242")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("|Z| (Ω)")
ax.set_title("Decoupling caps: SRF sets the useful ceiling (incl. via/mount ESL)")
ax.legend(); ax.grid(alpha=0.3, which="both")
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(FIG + f"em_paul_ch11_decoupling.{ext}", dpi=150)
plt.close(fig)

# ---------- 图 3：L 型滤波器插入损耗三式对照 ----------
fig, ax = plt.subplots(figsize=(9, 5.5))
ILdB_e = 20*np.log10(IL_exact(Zb, Zc, RS, RL))
ILdB_p = 20*np.log10(IL_printed(Zb, Zc, RS, RL))
ILdB_f = 20*np.log10(IL_closed(Zb, Zc, 50.0))
ax.plot(fs/1e6, ILdB_e, "-",  color="#1565c0", lw=2, label="exact circuit solution")
ax.plot(fs/1e6, ILdB_f, "--", color="#2e7d32", lw=1.5, label="corrected closed form (R_S=R_L)")
ax.plot(fs/1e6, ILdB_p, "-",  color="#b71c1c", lw=2, label="base-text printed form (erratum)")
for fx, note in [(0.1, "+26.6 dB"), (1.0, "−11.9 dB")]:
    ix = np.argmin(np.abs(fs-fx*1e6))
    ax.annotate(note, xy=(fx, ILdB_p[ix]), xytext=(fx*1.3, ILdB_p[ix]+6),
                fontsize=9.5, color="#b71c1c", arrowprops=dict(arrowstyle="->", color="#b71c1c"))
ax.set_xscale("log")
ax.set_xlabel("frequency (MHz)"); ax.set_ylabel("insertion loss (dB)")
ax.set_title("L-filter IL (1 µH bead + 100 nF, 50 Ω): R_L/Z_b must be R_L/Z_c")
ax.legend(); ax.grid(alpha=0.3, which="both")
fig.tight_layout()
for ext in ("svg", "png"):
    fig.savefig(FIG + f"em_paul_ch11_filter_il.{ext}", dpi=150)
plt.close(fig)

print("figures: em_paul_ch11_via_inductance / em_paul_ch11_decoupling / em_paul_ch11_filter_il (svg+png)")
print("ALL 7 ASSERTION GROUPS PASSED, EXIT 0")

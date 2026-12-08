#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EM_paul_ch06 传导发射与敏感度验证代码（电磁学轨道第 5 轮，2026-12-08）

依据：Paul《Introduction to Electromagnetic Compatibility》2nd ed. ch6
底本：study_notes/paul_emc/notes/paul_ch6_Conducted_Emissions.md（精洗版，19,830 B）

7 组断言：
[1] LISN 元件阻抗表复算：50 µH 电感 / 1 µF 电源侧电容 / 0.1 µF 隔直电容
    （底本 "50 mH"、"1 mF" 两处单位讹误，由表内全部阻抗值反推确认，见勘误注释）
[2] CM/DM 分解：式(6.2)/(6.3) 可逆性 + 式(6.18) 模态分离恒等式 + V_P/V_N 相位诊断
[3] 地线电感：471 Ω @150 kHz、C_CL-2L_GW 谐振 62 kHz、RL 转折 4 kHz
[4] Y 电容：C_Y,max = I_leak/(ωV) = 3.3 nF、3300 pF 在 ≈1 MHz 才降至 50 Ω 以下
[5] 差模路径：理想扼流圈透明（L−M=0）、X 电容转折 f1≈15.7 kHz、漏感免费 DM 收益
[6] 插入损耗：式(6.7) 定义 + 式(6.12) 高频渐近 + 源阻抗依赖（datasheet 陷阱演示）
[7] Buck 平均电压(6.20) 数值积分 + §6.4 时钟谐波勘误算术（50 MHz→50 kHz）
输出 3 张图到 ../figures/（PNG+SVG）。
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = str(Path(__file__).resolve().parent.parent / "figures")
Path(OUT).mkdir(parents=True, exist_ok=True)


def XL(L, f):
    return 2 * np.pi * f * L


def XC(C, f):
    return 1.0 / (2 * np.pi * f * C)


# ---------- [1] LISN 元件阻抗表复算 ----------
# 勘误 A：底本表头 "50 mH 电感" 实为 50 µH —— 表内三值 47.1 Ω @150 kHz、
#   9424.8 Ω @30 MHz、18.8 mΩ @60 Hz 全部精确对应 50 µH（各值若按 50 mH
#   计算应放大 1000 倍）。CISPR 16-1-2 的 0.15–30 MHz V-AMN 即 50 Ω/50 µH，
#   商用机（Tektronix EMI-LISN50UH、Tekbox TBL5016-2）同为 50 µH。
# 勘误 B：底本表头 "1 mF 电容" 实为 1 µF —— 表内三值 1.06 Ω @150 kHz、
#   0.0053 Ω @30 MHz、2.65 kΩ @60 Hz 全部精确对应 1 µF；底本正文
#   "≈2.65 kΩ（开路）、对电力传输几乎无影响" 与 1 µF 自洽。
L_series = 50e-6          # H（修正值）
C_shunt = 1e-6            # F（修正值）
C_block = 0.1e-6          # F
f_lo, f_hi, f_pwr = 150e3, 30e6, 60.0

assert abs(XL(L_series, f_lo) - 47.1) / 47.1 < 1e-3, "50 µH @150 kHz"
assert abs(XL(L_series, f_hi) - 9424.8) / 9424.8 < 1e-3, "50 µH @30 MHz"
assert abs(XL(L_series, f_pwr) - 0.0188) / 0.0188 < 1e-2, "50 µH @60 Hz = 18.8 mΩ"
assert abs(XC(C_shunt, f_lo) - 1.06) / 1.06 < 1e-2, "1 µF @150 kHz"
assert abs(XC(C_shunt, f_hi) - 0.0053) / 0.0053 < 1e-2, "1 µF @30 MHz"
assert abs(XC(C_shunt, f_pwr) - 2650) / 2650 < 1e-2, "1 µF @60 Hz ≈ 2.65 kΩ"
assert abs(XC(C_block, f_lo) - 10.61) / 10.61 < 1e-2, "0.1 µF @150 kHz"
assert abs(XC(C_block, f_hi) - 0.053) / 0.053 < 2e-2, "0.1 µF @30 MHz"
# 讹误读数核验：按 50 mH / 1 mF 计算，表内每值都偏 1000 倍 → 均不成立
assert abs(XL(50e-3, f_lo) / 47.1 - 1000) / 1000 < 5e-3, "50 mH 读数与表矛盾(×1000)"
assert abs(XC(1e-3, f_lo) * 1000 / 1.06 - 1) < 5e-3, "1 mF 读数与表矛盾(÷1000)"
print(f"[1] LISN 表复算: 50 µH → {XL(L_series,f_lo):.1f}/{XL(L_series,f_hi):.1f} Ω、"
      f"{XL(L_series,f_pwr)*1e3:.2f} mΩ; 1 µF → {XC(C_shunt,f_lo):.2f} Ω/"
      f"{XC(C_shunt,f_hi)*1e3:.2f} mΩ/{XC(C_shunt,f_pwr)/1e3:.2f} kΩ —— 全部吻合，"
      f"底本 50 mH / 1 mF 系单位讹误  PASS")

# ---------- [2] CM/DM 分解可逆性 + 模态分离恒等式 + 相位诊断 ----------
rng = np.random.default_rng(42)
I_C = (rng.standard_normal(8) + 1j * rng.standard_normal(8)) * 1e-3
I_D = (rng.standard_normal(8) + 1j * rng.standard_normal(8)) * 1e-3
I_P, I_N = I_C + I_D, I_C - I_D                       # (6.2)
I_D_rec, I_C_rec = 0.5 * (I_P - I_N), 0.5 * (I_P + I_N)  # (6.3)
assert np.max(np.abs(I_D_rec - I_D)) < 1e-15, "(6.3a) 反解 I_D"
assert np.max(np.abs(I_C_rec - I_C)) < 1e-15, "(6.3b) 反解 I_C"
V_P, V_N = 50 * I_P, 50 * I_N                          # (6.1)
V_C, V_D = 50 * I_C, 50 * I_D
assert np.max(np.abs((V_P + V_N) - 2 * V_C)) < 1e-12, "(6.18a) V_P+V_N=2V_C"
assert np.max(np.abs((V_P - V_N) - 2 * V_D)) < 1e-12, "(6.18b) V_P-V_N=2V_D"
assert np.max(np.abs((I_P + I_N) - (2 * I_C))) < 1e-15, "(6.17) 地线电流 2I_C"
# 相位诊断：纯 CM → V_P、V_N 同相；纯 DM → 反相
dphi_cm = np.angle(50 * (I_C[0] + 0)) - np.angle(50 * (I_C[0] - 0))
dphi_dm = np.angle(50 * (0 + I_D[0])) - np.angle(50 * (0 - I_D[0]))
dphi_dm = abs((dphi_dm + np.pi) % (2 * np.pi) - np.pi)  # 卷绕到 [0, π]
assert abs(dphi_cm) < 1e-9, "纯 CM → Δφ=0°"
assert abs(dphi_dm - np.pi) < 1e-9, "纯 DM → Δφ=180°"
print(f"[2] 模态分解: (6.2)/(6.3) 可逆 <1e-15; (6.18a/b) 恒等 <1e-12; "
      f"相位诊断: 纯 CM Δφ={np.degrees(dphi_cm):.1f}°, 纯 DM Δφ={np.degrees(dphi_dm):.1f}°  PASS")

# ---------- [3] 地线电感（green-wire inductor） ----------
L_GW = 0.5e-3
assert abs(XL(L_GW, f_lo) - 471) / 471 < 1e-3, "0.5 mH @150 kHz = 471 Ω"
L_GW_exp, C_CL = 1e-3, 3300e-12                        # §6.2.3 典型值
f0 = 1 / (2 * np.pi * np.sqrt(2 * L_GW_exp * C_CL))    # C_CL 与 2L_GW 串联谐振
assert abs(f0 - 62e3) / 62e3 < 1e-2, f"f0={f0/1e3:.2f} kHz (底本 62)"
assert f0 < f_lo, "谐振点低于 150 kHz 传导测量下限"
f_gw_rl = 50 / (2 * np.pi * 2 * L_GW_exp)              # 2L_GW 与 50 Ω 的 RL 转折
assert abs(f_gw_rl - 4e3) / 4e3 < 1e-2, f"GW RL 转折={f_gw_rl/1e3:.2f} kHz (底本 4)"
print(f"[3] 地线电感: 0.5 mH @150 kHz = {XL(L_GW,f_lo):.1f} Ω; "
      f"f0={f0/1e3:.2f} kHz, RL 转折={f_gw_rl/1e3:.2f} kHz (底本 62/4)  PASS")

# ---------- [4] Y 电容：泄漏电流约束与生效频段 ----------
I_leak, V_line, f_line = 150e-6, 120.0, 60.0
C_Ymax = I_leak / (2 * np.pi * f_line * V_line)        # (底本式) ≈ 3.3 nF
assert abs(C_Ymax - 3.3e-9) / 3.3e-9 < 1e-2, f"C_Y,max={C_Ymax*1e9:.2f} nF"
for C_typ in (2200e-12, 3300e-12):                     # 典型值均满足安全约束
    assert C_typ < C_Ymax, f"{C_typ*1e12:.0f} pF < C_Y,max"
C_Y = 3300e-12
f_x50 = 1 / (2 * np.pi * 50 * C_Y)                     # |Z_Y| 降至 50 Ω 的频率
assert 0.9e6 < f_x50 < 1.1e6, f"3300 pF 交叉点 {f_x50/1e6:.2f} MHz (底本 ~1 MHz)"
assert XC(C_Y, 2e6) < 50, "2 MHz 以上 Y 电容才有效（底本实验观察）"
print(f"[4] Y 电容: C_Y,max={C_Ymax*1e9:.2f} nF (150 µA/120 V/60 Hz); "
      f"3300 pF 在 {f_x50/1e6:.3f} MHz 降至 50 Ω (底本 ~1 MHz)  PASS")

# ---------- [5] 差模路径：扼流圈透明性、X 电容转折、漏感收益 ----------
L_ch, M_ch = 10e-3, 10e-3                              # 理想耦合
Z_CM = 2j * np.pi * 1e5 * (L_ch + M_ch)                # 共模：L+M
Z_DM = 2j * np.pi * 1e5 * (L_ch - M_ch)                # 差模：L−M
assert abs(Z_CM - 2j * np.pi * 1e5 * 2 * L_ch) < 1e-12, "Z_CM=jω(L+M)"
assert abs(Z_DM) < 1e-12, "理想扼流圈对差模完全透明"
C_D, C_C = 0.1e-6, 3300e-12
C_dm_eq = 2 * C_D + C_C                                # 差模等效电容（两侧 X 串联 + Y）
assert abs(C_dm_eq - 0.203e-6) / 0.203e-6 < 1e-2, "2C_D+C_C=0.203 µF"
f1 = 1 / (2 * np.pi * 50 * C_dm_eq)                    # DM 转折
assert abs(f1 - 15.7e3) / 15.7e3 < 1e-2, f"f1={f1/1e3:.2f} kHz (底本 15.7)"
assert f1 < f_lo, "X 电容在整个测量频段内有效"
# 漏感收益：真实扼流圈 L−M>0，差模路径多一层串联电感（"免费"DM 滤波）
L_leak = 0.02 * 2 * 28e-3                              # 28 mH 扼流圈 2% 漏感
f_leak = 1 / (2 * np.pi * np.sqrt(L_leak * C_dm_eq))   # 与 X 电容构成 LC 转折
assert 0 < f_leak < f_lo, "漏感 DM 转折仍处测量频段内（白送的滤波）"
print(f"[5] 差模路径: Z_CM=jω(L+M)、Z_DM=jω(L−M)={abs(Z_DM):.1e} Ω(理想); "
      f"f1={f1/1e3:.2f} kHz; 漏感 0.56 mH → LC 转折 {f_leak/1e3:.1f} kHz (<150 kHz)  PASS")

# ---------- [6] 插入损耗：定义(6.7)、高频渐近(6.12)、源阻抗依赖 ----------
def IL_series_L(f, L, R_S, R_L):
    """串联电感低通：IL = 20log10|(R_S+R_L+jωL)/(R_S+R_L)|（由 6.7 + 分压导出）"""
    return 20 * np.log10(abs((R_S + R_L + 2j * np.pi * f * L) / (R_S + R_L)))

L_t, f_t = 100e-6, 5e6
il_exact = IL_series_L(f_t, L_t, 10.0, 50.0)
il_asym = 20 * np.log10(2 * np.pi * f_t * L_t / (10.0 + 50.0))   # (6.12)
assert abs(il_exact - il_asym) < 0.02, f"高频渐近(6.12): 精确 {il_exact:.2f} vs 渐近 {il_asym:.2f}"
# 20 dB/dec 斜率
assert abs(IL_series_L(10 * f_t, L_t, 10, 50) - il_exact - 20) < 0.02, "+20 dB/dec"
# datasheet 陷阱：同一只电感，源阻抗 5 Ω 与 500 Ω，IL 差异巨大
il_lo = IL_series_L(1e6, L_t, 5.0, 50.0)
il_hi = IL_series_L(1e6, L_t, 500.0, 50.0)
assert il_lo - il_hi > 10, "源阻抗依赖演示"
print(f"[6] 插入损耗: 100 µH @5 MHz (10 Ω/50 Ω) 精确 {il_exact:.2f} dB vs 渐近(6.12) "
      f"{il_asym:.2f} dB; 同一电感 @1 MHz: R_S=5 Ω → {il_lo:.1f} dB, "
      f"R_S=500 Ω → {il_hi:.1f} dB（差 {il_lo-il_hi:.1f} dB，datasheet 陷阱）  PASS")

# ---------- [7] Buck(6.20) 数值积分 + §6.4 时钟谐波勘误 ----------
D, V_dc = 0.4, 300.0
t = np.linspace(0, 10e-3, 2_000_001)                   # 10 ms，200 万点
v_sw = V_dc * ((t % 1e-3) < D * 1e-3)                  # 1 kHz 斩波，τ=DT
V_av = np.trapezoid(v_sw, t) / t[-1]
assert abs(V_av - D * V_dc) / (D * V_dc) < 1e-5, f"V_av={V_av:.4f} V (6.20)"  # 梯形法对阶跃的离散误差
# 勘误 C：底本 "50 MHz 时钟……3 次谐波 150 kHz、4 次谐波 200 kHz"。
# 若基频 50 MHz：3 次谐波 = 150 MHz（传导频段外）；150/200 kHz 实为 50 kHz
# 时钟的 3/4 次谐波 → "50 MHz" 系 "50 kHz" 之讹。
assert 3 * 50e6 == 150e6 and 3 * 50e6 != 150e3, "50 MHz 的 3 次谐波是 150 MHz 而非 150 kHz"
assert 150e3 / 50e3 == 3 and 200e3 / 50e3 == 4, "150/200 kHz 是 50 kHz 的 3/4 次谐波"
assert 150e3 <= 150e3 and 200e3 <= 30e6, "3/4 次谐波落于 150 kHz–30 MHz 传导频段"
print(f"[7] Buck: 数值积分 V_av={V_av:.3f} V = D·V_dc={D*V_dc:.1f} V (6.20); "
      f"时钟勘误: 3×50 MHz=150 MHz ≠ 150 kHz，150/200 kHz 实为 50 kHz 的 3/4 次谐波  PASS")

# ================= 图 1：LISN 元件阻抗 vs 频率 =================
f = np.logspace(1, 8, 2000)
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.loglog(f, XL(L_series, f), "b-", lw=2, label="Series inductor 50 µH  (textbook misprints '50 mH')")
ax.loglog(f, XC(C_shunt, f), "r-", lw=2, label="Mains-side bypass cap 1 µF  (misprints '1 mF')")
ax.loglog(f, XC(C_block, f), "g-", lw=2, label="Measurement DC-block 0.1 µF")
ax.axhline(50, color="k", ls=":", lw=1.5, label="50 Ω termination")
ax.axvspan(f_lo, f_hi, color="orange", alpha=0.15)
ax.annotate("conducted band\n150 kHz – 30 MHz", xy=(np.sqrt(f_lo * f_hi), 2e3),
            ha="center", fontsize=9, color="darkorange")
ax.plot([f_lo], [47.1], "b^", ms=7)
ax.annotate("47.1 Ω @150 kHz", (f_lo, 47.1), textcoords="offset points", xytext=(8, -12), fontsize=8)
ax.plot([f_hi], [9424.8], "bv", ms=7)
ax.annotate("9.42 kΩ @30 MHz", (f_hi, 9424.8), textcoords="offset points", xytext=(-70, 8), fontsize=8)
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("|Z| (Ω)")
ax.set_title("LISN element impedances (CISPR 16-1-2 V-AMN: 50 Ω / 50 µH)\n"
             "band: caps ≈ short, inductor ≈ open ⇒ EUT sees 2×50 Ω; @60 Hz: 18.8 mΩ / 2.65 kΩ")
ax.legend(fontsize=8, loc="center right")
ax.grid(True, which="both", alpha=0.3)
ax.set_ylim(1e-3, 1e5)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch06_lisn.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch06_lisn.svg")
plt.close(fig)

# ================= 图 2：CM/DM 相位诊断与模态分离 =================
f2 = np.logspace(5, np.log10(30e6), 1500)
# 合成场景：DM（开关谐波，随频率衰减）主导低频，CM（寄生电容耦合）主导高频
I_D_f = 1e-2 * 10 ** (-(f2 / 3e5) / 3)                 # DM 随频率下降
I_C_f = 3e-3 * (f2 / 1e6) ** 0.8                       # CM 随频率上升
VP = 50 * (I_C_f + I_D_f)
VN = 50 * (I_C_f - I_D_f)
VC, VD = 0.5 * (VP + VN), 0.5 * (VP - VN)              # (6.18)
dphi = np.degrees(np.angle(VP * np.conj(VN)))          # ∠V_P − ∠V_N
dBu = lambda v: 20 * np.log10(np.abs(v) / 1e-6)
fig, axs = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
axs[0].semilogx(f2, dBu(VP), "b-", lw=2, label="|V_P| (LISN phase)")
axs[0].semilogx(f2, dBu(VN), "r-", lw=2, label="|V_N| (LISN neutral)")
axs[0].set_ylabel("dBµV")
axs[0].set_title("Raw LISN readings V_P, V_N  (synthetic: DM-dominated LF, CM-dominated HF)")
axs[0].legend(fontsize=9); axs[0].grid(True, alpha=0.3)
axs[1].semilogx(f2, dBu(VC), "m-", lw=2, label="|V_C| = |V_P+V_N|/2   (6.18a)")
axs[1].semilogx(f2, dBu(VD), "c-", lw=2, label="|V_D| = |V_P−V_N|/2   (6.18b)")
axs[1].set_ylabel("dBµV")
axs[1].set_title("Modal separation with two wideband transformers")
axs[1].legend(fontsize=9); axs[1].grid(True, alpha=0.3)
axs[2].semilogx(f2, dphi, "k-", lw=2)
axs[2].axhline(0, color="b", ls=":", lw=1); axs[2].axhline(180, color="r", ls=":", lw=1)
axs[2].text(f2[3], 12, "Δφ≈0° ⇒ CM dominant", color="b", fontsize=9)
axs[2].text(f2[-10], 168, "Δφ≈180° ⇒ DM dominant", color="r", fontsize=9, ha="right")
axs[2].set_ylim(-20, 200); axs[2].set_ylabel("∠V_P − ∠V_N (deg)")
axs[2].set_xlabel("Frequency (Hz)")
axs[2].grid(True, alpha=0.3)
f_x = f2[np.argmin(np.abs(I_C_f - I_D_f))]
for a in axs:
    a.axvline(f_x, color="gray", ls="--", lw=1)
axs[2].annotate(f"CM/DM crossover ≈{f_x/1e6:.1f} MHz", (f_x, 90),
                textcoords="offset points", xytext=(8, 0), fontsize=8, color="gray")
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch06_cm_dm.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch06_cm_dm.svg")
plt.close(fig)

# ================= 图 3：滤波元件在 1 kHz–30 MHz 的分工图 =================
f3 = np.logspace(3, np.log10(30e6), 2000)
L_GW_f, C_D_f, C_Y_f, L_ch_f = 1e-3, 0.1e-6, 3300e-12, 28e-3
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.loglog(f3, XL(2 * L_GW_f, f3), "m-", lw=2, label="Green-wire inductor 2·L_GW (L_GW=1 mH)")
ax.loglog(f3, XC(2 * C_D_f, f3), "g-", lw=2, label="X caps (line-line) 2·C_D = 0.2 µF")
ax.loglog(f3, XC(C_Y_f, f3), "r-", lw=2, label="Y caps (line-ground) 3300 pF")
ax.loglog(f3, XL(L_ch_f, f3), "b--", lw=2, label="CM choke 28 mH (L+M, CM path)")
ax.axhline(50, color="k", ls=":", lw=1.5, label="50 Ω (LISN)")
ax.axvspan(f_lo, f_hi, color="orange", alpha=0.15)
for fx, tag, col in [
    (f_gw_rl, f"GW+50Ω RL corner ≈4 kHz", "m"),
    (f1, f"X-cap DM corner f1 ≈15.7 kHz", "g"),
    (f0, f"C_CL–2L_GW resonance f0 ≈62 kHz", "darkorange"),
    (f_x50, "Y cap crosses 50 Ω ≈1 MHz", "r"),
]:
    ax.axvline(fx, color=col, ls="--", lw=1)
    ax.annotate(tag, xy=(fx, 3e4), rotation=90, fontsize=7.5, color=col, va="top",
                xytext=(2, 0), textcoords="offset points")
ax.set_xlabel("Frequency (Hz)")
ax.set_ylabel("|Z| (Ω)")
ax.set_title("Which filter element works where (π-filter, typical values)\n"
             "Y caps only help above ≈1 MHz; X caps & GW inductor act across the band")
ax.legend(fontsize=8, loc="lower left")
ax.grid(True, which="both", alpha=0.3)
ax.set_ylim(1e-1, 1e6)
fig.tight_layout()
fig.savefig(f"{OUT}/em_paul_ch06_filter_map.png", dpi=150)
fig.savefig(f"{OUT}/em_paul_ch06_filter_map.svg")
plt.close(fig)

print("\n全部 7 组断言通过，3 张图已写入 ../figures/（PNG+SVG）")

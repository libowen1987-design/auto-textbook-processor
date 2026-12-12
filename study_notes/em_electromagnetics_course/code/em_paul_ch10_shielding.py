# -*- coding: utf-8 -*-
"""
em_paul_ch10_shielding.py — Paul EMC 第10章《屏蔽》数值精读与判决
EM 精读第 9 轮（电磁学总第 17 轮），2026-12-12

内容：
  [1] 实用常数复算：0.0661(δ)、168(远场R)、131.4(A)、8.686=20lge、27.3=8.686π、
      1.5e8/5.9e9(波导截止)、60/2369(近场波阻抗)
  [2] 多次反射修正 M：M(t/δ=0.1) = −11.84 dB（底本 −11.8 ✓）；t≥δ 时 |M|<0.6 dB
  [3] 精确解 (10.11) 校验：与独立多次反射级数推导恒等；t→0 极限=1；
      R+A+M 近似与精确解在 4 个算例上差 ≤0.1 dB
  [4] 近场波阻抗：Z_w,e·Z_w,m = η₀² 恒等；r=λ₀/2π 处两者同时等于 η₀（近/远场边界自洽）
  [5] 近场反射损耗：322/14.57 常数复算；R_E、R_H 在 r=λ₀/2π 处精确并入远场 168 公式；
      定位底本 (10.50) 指数错位勘误（印刷值 202.0 dB vs 正确值 141.7 dB）
  [6] 界面透射系数：H 在第一界面近全透射(≈2)、E 在第二界面近全透射(≈2)；
      定位 §10.2.3 系数勘误（Ê_t/Ê_1 应为 2η₀/(η₀+η̂) 而非 2η̂/(η₀+η̂)）
  [7] 波导截止与材料表：27.3 l/d；蜂窝孔 3mm/11mm → 100.1 dB；表10.1 逐行算术；
      Mumetal μ_r 10⁴ vs 3×10⁴ 内部不一致的量化影响（A 相差 52.7 dB）
  图：SE 分量与材料对比 / 近场波阻抗 / 波导截止设计

运行: python em_paul_ch10_shielding.py
依赖: numpy, matplotlib
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MU0 = 4*np.pi*1e-7
C0 = 299792458.0
EPS0 = 1/(MU0*C0**2)
ETA0 = MU0*C0                 # 376.730 Ω（底本取 377 / 120π）
SIG_CU = 5.8e7                # 铜电导率，σ_r 归一基准
C3 = 3.0e8                    # 底本实用公式采用 c=3e8 约定
FIG = "figures/"

def eta_hat(f, sr=1.0, mr=1.0):
    """良导体本征阻抗幅值 |η̂| = √(ωμ/σ)"""
    return np.sqrt(2*np.pi*f*MU0*mr/(SIG_CU*sr))

def delta(f, sr=1.0, mr=1.0):
    """趋肤深度 δ = 1/√(πfμσ)"""
    return 1/np.sqrt(np.pi*f*MU0*mr*SIG_CU*sr)

def gamma_hat(f, sr=1.0, mr=1.0):
    w = 2*np.pi*f
    return np.sqrt(1j*w*MU0*mr*(SIG_CU*sr + 1j*w*EPS0))

def se_exact(f, t, sr=1.0, mr=1.0):
    """精确解 (10.11)：E_i/E_t = (η₀+η̂)²/(4η₀η̂)·[1−ρ²e^{−2γt}]·e^{γt}"""
    gam = gamma_hat(f, sr, mr)
    w = 2*np.pi*f
    eta = np.sqrt(1j*w*MU0*mr/(SIG_CU*sr + 1j*w*EPS0))
    rho = (ETA0-eta)/(ETA0+eta)
    return (ETA0+eta)**2/(4*ETA0*eta)*(1-rho**2*np.exp(-2*gam*t))*np.exp(gam*t)

print("="*70)
print("Paul EMC ch10 屏蔽 — 数值精读")
print("="*70)

# ---------------------------------------------------------------- [1]
print("\n[1] 实用常数复算")
d1 = delta(1.0)
assert abs(d1 - 0.0661) < 2e-4, "δ 系数应为 0.0661 m"
Rconst = 20*np.log10(ETA0/4) - 10*np.log10(2*np.pi*MU0/SIG_CU)
assert abs(Rconst - 168) < 0.15, "远场 R 常数 168"
Acoef = 8.686/d1
assert abs(Acoef - 131.4) < 0.1, "A 系数 131.4"
assert abs(20*np.log10(np.e) - 8.686) < 0.001, "8.686 = 20log(e)"
assert abs(8.686*np.pi - 27.3) < 0.02, "27.3 = 8.686π（波导截止）"
assert abs(C0/2 - 1.5e8)/1.5e8 < 1e-3, "f_c 系数 1.5e8（c=3e8 约定）"
assert abs(C0/2/0.0254 - 5.9e9)/5.9e9 < 1e-3, "f_c 每英寸 5.9e9"
assert abs(ETA0/(2*np.pi) - 60)/60 < 2e-3, "|Z_w|_e 系数 60 = η₀/2π"
assert abs(2*np.pi*377 - 2369)/2369 < 1e-3, "|Z_w|_m 系数 2369 = 2π·377"
print("   δ(Cu,1Hz)=%.5f m ; R 常数=%.2f ; A 系数=%.2f ; 27.3=%.3f" % (d1, Rconst, Acoef, 8.686*np.pi))
print("   60λ/r 系数=%.2f ; 2369r/λ 系数=%.1f  —— 全部通过" % (ETA0/(2*np.pi), 2*np.pi*377))

# (10.35) 对数前形式勘误核算：印刷形式多一个 μ₀，差 −20lg√μ₀ = 59.0 dB
pre_printed = 0.25*np.sqrt(SIG_CU/(2*np.pi*1.0*MU0*EPS0))
pre_correct = 0.25*np.sqrt(SIG_CU/(2*np.pi*1.0*EPS0))
gap = 20*np.log10(pre_printed/pre_correct)
assert abs(gap - 59.0) < 0.05, "印刷对数前形式偏大 59.0 dB"
print("   勘误③: (10.35) 印刷对数前形式 %.1f dB, 数值形式 %.1f dB, 差 %.1f dB = −20lg√μ₀"
      % (20*np.log10(pre_printed), 20*np.log10(pre_correct), gap))

# ---------------------------------------------------------------- [2]
print("\n[2] 多次反射修正 M_dB = 20lg|1 − e^{−2t/δ}e^{−j2βt}|（β=1/δ）")
def M_db(td):
    return 20*np.log10(np.abs(1 - np.exp(-2*td)*np.exp(-1j*2*td)))
assert abs(M_db(0.1) - (-11.8)) < 0.05, "M(t/δ=0.1) = −11.8"
assert max(abs(M_db(x)) for x in [1.0, 2.0, 3.0, 5.0]) < 0.6, "t≥δ 时 |M|<0.6 dB"
print("   M(t/δ=0.1)=%.2f dB（底本 −11.8 ✓）; M(0.5)=%.2f; M(1)=%.2f; M(3)=%.3f"
      % (M_db(0.1), M_db(0.5), M_db(1.0), M_db(3.0)))

# ---------------------------------------------------------------- [3]
print("\n[3] 精确解 (10.11) 校验")
def se_tl(f, t, sr=1.0, mr=1.0):
    """独立推导：多次反射级数 E_i/E_t = e^{γt}(1−ρ²e^{−2γt})/(τ₁τ₂)"""
    w = 2*np.pi*f
    gam = gamma_hat(f, sr, mr)
    eta = np.sqrt(1j*w*MU0*mr/(SIG_CU*sr + 1j*w*EPS0))
    tau1 = 2*eta/(ETA0+eta)          # 空气→导体（E 透射）
    tau2 = 2*ETA0/(ETA0+eta)         # 导体→空气（E 透射）
    rho = (ETA0-eta)/(ETA0+eta)      # 导体内侧入射的反射系数
    return np.exp(gam*t)*(1-rho**2*np.exp(-2*gam*t))/(tau1*tau2)
for f in [1e3, 1e6, 1e8]:
    a, b = se_exact(f, 1e-3), se_tl(f, 1e-3)
    assert abs(a-b)/abs(a) < 1e-9, "精确解与级数推导恒等"
lim = abs(se_exact(1e6, 1e-12))
assert abs(lim - 1.0) < 0.02, "t→0 极限应为 1（无屏蔽）"
print("   (10.11) ≡ 独立级数推导（3 频点, 相对差<1e−9）; t→0: |Ei/Et|=%.4f → 1 ✓" % lim)
cases = [(1e6, 1e-3), (1e6, 66e-6), (1e6, 10e-6), (1e8, 1e-3)]
for f, t in cases:
    R = 20*np.log10(ETA0/(4*eta_hat(f)))
    A = 8.686*t/delta(f)
    Mm = M_db(t/delta(f))
    assert abs((R+A+Mm) - 20*np.log10(abs(se_exact(f, t)))) < 0.1, "R+A+M ≈ 精确"
print("   R+A+M 与精确解差 ≤0.1 dB（4 算例: 1mm/1δ/10μm @1MHz, 1mm@100MHz）✓")

# ---------------------------------------------------------------- [4]
print("\n[4] 近场波阻抗")
def Zw_e(f, r): return 1/(2*np.pi*f*EPS0*r)      # = 60λ₀/r
def Zw_m(f, r): return 2*np.pi*f*MU0*r           # = 2369 r/λ₀
f = 1e6
r = 1.0
assert abs(Zw_e(f, r)*Zw_m(f, r)/ETA0**2 - 1) < 1e-12, "Z_w,e·Z_w,m = η₀²"
rb = C0/(2*np.pi*f)                              # 近/远场边界 λ₀/2π
assert abs(Zw_e(f, rb)/ETA0 - 1) < 1e-9, "边界处电偶源波阻抗 = η₀"
assert abs(Zw_m(f, rb)/ETA0 - 1) < 1e-9, "边界处磁偶源波阻抗 = η₀"
print("   Z_w,e·Z_w,m = η₀² 恒等 ✓; r=λ₀/2π=%.1f m 处两波阻抗同时 = η₀ ✓" % rb)

# ---------------------------------------------------------------- [5]
print("\n[5] 近场反射损耗与底本 (10.50) 勘误")
Rconst_E = -20*np.log10(8*np.pi*EPS0) - 10*np.log10(2*np.pi*MU0/SIG_CU)   # c 精确值
Rconst_E3 = -20*np.log10(8*np.pi*EPS0) - 10*np.log10(2*np.pi*MU0/SIG_CU)
assert abs(Rconst_E - 322) < 0.35, "R_E 常数 322（c=3e8 约定）"
Rconst_H = 20*np.log10(2*np.pi*MU0/4) - 10*np.log10(2*np.pi*MU0/SIG_CU)
assert abs(Rconst_H - 14.57) < 0.01, "R_H 常数 14.57"
def R_far(f, sr=1.0, mr=1.0):
    return 168.14 + 10*np.log10(sr/(mr*f))
def R_E(f, r, sr=1.0, mr=1.0):     # 正确形式: 322 + 10lg(σ_r/(μ_r f³ r²))
    return 321.71 + 10*np.log10(sr/(mr*f**3*r**2))
def R_H(f, r, sr=1.0, mr=1.0):
    return 14.57 + 10*np.log10(f*r**2*sr/mr)
for f in [1e3, 1e6, 1e8]:
    rb = C0/(2*np.pi*f)
    assert abs(R_E(f, rb) - R_far(f)) < 0.35, "R_E 在边界并入远场公式"
    assert abs(R_H(f, rb) - R_far(f)) < 0.35, "R_H 在边界并入远场公式"
print("   常数: R_E=%.2f (底本 322), R_H=%.3f (底本 14.57) ✓" % (Rconst_E, Rconst_H))
print("   r=λ₀/2π 处: R_E、R_H 均精确并入远场 168+10lg(σ_r/μ_r f)（3 频点）✓")
f, r = 1e6, 1.0
direct = 20*np.log10(Zw_e(f, r)/(4*eta_hat(f)))
printed = 322 + 10*np.log10(r**3/f**2)          # 底本 (10.50) 印刷形式
correct = 322 + 10*np.log10(1/(f**3*r**2))
assert abs(direct - correct) < 0.3, "直接法与正确形式一致"
assert printed - direct > 30, "印刷形式偏高 60 dB —— 勘误证据"
print("   勘误①证据 (Cu, r=1m, 1MHz): 直接法=%.1f dB = 正确公式=%.1f dB ; 底本印刷=%.1f dB (偏高 %.1f dB)"
      % (direct, correct, printed, printed-direct))

# ---------------------------------------------------------------- [6]
print("\n[6] 界面透射系数与 §10.2.3 勘误")
eta = eta_hat(1e6)
tE1 = 2*eta/(ETA0+eta)      # 界面1 E（空气→铜）
tH1 = 2*ETA0/(ETA0+eta)     # 界面1 H
tE2 = 2*ETA0/(ETA0+eta)     # 界面2 E（铜→空气）—— 底本误印为 2η̂/(η₀+η̂)
tH2 = 2*eta/(ETA0+eta)      # 界面2 H
assert abs(tE1*tE2 - tH1*tH2) < 1e-12, "E/H 界面乘积相同 = 4η₀η̂/(η₀+η̂)²"
assert tH1 > 1.99 and tE2 > 1.99, "H 在界面1、E 在界面2 近全透射(≈2)"
assert tE1 < 1e-5 and tH2 < 1e-5, "E 在界面1、H 在界面2 强反射"
book_tE2 = tE1              # 底本印刷的 2η̂/(η₀+η̂) 实为界面1 系数
assert tE2/book_tE2 > 1e5, "错置量级应为 η₀/|η̂| ~ 10^6"
print("   τ_E1=%.2e, τ_H1=%.4f ; τ_E2=%.4f, τ_H2=%.2e" % (tE1, tH1, tE2, tH2))
print("   勘误④: 底本 §10.2.3 印 Ê_t/Ê_1=2η̂/(η₀+η̂)=%.2e, 应为 2η₀/(η₀+η̂)=%.4f（差 %.0f 倍）"
      % (book_tE2, tE2, tE2/book_tE2))

# ---------------------------------------------------------------- [7]
print("\n[7] 波导截止、材料表与 Mumetal 不一致")
d, l = 3e-3, 11e-3
fc = C3/2/d
se_wg = 8.686*np.pi*l/d
assert abs(fc - 50e9)/50e9 < 1e-3, "d=3mm → f_c=50 GHz"
assert abs(se_wg - 100.1) < 0.05, "l=11mm → 100.1 dB"
print("   蜂窝孔 d=3mm: f_c=%.0f GHz ; l=11mm: SE=%.1f dB（底本 >100 dB ✓）" % (fc/1e9, se_wg))
rows = [("Ag",1.05,1,1.05,1.05),("Cu",1.0,1,1.0,1.0),("Al",0.61,1,0.61,0.61),
        ("黄铜",0.26,1,0.26,0.26),("Ni",0.2,600,120,3.3e-4),("SS430",0.02,500,10,4e-5),
        ("SAE1045",0.1,1000,100,1e-4),("Mumetal",0.03,3e4,900,1e-6),("超坡莫",0.03,1e5,3000,3e-7)]
for name, sr, mr, Acol, Rcol in rows:
    assert abs(sr*mr - Acol) < 0.02*max(1, Acol), name+" A∝σμ"
    assert abs(sr/mr - Rcol) < 0.06*Rcol, name+" R∝σ/μ"
print("   表10.1 九行 σμ、σ/μ 列全部自洽 ✓")
f1k, t1 = 1e3, 1e-3
A_mu1 = 8.686*t1/delta(f1k, 0.03, 1e4)
A_mu3 = 8.686*t1/delta(f1k, 0.03, 3e4)
assert abs((A_mu3-A_mu1) - 52.7) < 0.5, "Mumetal 两取值的 A 差"
print("   勘误⑤: Mumetal μ_r 表10.1=30000, §10.4.1 正文=10000")
print("     → A(1mm)@1kHz: %.1f dB vs %.1f dB, 相差 %.1f dB" % (A_mu1, A_mu3, A_mu3-A_mu1))

print("\n全部断言通过 ✔")

# ================================================================ 图
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})

# ---- 图1: SE 分量与材料对比 ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
f = np.logspace(3, 9, 300)
t = 1e-3
R = 168.14 - 10*np.log10(f)
A = 131.4*t*np.sqrt(f)
SEex = np.array([20*np.log10(abs(se_exact(fi, t))) for fi in f])
ax[0].semilogx(f, R, "-", color="#1f77b4", label="R = 168 − 10lg f")
ax[0].semilogx(f, A, "-", color="#2ca02c", label="A = 131.4·t·√f  (t=1mm Cu)")
ax[0].semilogx(f, R+A, "--", color="#7f7f7f", label="R + A")
ax[0].semilogx(f[::15], SEex[::15], "o", color="#d62728", ms=3.5,
               label="exact (10.11)")
ax[0].set_xlabel("f [Hz]"); ax[0].set_ylabel("SE [dB]")
ax[0].set_title("Cu 1mm: R+A+M 分解与精确解 (M≈0, t≫δ)")
ax[0].legend(fontsize=8); ax[0].set_ylim(0, 450)

tt = np.logspace(-6, -2, 200)
f1 = 1e6
def RA(sr, mr, th):
    return (168.14 + 10*np.log10(sr/(mr*f1))) + 131.4*th*np.sqrt(f1*sr*mr)
ax[1].semilogx(tt*1e3, RA(1.0, 1, tt), "-", color="#d62728", label="Cu")
ax[1].semilogx(tt*1e3, RA(0.1, 1000, tt), "-", color="#1f77b4", label="SAE1045 钢")
tc = 39.9/(131.4*np.sqrt(f1)*(np.sqrt(0.1*1000)-1))
ax[1].axvline(tc*1e3, color="#7f7f7f", ls=":", lw=1)
ax[1].annotate("交叉点 ≈ %.0f μm" % (tc*1e6), xy=(tc*1e3, 60), fontsize=8, color="#444444")
ax[1].set_xlabel("厚度 t [mm] @ 1 MHz"); ax[1].set_ylabel("SE ≈ R+A [dB]")
ax[1].set_title("1 MHz: 钢(吸收主导) vs 铜(反射主导)")
ax[1].legend(fontsize=8); ax[1].set_ylim(0, 250)
fig.tight_layout()
fig.savefig(FIG+"em_paul_ch10_se_components.svg")
fig.savefig(FIG+"em_paul_ch10_se_components.png", dpi=110)
plt.close(fig)

# ---- 图2: 近场波阻抗 ----
fig, ax = plt.subplots(figsize=(7.2, 4.6))
r = np.logspace(-2, 2, 300)
f = 1e6
lam = C0/f
ax.loglog(r, Zw_e(f, r), "-", color="#d62728", label="电偶源 |Z_w|_e = 60λ₀/r")
ax.loglog(r, Zw_m(f, r), "-", color="#1f77b4", label="磁偶源 |Z_w|_m = 2369·r/λ₀")
ax.axhline(ETA0, color="#2ca02c", ls="--", lw=1.2, label="η₀ = 377 Ω (远场)")
rb = lam/(2*np.pi)
ax.axvline(rb, color="#7f7f7f", ls=":", lw=1.2)
ax.annotate("近/远场边界 r = λ₀/2π = %.1f m\n两曲线在此同交于 η₀" % rb,
            xy=(rb, ETA0), xytext=(rb/80, 3e4), fontsize=8, color="#444444",
            arrowprops=dict(arrowstyle="->", color="#7f7f7f"))
ax.set_xlabel("源到屏蔽体距离 r [m] @ 1 MHz")
ax.set_ylabel("|Z_w| = |E|/|H| [Ω]")
ax.set_title("近场波阻抗：电偶源高阻 / 磁偶源低阻，边界处并入平面波")
ax.legend(fontsize=8); ax.set_ylim(1e-1, 1e7)
fig.tight_layout()
fig.savefig(FIG+"em_paul_ch10_wave_impedance.svg")
fig.savefig(FIG+"em_paul_ch10_wave_impedance.png", dpi=110)
plt.close(fig)

# ---- 图3: 波导截止 ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
f = np.logspace(6, 11.7, 400)
d = 3e-3; l = 11e-3
fc = C3/2/d
alpha = np.sqrt(np.maximum((np.pi/d)**2 - (2*np.pi*f/C3)**2, 0))
se = 8.686*alpha*l
ax[0].semilogx(f, se, "-", color="#1f77b4")
ax[0].axvline(fc, color="#d62728", ls="--", lw=1.2)
ax[0].annotate("f_c = v₀/2d = 50 GHz", xy=(fc, 10), fontsize=8, color="#d62728",
               rotation=90, va="bottom")
ax[0].axhline(100, color="#7f7f7f", ls=":", lw=1)
ax[0].set_xlabel("f [Hz]"); ax[0].set_ylabel("SE [dB]")
ax[0].set_title("d=3mm, l=11mm 方孔：f≪f_c 时 SE≈100 dB")
ax[0].set_ylim(0, 130)

ld = np.linspace(0, 8, 200)
ax[1].plot(ld, 27.3*ld, "-", color="#2ca02c", label="SE = 27.3·l/d (f≪f_c)")
for target in [60, 80, 100]:
    x = target/27.3
    ax[1].plot(x, target, "o", color="#d62728", ms=6)
    ax[1].annotate("%d dB: l/d=%.2f" % (target, x), xy=(x, target),
                   xytext=(x+0.25, target-9), fontsize=8, color="#444444")
ax[1].plot(11/3, 100.1, "s", color="#1f77b4", ms=7)
ax[1].annotate("蜂窝孔 3×11mm", xy=(11/3, 100.1), xytext=(4.6, 80), fontsize=8,
               color="#1f77b4", arrowprops=dict(arrowstyle="->", color="#1f77b4"))
ax[1].set_xlabel("长径比 l/d"); ax[1].set_ylabel("SE [dB]")
ax[1].set_title("截止波导设计：每单位 l/d 提供 27.3 dB")
ax[1].legend(fontsize=8); ax[1].set_ylim(0, 230)
fig.tight_layout()
fig.savefig(FIG+"em_paul_ch10_waveguide.svg")
fig.savefig(FIG+"em_paul_ch10_waveguide.png", dpi=110)
plt.close(fig)

print("已生成 3 组图形 (figures/em_paul_ch10_*)")

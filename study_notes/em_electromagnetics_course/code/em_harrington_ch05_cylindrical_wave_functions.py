# -*- coding: utf-8 -*-
"""
EM 精读轨道 第 24 轮 / EM round 24 —— Harrington《Time-Harmonic Electromagnetic Fields》ch5
Cylindrical Wave Functions（柱面波函数）：判决 6 组 + 勘误 6 处的数值证据
Source (精读底本, 只读): study_notes/harrington/notes/ch05_cylindrical.md
  (Harrington, Time-Harmonic Electromagnetic Fields, IEEE Press, ch5, pp.199-290, 精洗版)
口径: e^{jωt}；ε0=8.854e-12, μ0=4πe-7, c=2.99796e8 m/s, η0=376.734 Ω, σ_Cu=5.8e7 S/m
运行: 在 code/ 目录下 python em_harrington_ch05_cylindrical_wave_functions.py，
      图输出到 ../figures/，exit 0 = 全部断言通过。
判决:
  判1 贝塞尔方程数值残差 + 递推/恒等式 + 渐近式 + 柱面亥姆霍兹算子符号残差
  判2 Hankel 辐射方向: e^{jωt} 下 H(2) 外向 / H(1) 内向（相位扫描）
  判3 圆波导特征根谱（TE: J_n'=0 / TM: J_n=0）+ 主模 TE11 + 单模窗
  判4+勘③ 圆波导壁衰减：完整式（含 √(1-(fc/f)²) 因子）vs 底本式
  判5+勘④⑤ 圆腔：TM010 频率/Q 的数值积分复算 + 轴向场函数边界条件检验
  判6+勘⑥ 耦合模定向耦合器：sin²(CL) 功率交换，L_c/2 处仅 50%
  附加: 介质杆 LP01 特征方程数值根 = 2.4048（单模条件 V<2.405 的由来）
"""
import os
import cmath
import numpy as np
from scipy import special as sp
from scipy.optimize import brentq

# ---------- 口径常量 ----------
EPS0 = 8.854e-12
MU0 = 4.0e-7 * np.pi
C_BK = 2.99796e8
ETA0 = np.sqrt(MU0 / EPS0)
SIG_CU = 5.8e7

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)


def d2_4th(fp2, fp1, f0, fm1, fm2, h):
    """四阶五点二阶导数模板"""
    return (-fp2 + 16.0 * fp1 - 30.0 * f0 + 16.0 * fm1 - fm2) / (12.0 * h * h)


def d1_4th(fp2, fp1, fm1, fm2, h):
    """四阶五点一阶导数模板"""
    return (-fp2 + 8.0 * fp1 - 8.0 * fm1 + fm2) / (12.0 * h)


# ============================================================
# 判决 1：贝塞尔函数基本性质（贝塞尔方程、递推、恒等式、渐近）
# ============================================================
print('=' * 64)
print('判决1：贝塞尔方程残差 + 恒等式 + 渐近式 + 柱面亥姆霍兹算子')
print('=' * 64)

# (a) 贝塞尔方程数值残差: ρ²R'' + ρR' + (x²-n²)R = 0, x = kρ·ρ
n_ord, k_rho = 2, 3.0
h = 1e-3
rhos = np.linspace(0.5, 3.0, 50)
res_bessel = []
for r in rhos:
    fp2 = sp.jv(n_ord, k_rho * (r + 2 * h))
    fp1 = sp.jv(n_ord, k_rho * (r + h))
    f0 = sp.jv(n_ord, k_rho * r)
    fm1 = sp.jv(n_ord, k_rho * (r - h))
    fm2 = sp.jv(n_ord, k_rho * (r - 2 * h))
    x = k_rho * r
    # 贝塞尔方程以 ρ 为自变量: ρ²R''(ρ) + ρR'(ρ) + (x² - n²)R = 0，差分对 ρ 做
    res = r * r * d2_4th(fp2, fp1, f0, fm1, fm2, h) \
        + r * d1_4th(fp2, fp1, fm1, fm2, h) + (x * x - n_ord * n_ord) * f0
    res_bessel.append(abs(res))
res_bessel = max(res_bessel)
print(f'  贝塞尔方程残差 max|res| = {res_bessel:.3e}  (n={n_ord}, kρ={k_rho}, 50点)')
assert res_bessel < 1e-8

# (b) J_{-n}(x) = (-1)^n J_n(x)
x_chk = 1.73
for nn in (1, 2, 3):
    lhs = sp.jv(-nn, x_chk)
    rhs = (-1) ** nn * sp.jv(nn, x_chk)
    assert abs(lhs - rhs) < 1e-14, (nn, lhs, rhs)
print(f'  J_{{-n}} = (-1)^n J_n ✓  (n=1..3, x={x_chk})')

# (c) 纽曼级数恒等式 J_{n+1}(x) = (2n/x)J_n(x) - J_{n-1}(x)
for xx in (0.7, 2.5, 8.1):
    for nn in (0, 1, 4):
        assert abs(sp.jv(nn + 1, xx) - (2 * nn / xx) * sp.jv(nn, xx) + sp.jv(nn - 1, xx)) < 1e-14
print('  递推 J_{n+1} = (2n/x)J_n - J_{n-1} ✓  (x=0.7/2.5/8.1, n=0/1/4)')

# (d) Wronskian: W{J_n, Y_n} = 2/(πx)
xx = 2.0
W = sp.jv(1, xx) * sp.yv(0, xx) - sp.jv(0, xx) * sp.yv(1, xx)  # = -W{J0,Y0} 按定义取号
W01 = sp.jv(0, xx) * sp.yv(1, xx) - sp.jv(1, xx) * sp.yv(0, xx)
assert abs(W01 + 2.0 / (np.pi * xx)) < 1e-14
print(f'  Wronskian W{{J0,Y0}} = -2/(πx) ✓  ({W01:.12f} vs {-2 / (np.pi * xx):.12f})')

# (e) 大参量渐近: J_n(x) ≈ √(2/πx)·cos(x - nπ/2 - π/4)
#     相对误差在余弦零点发散，改用包络归一化绝对误差；
#     首修正项 sin(χ)·(4n²-1)/(8x)，x=1e4、n≤4 时 ≤7.9e-4
x_big = 1.0e4
env = np.sqrt(2.0 / (np.pi * x_big))
err_J = []
for nn in range(5):
    asym = env * np.cos(x_big - nn * np.pi / 2 - np.pi / 4)
    err_J.append(abs(sp.jv(nn, x_big) - asym) / env)
err_J = max(err_J)
print(f'  J_n 渐近式最大归一化绝对差 = {err_J:.3e}  (x={x_big}, n=0..4)')
assert err_J < 1e-3

# H(2) 渐近: √(2/πx)·e^{-j(x - nπ/2 - π/4)}（即 e^{jωt} 下的外向波相位结构）
err_H = []
for nn in range(5):
    asym = env * cmath.exp(-1j * (x_big - nn * np.pi / 2 - np.pi / 4))
    err_H.append(abs(sp.hankel2(nn, x_big) - asym) / env)
err_H = max(err_H)
print(f'  H(2)_n 渐近式最大归一化绝对差 = {err_H:.3e}')
assert err_H < 1e-3

# (f) 柱面亥姆霍兹算子符号残差：ψ=J_n(kρρ)·cos(nφ)·cos(kz z)，
#     ∇²ψ + k²ψ ≡ 0，k² = kρ² + kz²（sympy 符号求导）
import sympy as sy
rho_s, phi_s, z_s = sy.symbols('rho phi z', positive=True, real=True)
kz_s = sy.symbols('kz', positive=True)
n_sym = 1
psi_s = sy.besselj(n_sym, k_rho * rho_s) * sy.cos(n_sym * phi_s) * sy.cos(kz_s * z_s)
lap = (sy.diff(rho_s * sy.diff(psi_s, rho_s), rho_s) / rho_s
       + sy.diff(psi_s, phi_s, 2) / rho_s ** 2 + sy.diff(psi_s, z_s, 2))
expr = sy.simplify((lap + (k_rho ** 2 + kz_s ** 2) * psi_s) / psi_s)
res_helm = abs(complex(expr.subs({rho_s: 1.3, phi_s: 0.7, z_s: 0.9, kz_s: 4.0})))
print(f'  柱面亥姆霍兹算子残差 = {res_helm:.3e}  (符号求导, 任意点)')
assert res_helm < 1e-12

# ============================================================
# 判决 2：Hankel 辐射方向（e^{jωt} 约定）—— 勘①的底本方向判据
# ============================================================
print('=' * 64)
print('判决2：Hankel 辐射方向（e^{jωt}：H(2) 外向 / H(1) 内向）')
print('=' * 64)
ks = np.linspace(10.0, 40.0, 121)
ph1 = np.unwrap(np.angle(sp.hankel1(0, ks)))
ph2 = np.unwrap(np.angle(sp.hankel2(0, ks)))
d1 = np.polyfit(ks, ph1, 1)[0]
d2 = np.polyfit(ks, ph2, 1)[0]
# 总场相位 ωt + φ(kρρ)=const：dφ/dkρ>0 → 相位面随 t 增大向 ρ 减小方向移动（内向）；
# dφ/dkρ<0 → 外向。渐近：H(1)~e^{+jkρρ}（内向），H(2)~e^{-jkρρ}（外向）。
print(f'  dφ(H(1))/dkρ = {d1:+.4f} (>0 → 内向),  dφ(H(2))/dkρ = {d2:+.4f} (<0 → 外向)')
assert d1 > 0.95 and d2 < -0.95
print('  e^{jωt} 约定：H(2) = 外向、H(1) = 内向 —— 底本 §5-1 方向标注与之相反（勘①）')

# ============================================================
# 判决 3：圆波导特征根谱（勘② 的数值基准）
# ============================================================
print('=' * 64)
print('判决3：圆波导特征根谱（TE: J_n\'=0 / TM: J_n=0）')
print('=' * 64)
# TM: J_n 的根
p_TM01 = sp.jn_zeros(0, 1)[0]
p_TM11 = sp.jn_zeros(1, 1)[0]
p_TM02 = sp.jn_zeros(0, 2)[1]
# TE: J_n' 的根
p_TE11 = sp.jnp_zeros(1, 1)[0]
p_TE21 = sp.jnp_zeros(2, 1)[0]
p_TE01 = sp.jnp_zeros(0, 1)[0]
print(f'  TE: p\'_11={p_TE11:.4f}  p\'_21={p_TE21:.4f}  p\'_01={p_TE01:.4f}')
print(f'  TM: p_01={p_TM01:.4f}  p_11={p_TM11:.4f}  p_02={p_TM02:.4f}')
assert abs(p_TE11 - 1.8412) < 5e-4          # 主模
assert abs(p_TE01 - 3.8317) < 5e-4
assert abs(p_TM01 - 2.4048) < 5e-4
assert abs(p_TM11 - 3.8317) < 5e-4          # J_1 首根 = J_0' 首根（递推恒等）
assert abs(p_TE21 - 3.0542) < 5e-4
assert abs(p_TM02 - 5.5201) < 5e-4
# 按截止频率排序（单模窗）
spectrum = sorted([
    ('TE11', p_TE11), ('TM01', p_TM01), ('TE21', p_TE21),
    ('TE01', p_TE01), ('TM11', p_TM11), ('TM02', p_TM02)], key=lambda t: t[1])
order = [s[0] for s in spectrum]
print(f'  截止排序: {" < ".join(order)}')
print(f'  注: TE01 与 TM11 截止简并于 3.8317（J_0\' = -J_1 恒等）')
assert order == ['TE11', 'TM01', 'TE21', 'TE01', 'TM11', 'TM02']
window = spectrum[1][1] / spectrum[0][1]
print(f'  单模窗比 fc(TM01)/fc(TE11) = {window:.4f}')
assert abs(window - 2.4048 / 1.8412) < 1e-3

# ============================================================
# 判决 4 + 勘③：圆波导导体壁衰减常数
# ============================================================
print('=' * 64)
print('判决4+勘③：圆波导 α_c（完整式含 √(1-(fc/f)²) vs 底本式缺因子）')
print('=' * 64)
a_wg = C_BK * p_TE11 / (2.0 * np.pi * 6.0e9)   # 取 TE11 截止 6 GHz → a
f_op = 16.0e9                                    # 高于 TE01 截止(12.48 GHz)与 TM01 截止(7.84 GHz)
Rs = np.sqrt(np.pi * f_op * MU0 / SIG_CU)
print(f'  圆波导 a = {a_wg * 1e3:.3f} mm (fc_TE11=6GHz), f=16GHz, Rs={Rs * 1e3:.3f} mΩ')
for label, p_nm, nn, kind in (('TE01', p_TE01, 0, 'TE'), ('TM01', p_TM01, 0, 'TM')):
    fc = p_nm * C_BK / (2.0 * np.pi * a_wg)
    eta = ETA0
    g = np.sqrt(1.0 - (fc / f_op) ** 2)
    if kind == 'TE':
        a_base = Rs / (a_wg * eta) * (1.0 + nn * nn / (p_nm ** 2 - nn * nn))
        a_full = a_base / g
    else:
        a_base = Rs / (a_wg * eta)
        a_full = a_base / g
    ratio = a_base / a_full
    print(f'  {label}: 完整式 {a_full * 8.686:.4f} dB/m, 底本式 {a_base * 8.686:.4f} dB/m,'
          f' 比值(底本/完整)=√(1-(fc/f)²)={ratio:.4f}')
    assert abs(ratio - g) < 1e-12
    assert abs(a_full / a_base - 1.0) > 0.02   # 缺因子造成 >2% 系统性偏差
print('  → 底本式系统性偏低：比值恒为 √(1-(fc/f)²)，越靠近截止偏差越大（勘③）')

# ============================================================
# 判决 5 + 勘④⑤：圆腔 TM010 的频率 / Q / 轴向场函数
# ============================================================
print('=' * 64)
print('判决5+勘④⑤：圆腔数值积分（频率系数、Q、轴向函数边界条件）')
print('=' * 64)
a_cv, d_cv = 0.05, 0.05   # 对称腔 a=d=5cm（Q 有简洁等价式可交叉验证）
# --- 频率：正确系数 f·a/c = p01/(2π) = 0.3827；底本两处公式各错各的 ---
# 腔段用 C_EXACT = 1/√(μ0ε0)（与储能积分同一套常数），保证谐振条件 ω=kr·c 严格自洽
C_EXACT = 1.0 / np.sqrt(MU0 * EPS0)
f010 = p_TM01 * C_EXACT / (2.0 * np.pi * a_cv)
coef_correct = p_TM01 / (2.0 * np.pi)
assert abs(f010 * a_cv / C_EXACT - coef_correct) < 1e-12
coef_53 = 1.203 / 2.0             # §5-3 式 f≈1.203c/(2a) → f·a/c
coef_57 = 1.203 / (2.0 * np.pi)   # §5-7 式 fc=1.203c/(2πa) → f·a/c
assert abs(coef_53 / coef_correct - np.pi / 2.0) < 2e-3   # §5-3 偏高 π/2 倍
assert abs(coef_57 / coef_correct - 0.5) < 2e-3           # §5-7 偏低一半
print(f'  正确 f = p01·c/(2πa): f·a/c = {coef_correct:.4f}, a=5cm → f010 = {f010 / 1e9:.4f} GHz ✓')
print(f'  底本 §5-3「1.203c/(2a)」→ f·a/c = {coef_53:.4f} = 正确值×π/2（偏高 57%）✗')
print(f'  底本 §5-7「1.203c/(2πa)」→ f·a/c = {coef_57:.4f} = 正确值÷2（偏低 50%）✗')

# --- Q：从场严格积分。TM010(kz=0): Ez=E0·J0(krρ), Eρ=0, |Hφ|=(ωεE0/kr)·J1(krρ) ---
k_r = p_TM01 / a_cv
omega = 2.0 * np.pi * f010
Rs_cv = np.sqrt(np.pi * f010 * MU0 / SIG_CU)
delta_cv = 1.0 / (SIG_CU * Rs_cv)                # = √(2/(ωμσ))
J1p = float(sp.jv(1, p_TM01))
E0 = 1.0
# 解析径向积分：∫0^a J0²(krρ)ρdρ = (a²/2)J1²(p)；n=1 时 ∫J1²ρdρ 亦化简为 (a²/2)J1²(p)
intJ0sq = 0.5 * a_cv**2 * J1p**2
intJ1sq = 0.5 * a_cv**2 * J1p**2
We = 0.5 * EPS0 * E0**2 * intJ0sq * 2.0 * np.pi * d_cv   # 峰值电能 (ε/2)∫|E|²dV（Eρ=0）
Hcoef = omega * EPS0 * E0 / k_r                          # |Hφ| = Hcoef·J1(krρ)
Wm = 0.5 * MU0 * Hcoef**2 * intJ1sq * 2.0 * np.pi * d_cv
assert abs(Wm / We - 1.0) < 1e-10               # 谐振自洽：峰值电能=峰值磁能
# 壁损 = 侧壁 + 两端盖（Hφ 在端盖上也是切向分量，端盖绝不能漏）
P_side = 0.5 * Rs_cv * (Hcoef * J1p)**2 * 2.0 * np.pi * a_cv * d_cv
P_ends = Rs_cv * Hcoef**2 * 2.0 * np.pi * intJ1sq        # 2×(Rs/2)∫|Hφ|²dA
Ploss = P_side + P_ends
Q_num = omega * We / Ploss
Q_form = p_TM01 * ETA0 * d_cv / (2.0 * Rs_cv * (a_cv + d_cv))   # 解析式
Q_sym = a_cv / (2.0 * delta_cv)                                 # a=d 时的等价形式
Q_base = 2.05 * a_cv / delta_cv                                 # 底本「Q≈2.05a/δs」
Q_base_print = a_cv * SIG_CU / 2.0   # 底本印刷式分母含 Rs·δs=1/σ → 化简为 aσ/2
print(f'  场积分: W = {We:.4e} J (Wm/We = {Wm / We:.10f}), Ploss = {Ploss:.4e} W (端盖占 {P_ends / Ploss * 100:.1f}%)')
print(f'  Q_num = {Q_num:,.0f}; 解析式 p01·η·d/(2Rs(a+d)) = {Q_form:,.0f}; a=d 等价式 a/(2δs) = {Q_sym:,.0f} ✓')
print(f'  底本「Q≈2.05a/δs」= {Q_base:,.0f}（偏大 {Q_base / Q_form:.2f}×，正确系数 0.5 而非 2.05）✗')
print(f'  底本印刷式（分母 Rs·δs）化简 → aσ/2 = {Q_base_print:.3e} [单位 S，量纲崩坏] ✗')
assert abs(Q_num / Q_form - 1.0) < 1e-9
assert abs(Q_form / Q_sym - 1.0) < 2e-3
assert abs(Q_num / Q_base - 1.0) > 0.5           # 底本系数式偏差 >50%

# --- 轴向场函数：端盖切向 E 边界审查（勘④ 的精确边界） ---
# TM（底本 cos）: Ez 是法向分量不受端盖约束，切向 E_t ∝ ∇tEz·sin(kz z) → z=0,d 为零 ✓ 底本正确
# TE（底本 sin）: E_t ∝ ẑ×∇tHz·cos(kz z) → z=0 处 ∝1 ≠ 0 ✗；应为 Hz ∝ cos(kz z)
te_base_end = abs(np.cos(0.0))     # 底本 TE sin 型：端盖切向 E ∝ cos(0)
te_fixed_end = abs(np.sin(0.0))    # 修正 TE cos 型：端盖切向 E ∝ sin(0)
tm_end = abs(np.sin(0.0))          # TM cos 型：切向 E ∝ sin(0)
print(f'  端盖切向 E: TE 底本 sin 型 ∝ cos(0) = {te_base_end:.0f} ✗; 修正 cos 型 ∝ sin(0) = {te_fixed_end:.0f} ✓; TM cos 型 ∝ {tm_end:.0f} ✓')
print('  勘④边界：仅 TE 轴向函数错（sin→cos），TM 的 cos 正确。')
assert te_base_end == 1.0 and te_fixed_end < 1e-15 and tm_end < 1e-15

# ============================================================
# 判决 6 + 勘⑥：耦合模定向耦合器（sin²(CL) 功率交换）
# ============================================================
print('=' * 64)
print('判决6+勘⑥：定向耦合器功率交换（L_c/2 处仅 50%，非"完全转移"）')
print('=' * 64)
C_cp = 1.0
# da1/dz = -jβ a1 + jC a2; da2/dz = -jβ a2 + jC a1（同步 β1=β2=β）
beta_cp = 5.0
M = np.array([[-1j * beta_cp, 1j * C_cp], [1j * C_cp, -1j * beta_cp]])
Lc = np.pi / (2.0 * C_cp)
Ms = np.linspace(0.0, 1.5 * Lc, 301)
P1 = np.empty_like(Ms)
P2 = np.empty_like(Ms)
for i, L in enumerate(Ms):
    # 矩阵指数解析式（同步耦合）: a2(L) = j sin(CL) e^{-jβL} a1(0)
    a2 = 1j * np.sin(C_cp * L) * np.exp(-1j * beta_cp * L)
    a1 = np.cos(C_cp * L) * np.exp(-1j * beta_cp * L)
    P1[i] = abs(a1) ** 2
    P2[i] = abs(a2) ** 2
# 与数值矩阵指数交叉验证
from scipy.linalg import expm
a_num = expm(M * Lc) @ np.array([1.0, 0.0])
assert abs(abs(a_num[1]) ** 2 - 1.0) < 1e-10    # L=Lc 完全转移（数值矩阵指数）
assert abs(P2[np.argmin(abs(Ms - Lc))] - 1.0) < 1e-3
p_half = np.sin(C_cp * Lc / 2.0) ** 2
p_quarter = np.sin(C_cp * Lc / 4.0) ** 2
print(f'  P2(L_c)=sin²(π/2)={P2[np.argmin(abs(Ms - Lc))]:.6f} (完全转移 ✓)')
print(f'  P2(L_c/2)=sin²(π/4)={p_half:.6f} —— 底本称此处"完全转移" ✗（实际 50%）')
print(f'  P2(L_c/4)=sin²(π/8)={p_quarter:.6f} (弱耦合小量近似 (π/2)(L/Lc)²={np.pi / 2 * 0.25 ** 2:.4f})')
assert abs(p_half - 0.5) < 1e-12
assert abs(P1 + P2 - 1.0).max() < 1e-12         # 功率守恒

# ============================================================
# 附加判决：介质杆 LP01 特征方程（单模条件 V<2.405 的由来）
# ============================================================
print('=' * 64)
print('附加：介质杆 LP01 特征方程数值根 = J_0 首根 2.4048')
print('=' * 64)
# LP01: uJ1(u)/J0(u) = wK1(w)/K0(w)；kve = e^w·K 缩放版，大 w 不下溢
def lp01_f(u, V):
    w2 = V * V - u * u
    if w2 <= 0.0:
        return 1e6
    w = np.sqrt(w2)
    return u * sp.jv(1, u) / sp.jv(0, u) - w * sp.kve(1, w) / sp.kve(0, w)
V_scan = np.linspace(1.2, 6.0, 49)
roots_lp = []
for V in V_scan:
    try:
        r = brentq(lp01_f, 1e-6, p_TM01 - 1e-9, args=(V,))
        roots_lp.append(r)
    except ValueError:
        roots_lp.append(np.nan)
roots_lp = np.array(roots_lp)
# V→∞ 渐近：在大 V=1e4 直接求根（u→p01⁻，差 ≈ p01/V ≈ 2.4e-4）
r_inf = brentq(lp01_f, 1e-6, p_TM01 - 1e-9, args=(1e4,))
print(f'  LP01 根随 V 单调上升（V=1.2: {roots_lp[0]:.4f} → V=6: {roots_lp[-1]:.4f}），V=1e4 时 u = {r_inf:.4f} → p_01 = {p_TM01:.4f}')
assert abs(r_inf - p_TM01) < 2e-3
assert np.all(np.diff(roots_lp[~np.isnan(roots_lp)]) > 0)   # 单调性

# 单模窗口的真实检验：LP11（HE21 族）方程 J1/(u·J2) = K1/(w·K2)，截止于 J0(u)=0 → V_c = p01
def lp11_f(u, V):
    w2 = V * V - u * u
    if w2 <= 0.0:
        return -1e6
    w = np.sqrt(w2)
    lhs = sp.jv(1, u) / (u * sp.jv(2, u))
    if w < 1e-9:                       # w→0 极限：K1/(wK2) → 1/2
        return lhs - 0.5
    return lhs - sp.kve(1, w) / (w * sp.kve(2, w))
r_lp11 = brentq(lp11_f, p_TM01 + 1e-6, 2.5 - 1e-6, args=(2.5,))   # V=2.5>2.405：根存在（在 p01 与 V 之间）
try:
    brentq(lp11_f, 1e-6, 2.3 - 1e-6, args=(2.3,))                 # V=2.3<2.405：不应有根
    lp11_below_exists = True
except ValueError:
    lp11_below_exists = False
assert not lp11_below_exists
print(f'  LP11: V=2.5（>2.405）有根 u = {r_lp11:.4f}；V=2.3（<2.405）无根 → 单模条件 V < 2.405 ✓')

# ============================================================
# 配图
# ============================================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
tag = 'Harrington ch5 精读判决（e^{jωt} 口径）'

# 图1：贝塞尔/纽曼函数 + 圆波导特征根标注
fig, ax = plt.subplots(figsize=(10, 5.5))
xx = np.linspace(0.05, 9.0, 1200)
ax.plot(xx, sp.jv(0, xx), label='$J_0$', lw=1.8)
ax.plot(xx, sp.jv(1, xx), label='$J_1$', lw=1.8)
ax.plot(xx, sp.yv(0, xx), '--', label='$N_0$（原点奇异）', lw=1.4)
roots_mark = [
    (p_TE11, 'TE$_{11}$ 主模\n$p\'_{11}=1.841$', 'g'),
    (p_TM01, 'TM$_{01}$\n$p_{01}=2.405$', 'r'),
    (p_TE21, 'TE$_{21}$\n$p\'_{21}=3.054$', 'm'),
    (p_TE01, 'TE$_{01}$=$J_0\'$首根\n$p\'_{01}=3.832$\n(=$J_1$首根)', 'b'),
    (p_TM02, 'TM$_{02}$\n$p_{02}=5.520$', 'c'),
]
for xv, lab, c in roots_mark:
    ax.axvline(xv, color=c, alpha=0.5, lw=1.2)
    ax.annotate(lab, xy=(xv, 1.02), xytext=(xv, 1.18), ha='center', fontsize=8, color=c)
ax.set_ylim(-1.4, 1.6)
ax.axhline(0, color='k', lw=0.5)
ax.set_xlabel('$x = k_\\rho \\rho$')
ax.set_title(f'圆波导特征根谱：TE 取 $J_n\'$ 的根、TM 取 $J_n$ 的根 —— {tag}')
ax.legend(loc='lower right')
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_bessel_roots.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_bessel_roots.png'), dpi=110)
plt.close(fig)

# 图2：圆波导衰减——完整式 vs 底本式（缺 √(1-(fc/f)²) 因子）
fig, ax = plt.subplots(figsize=(10, 5.5))
fs = np.linspace(6.6e9, 18.0e9, 240)
for kind, p_nm, nn, c in (('TE01', p_TE01, 0, 'b'), ('TM01', p_TM01, 0, 'r')):
    fc = p_nm * C_BK / (2.0 * np.pi * a_wg)
    above = fs > fc                              # 截止以下模式凋落，不画
    g = np.sqrt(1.0 - (fc / fs[above]) ** 2)
    Rs_f = np.sqrt(np.pi * fs[above] * MU0 / SIG_CU)
    a_b = Rs_f / (a_wg * ETA0) * (1.0 + nn * nn / (p_nm ** 2 - nn * nn))
    ax.plot(fs[above] / 1e9, a_b / g * 8.686, color=c, lw=2.0,
            label=f'{kind} 完整式（含 $1/\\sqrt{{1-(f_c/f)^2}}$, fc={fc / 1e9:.2f} GHz）')
    ax.plot(fs[above] / 1e9, a_b * 8.686, '--', color=c, lw=1.6, label=f'{kind} 底本式（缺因子）')
ax.annotate('勘③：底本式系统性偏低，\n越靠近截止偏差越大',
            xy=(13.5, 0.12), fontsize=10, color='k')
ax.set_xlabel('频率 (GHz)   [圆波导 a=%.2f mm, fc(TE11)=6 GHz, 铜壁]' % (a_wg * 1e3))
ax.set_ylabel('$\\alpha_c$ (dB/m)')
ax.set_title(f'圆波导壁衰减常数：完整式与底本式对照 —— {tag}')
ax.legend(fontsize=9)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_attenuation.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_attenuation.png'), dpi=110)
plt.close(fig)

# 图3：定向耦合器功率交换 + LP01 特征方程
fig, axes = plt.subplots(1, 2, figsize=(11, 5.0))
ax = axes[0]
ax.plot(Ms / Lc, P2, lw=2.0, color='tab:blue', label='$P_2/P_1=\\sin^2(CL)$')
ax.axvline(1.0, color='g', ls=':', lw=1.5)
ax.axvline(0.5, color='r', ls=':', lw=1.5)
ax.annotate('$L=L_c$: 完全转移 ✓', xy=(1.0, 1.0), xytext=(0.72, 0.80), fontsize=9, color='g')
ax.annotate('$L=L_c/2$: 仅 50%\n（底本"完全转移"✗）', xy=(0.5, 0.5), xytext=(0.08, 0.62), fontsize=9, color='r')
ax.set_xlabel('$L/L_c$')
ax.set_ylabel('$P_2/P_1$')
ax.set_title(f'同步耦合功率交换 —— {tag}')
ax.legend()
ax.grid(alpha=0.3)
ax = axes[1]
ax.plot(V_scan, roots_lp, 'o-', ms=3, lw=1.4, color='tab:purple', label='LP$_{01}$ 数值根 $u(V)$')
ax.axhline(p_TM01, color='r', ls='--', lw=1.2)
ax.axvline(2.405, color='g', ls='--', lw=1.2)
ax.annotate('$u \\to p_{01}=2.4048$（$V\\to\\infty$）', xy=(4.0, p_TM01), xytext=(3.0, 2.0), fontsize=9, color='r')
ax.annotate('$V=2.405$: 单模上限', xy=(2.405, 1.0), xytext=(2.6, 0.6), fontsize=9, color='g')
ax.set_xlabel('归一化频率 $V$')
ax.set_ylabel('$u$')
ax.set_title(f'介质杆 LP$_{{01}}$ 特征方程（{tag}）')
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_coupling_fiber.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch05_coupling_fiber.png'), dpi=110)
plt.close(fig)

print('=' * 64)
print('全部断言通过，3 张图已输出到 ../figures/')
print('=' * 64)

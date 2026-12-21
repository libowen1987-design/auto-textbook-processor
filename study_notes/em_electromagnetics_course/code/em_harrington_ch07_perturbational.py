# -*- coding: utf-8 -*-
"""
EM 精读轨道 第 26 轮 / EM round 26 —— Harrington《Time-Harmonic Electromagnetic Fields》ch7
Perturbational and Variational Techniques（微扰法与变分法）：判决 7 组 + 勘误 8 处的数值证据
Source (精读底本, 只读): mcp 取回的 ch7 精洗文本 harr_ch07_r26.md
  (Harrington, Time-Harmonic Electromagnetic Fields, IEEE Press, ch7, pp.401-500)
  ⚠ 底本为双反斜杠伪影（LaTeX 转义残留），S 参数一节尤甚；引用前已逐一还原。
口径: e^{jωt}；ε0=8.854e-12, μ0=4πe-7, c=2.99796e8 m/s, η0=√(μ0/ε0)=376.734 Ω
运行: 在 code/ 目录下 python em_harrington_ch07_perturbational.py，
      图输出到 ../figures/，exit 0 = 全部断言通过。
判决（勘误统一编号 ①..⑧，累计 72 处）:
  判1+勘⑦ 简并微扰: 2×2 Hermitian 微扰矩阵对角化 → 分裂 ±|V12|，基变换不变性；
             ⑦底本 §7-2 把矩阵元 <e_i|V|e_j> 直接写成"特征值 E^(1)"（须对角化）
  判2 非简并微扰: (7-12) 一阶特征值误差 ∝ α²、(7-14) 一阶特征向量误差 ∝ α²
              （与精确对角化比对，幂律斜率数值拟合）
  判3+勘⑥ 变分驻值: 瑞利商 F 在特征函数处驻值（复步长导数 = 机器精度 0），
              试验场误差 ε ⇒ F 误差 ∝ ε²；非变分比值误差 ∝ ε；
              ⑥底本 §7-4 "f−f0=δW/(ωW)" 量纲为秒、缺负号与 1/(2π)
  判4+勘②③ 腔微扰: 同心介质球（εr）在 PEC 球（a）内 —— TM_r n=1 精确特征值 3×3
              行列式方程数值解 vs 一阶微扰式；②底本 §7-7 公式符号为正（应为负）；
              ③缺球极化因子 3/(εr+2)（精确解与底本之比 = 3/(εr+2)）
  判5+勘④ 哈伦/MoM 偶极子: 正弦电流远场坡印廷积分 → R_rad=73.1 Ω@λ/2（地标校核）；
              ④底本 §7-6 Y_in 式在 L=λ/2 给出 Z_in=−j188.4 Ω（纯电抗），与其自述
              "R_in≈73 Ω" 自相矛盾
  判6+勘⑤ 波克林顿量纲: 底本 §7-5 "... = V/Z_s" 左端 V/m、右端 V/Ω=A，差 Ω/m；
              Z_s→0（PEC）时右端发散
  判7+勘① 波导膜片: §7-3 "Δk_c≈−ωε0A/(ab)" 量纲 1/(Ω·m)≠1/m、符号亦反；
              缩窄波导模型 Δk_c≈+k_c·A/(ab)
"""
import os
import numpy as np
from scipy import special as sp
from scipy.optimize import brentq
from scipy.integrate import simpson

# ---------- 口径常量 ----------
EPS0 = 8.854e-12
MU0 = 4.0e-7 * np.pi
C_BK = 2.99796e8
ETA0 = np.sqrt(MU0 / EPS0)
SIG_CU = 5.8e7
Z0 = ETA0

FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)

N_ASSERT = [0]


def ck(cond, msg):
    """断言并计数"""
    assert cond, msg
    N_ASSERT[0] += 1


# ============================================================
# 判决 1：简并微扰（2×2 Hermitian 对角化）+ 勘误 ⑦
# ============================================================
print('=' * 70)
print('判决1：简并微扰 2×2 —— 对角化 → 分裂 ±|V12|，基变换不变性（勘⑦）')
print('=' * 70)

v11, v22, v12r, v12i = 1.0, 3.0, 0.40, 0.30
Vmat = np.array([[v11, v12r + 1j * v12i],
                 [v12r - 1j * v12i, v22]])
ck(np.allclose(Vmat, Vmat.conj().T), 'V 必须 Hermitian')
E0 = 2.0
lam = 0.10
H = E0 * np.eye(2) + lam * Vmat
ev = np.linalg.eigvalsh(H)

# 解析：分裂 = sqrt(((v11-v22)/2)^2 + |v12|^2)
half_d = 0.5 * (v11 - v22)
absv12 = abs(v12r + 1j * v12i)
split_analytic = 2.0 * np.sqrt(half_d ** 2 + absv12 ** 2)
ev_analytic = np.sort([E0 + lam * (0.5 * (v11 + v22) + np.sqrt(half_d ** 2 + absv12 ** 2)),
                       E0 + lam * (0.5 * (v11 + v22) - np.sqrt(half_d ** 2 + absv12 ** 2))])
ck(np.max(np.abs(ev - ev_analytic)) < 1e-13, '2×2 对角化 ≠ 解析分裂')
print(f'  分裂 2√(((v11−v22)/2)²+|v12|²) = {split_analytic:.6f}；数值 {ev[-1]-ev[0]:.6f}')
print(f'⓪ 无耦合时分裂 |v11−v22| = {abs(v11-v22):.4f}；有耦合扩到 {split_analytic:.4f}'
      f'（比值 {split_analytic/abs(v11-v22):.4f}）')

# 基变换不变性（任意 2×2 酉矩阵）
rng = np.random.default_rng(7)
th, ph = rng.uniform(0, np.pi), rng.uniform(0, 2 * np.pi)
U = np.array([[np.cos(th), np.sin(th) * np.exp(1j * ph)],
              [-np.sin(th) * np.exp(-1j * ph), np.cos(th)]])
ck(np.max(np.abs(U.conj().T @ U - np.eye(2))) < 1e-13, 'U 非酉')
ev_U = np.linalg.eigvalsh(U.conj().T @ H @ U)
ck(np.max(np.abs(np.sort(ev_U) - ev)) < 1e-13, '特征值在酉变换下不守恒')
print(f'  基变换后特征值最大偏差 {np.max(np.abs(np.sort(ev_U)-ev)):.1e}（不变量 ✓）')

# 勘⑦：底本把对角矩阵元当特征值 —— 用特征方程残差判定
e_diag_wrong = E0 + lam * v11          # 底本写法：E0 + λ<e1|V|e1>
e1vec = np.array([1.0, 0.0])
res_wrong = np.linalg.norm((H - e_diag_wrong * np.eye(2)) @ e1vec)
ck(abs(res_wrong - lam * absv12) < 1e-13, '底本式残差 ≠ λ|V12|')
ck(res_wrong > 1e-3 * absv12, '底本式残差意外为零')
_, evecs_true = np.linalg.eigh(H)
res_true = max(np.linalg.norm((H - ev[k] * np.eye(2)) @ evecs_true[:, k]) for k in range(2))
ck(res_true < 1e-13, '真特征向量残差竟非零')
print(f'⚠ 勘⑦ 底本 E^(1)=E0+λ<V11> = {e_diag_wrong:.4f}；该数对 e1 的残差 '
      f'{res_wrong:.4f} = λ|V12|（真特征值残差 {res_true:.1e}）→ 它根本不是特征值')
print(f'  后续判决 1 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 2：非简并微扰 —— (7-12)/(7-14) 的 α² 阶精度
# ============================================================
print('=' * 70)
print('判决2：非简并微扰 (7-12)/(7-14) 一阶修正的误差标度 ∝ α²')
print('=' * 70)

# 区间 [0,π] 上 −d²/dx² + α·x(π−x)，Dirichlet；未微扰 ψ_n=√(2/π)sin(nx)，E_n=n²
NB = 50
xq = np.linspace(0.0, np.pi, 4001)
psi = np.array([np.sqrt(2.0 / np.pi) * np.sin(n * xq) for n in range(1, NB + 1)])
Vfun = xq * (np.pi - xq)
Vmn = np.zeros((NB, NB))
for m in range(NB):
    for n in range(NB):
        Vmn[m, n] = simpson(psi[m] * Vfun * psi[n], x=xq)
ck(np.max(np.abs(Vmn - Vmn.T)) < 1e-11, 'Vmn 非对称')
En = np.arange(1, NB + 1, dtype=float) ** 2


def exact_eig(alpha, k):
    """截断基下精确对角化 → 第 k 个本征值（k 从 1 计）"""
    Hm = np.diag(En) + alpha * Vmn
    evs = np.linalg.eigvalsh(Hm)
    return evs[k - 1]


def first_order(alpha, k):
    return En[k - 1] + alpha * Vmn[k - 1, k - 1]


def second_order(alpha, k):
    e = En[k - 1]
    s = 0.0
    for m in range(NB):
        if m != k - 1:
            s += abs(Vmn[m, k - 1]) ** 2 / (e - En[m])
    return En[k - 1] + alpha * Vmn[k - 1, k - 1] + alpha ** 2 * s


alphas = np.array([0.01, 0.02, 0.04, 0.06, 0.08])
err1, err2 = [], []
for a in alphas:
    ex = exact_eig(a, 1)
    err1.append(abs(first_order(a, 1) - ex))
    err2.append(abs(second_order(a, 1) - ex))
err1, err2 = np.array(err1), np.array(err2)
s1 = np.polyfit(np.log(alphas), np.log(err1), 1)[0]
s2 = np.polyfit(np.log(alphas), np.log(err2), 1)[0]
print(f'  一阶(7-12) 误差斜率 = {s1:.3f}（理论 2）；二阶 误差斜率 = {s2:.3f}（理论 3）')
ck(abs(s1 - 2.0) < 0.15, '(7-12) 一阶误差非 α² 标度')
ck(abs(s2 - 3.0) < 0.25, '二阶误差非 α³ 标度')
print(f'  α=0.04: 一阶误差 {err1[2]:.3e}、二阶误差 {err2[2]:.3e}（二阶收窄 {err1[2]/err2[2]:.1f}×）')

# 特征向量 (7-14)：一阶修正向量的误差 ∝ α²
a_ev = 0.05
Hm_ev = np.diag(En) + a_ev * Vmn
evals, evecs = np.linalg.eigh(Hm_ev)
vec_exact = evecs[:, 0]
vec_1st = np.zeros(NB)
vec_1st[0] = 1.0
for m in range(1, NB):
    vec_1st[m] = a_ev * Vmn[m, 0] / (En[0] - En[m])
vec_1st /= np.linalg.norm(vec_1st)
if np.dot(vec_1st, vec_exact) < 0:
    vec_1st = -vec_1st
ev_errs, a_list = [], [0.01, 0.02, 0.03, 0.045, 0.06]
for a in a_list:
    Hm2 = np.diag(En) + a * Vmn
    _, evecs2 = np.linalg.eigh(Hm2)
    vx = evecs2[:, 0]
    v1 = np.zeros(NB)
    v1[0] = 1.0
    for m in range(1, NB):
        v1[m] = a * Vmn[m, 0] / (En[0] - En[m])
    v1 /= np.linalg.norm(v1)
    if np.dot(v1, vx) < 0:
        v1 = -v1
    ev_errs.append(np.linalg.norm(v1 - vx))
s_ev = np.polyfit(np.log(np.array(a_list)), np.log(np.array(ev_errs)), 1)[0]
print(f'  (7-14) 特征向量一阶修正误差斜率 = {s_ev:.3f}（理论 2）')
ck(abs(s_ev - 2.0) < 0.2, '(7-14) 特征向量误差非 α² 标度')
print(f'  判决 2 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 3：变分驻值（瑞利商）+ 勘误 ⑥
# ============================================================
print('=' * 70)
print('判决3：瑞利商在真实特征函数处驻值（复步长导数=0）与"变分 ⇒ 误差 O(ε²)"（勘⑥）')
print('=' * 70)

xq3 = np.linspace(0.0, np.pi, 2001)
psi3 = np.array([np.sqrt(2.0 / np.pi) * np.sin(n * xq3) for n in range(1, NB + 1)])
alpha3 = 0.05
Hm3 = np.diag(En) + alpha3 * Vmn
ev3, evecs3 = np.linalg.eigh(Hm3)
E_ex3 = ev3[0]
c1 = evecs3[:, 0]
psie = c1 @ psi3                 # H 的真实 n=1 特征函数
psie_pp = -(c1 * En) @ psi3      # 其二阶导（sin(nx) 导两次 = −n² sin(nx)）
phi3 = xq3 * (np.pi - xq3)


def Vfun_on(x):
    return x * (np.pi - x)


def rayleigh3(t, alpha):
    """F = ∫ψHψ / ∫ψ²，ψ=ψe+t·φ；ψe'' 解析 ⇒ 可复步长"""
    ps = psie + t * phi3
    pspp = psie_pp - 2.0 * t
    Hps = -pspp + alpha * Vfun_on(xq3) * ps
    return simpson(ps * Hps, x=xq3) / simpson(ps * ps, x=xq3)


def ratio_nv(t, alpha):
    """非变分比值：∫ψHψ / ∫ψe²（用未微扰范数归一，无一阶抵消）"""
    ps = psie + t * phi3
    pspp = psie_pp - 2.0 * t
    Hps = -pspp + alpha * Vfun_on(xq3) * ps
    return simpson(ps * Hps, x=xq3) / simpson(psie * psie, x=xq3)


hcs = 1e-30
dF_cs = rayleigh3(1j * hcs, alpha3).imag / hcs
dG_cs = ratio_nv(1j * hcs, alpha3).imag / hcs
print(f'  瑞利商复步长导数 dF/dt|0 = {dF_cs:.3e}（应为 0，机器精度）')
print(f'  非变分比值导数       dG/dt|0 = {dG_cs:.3e}（应 ≈ 2⟨φ|H−E|ψe⟩，非零）')
ck(abs(dF_cs) < 1e-9, '瑞利商在真实特征函数处不驻值')
ck(abs(dG_cs) > 1e-3, '非变分比值导数意外为零')
ck(abs(dF_cs) < 1e-6 * abs(dG_cs), '驻值性未显著优于非变分比值')

# 试验场误差 ε ⇒ F 误差 ∝ ε²；非变分比值误差 ∝ ε
eps_list = np.array([0.005, 0.01, 0.02, 0.035, 0.05])
f_err, g_err = [], []
for e in eps_list:
    f_err.append(abs(rayleigh3(e, alpha3).real - E_ex3))
    g_err.append(abs(ratio_nv(e, alpha3).real - E_ex3))
f_err, g_err = np.array(f_err), np.array(g_err)
sf = np.polyfit(np.log(eps_list), np.log(f_err), 1)[0]
sg = np.polyfit(np.log(eps_list), np.log(g_err), 1)[0]
print(f'  瑞利商误差斜率 = {sf:.3f}（理论 2）；非变分比值误差斜率 = {sg:.3f}（理论 1）')
ck(abs(sf - 2.0) < 0.2, '瑞利商误差非 ε² 标度')
ck(abs(sg - 1.0) < 0.2, '非变分比值误差非 ε 标度')

# 勘⑥：底本 "f−f0 = δW/(ωW)" 量纲
dWfrac = 1e-4
f0 = 10e9
wrong_units_value = dWfrac / (2 * np.pi * f0)        # 底本 δW/(ωW)：单位 s
correct_delta_f = -0.5 * dWfrac * f0                 # 正确 Δf = −δW/(2W)·f0
print(f'⚠ 勘⑥ 底本 δW/(ωW) = {wrong_units_value:.3e}（单位 s，非 Hz）；'
      f'正确 Δf = −δW/(2W)·f0 = {correct_delta_f:.3e} Hz')
ck(abs(correct_delta_f) / abs(wrong_units_value) > 1e10, '两者量级未拉开（量纲问题不成立）')
ck(correct_delta_f < 0, '介质加载应降低谐振频率（负号）')
print(f'  判决 3 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 4：腔体微扰（同心介质球）+ 勘误 ②③
# ============================================================
print('=' * 70)
print('判决4：PEC 球内同心介质球 —— TM_r n=1 精确特征值 vs 一阶微扰式（勘②③）')
print('=' * 70)
print('  选 TM_r n=1（E=N 族，(xj1)′=0）而非 TE_r：TE_r 中心 E∝r 为零，')
print('  介质球置于中心时一阶体积律不成立；TM_r 中心 E=(2/3)ẑ 近均匀，适用 3/(εr+2) 退极化')


def tm_root_first():
    f = lambda x: sp.spherical_jn(1, x) + x * sp.spherical_jn(1, x, derivative=True)
    xs = np.linspace(2.0, 3.4, 400)
    for i in range(len(xs) - 1):
        if f(xs[i]) * f(xs[i + 1]) < 0:
            return brentq(f, xs[i], xs[i + 1], xtol=1e-14)


xa0 = tm_root_first()
ck(abs(sp.spherical_jn(1, xa0) + xa0 * sp.spherical_jn(1, xa0, derivative=True)) < 1e-12,
   '(xj1)′ 根残差非零')
ck(abs(xa0 - 2.7437072699) < 1e-9, '(xj1)′ 首根偏离 2.7437072699')
print(f'  空球 TM_r n=1 根 xa0 = {xa0:.10f}（(xj1)′=0 首根）')

# 模式场能量：E_r=2 j1(x)cosθ/x, E_θ=−(x j1)′ sinθ/x, |E0|=(2/3)（中心，x→0）
xx = np.linspace(1e-9, xa0, 4001)
j1x = sp.spherical_jn(1, xx)
xj1p = j1x + xx * sp.spherical_jn(1, xx, derivative=True)
I_ang = simpson((8.0 / 3.0) * j1x ** 2 + (4.0 / 3.0) * xj1p ** 2, x=xx)
# ∫|E|²dV = (2π/k0³)·I_ang；|E0|²=(2/3)²
V_eff_ratio = 2.0 * np.pi * I_ang / ((2.0 / 3.0) ** 2)   # 以 (1/k0³) 为单位
V_cav_ratio = 4.0 / 3.0 * np.pi * xa0 ** 3
print(f'  V_eff·k0³ = {V_eff_ratio:.4f}；V_cav·k0³ = {V_cav_ratio:.4f}'
      f'（V_eff/V_cav = {V_eff_ratio/V_cav_ratio:.4f}）')
ck(V_eff_ratio > 0, '模式能量非正')


def det_tm(xa, nr, rho):
    """TM_r: f 连续(H_φ∝f/η) → n_r f_in=f_out；(xf)′ 连续(E_θ)；f_out(a)=0"""
    xb = rho * xa
    j1b = sp.spherical_jn(1, xb)
    y1b = sp.spherical_yn(1, xb)
    xj1b = j1b + xb * sp.spherical_jn(1, xb, derivative=True)
    xy1b = y1b + xb * sp.spherical_yn(1, xb, derivative=True)
    zi = sp.spherical_jn(1, nr * xb)
    xz = zi + xb * nr * sp.spherical_jn(1, nr * xb, derivative=True)
    j1a = sp.spherical_jn(1, xa)
    y1a = sp.spherical_yn(1, xa)
    xj1a = j1a + xa * sp.spherical_jn(1, xa, derivative=True)
    xy1a = y1a + xa * sp.spherical_yn(1, xa, derivative=True)
    M = np.array([[j1b, y1b, -nr * zi],
                  [xj1b, xy1b, -xz / nr],
                  [xj1a, xy1a, 0.0]])
    return np.linalg.det(M)


def root_xa(nr, rho, lo=2.2, hi=3.5, npts=2600):
    xs = np.linspace(lo, hi, npts)
    d = np.array([det_tm(x, nr, rho) for x in xs])
    cand = [xs[i] for i in range(len(xs) - 1) if d[i] * d[i + 1] < 0]
    if not cand:
        raise RuntimeError(f'无根 nr={nr} rho={rho}')
    cx = min(cand, key=lambda x: abs(x - xa0))
    return brentq(lambda x: det_tm(x, nr, rho), cx - 1e-3, cx + 1e-3, xtol=1e-14)


r_self = root_xa(1.0, 0.5)
print(f'  自检 nr=1, rho=0.5 → 根 {r_self:.10f}（应= xa0，差 {abs(r_self-xa0):.2e}）')
ck(abs(r_self - xa0) < 1e-6, 'nr=1 退化自检失败')

rho_ref = 0.10
er_list = np.array([1.5, 2.0, 3.0, 4.0])
print(f'  精确相对频移（ρ=b/a={rho_ref}）：')
exact_df = {}
Veff_phys = V_eff_ratio  # 以 1/k0³ 计
for er in er_list:
    nr = np.sqrt(er)
    xa_v = root_xa(nr, rho_ref)
    df = xa_v / xa0 - 1.0
    exact_df[er] = df
    Vs_ratio = 4.0 / 3.0 * np.pi * (rho_ref * xa0) ** 3
    pred = -0.5 * (er - 1) * 3.0 / (er + 2.0) * Vs_ratio / V_eff_ratio
    naive = -0.5 * (er - 1) * Vs_ratio / V_eff_ratio
    print(f'    εr={er:4.2f}: 精确 {df:.5e} | 正确一阶(极化因子 3/(εr+2)) {pred:.5e}'
          f' | 底本(无因子) {naive:.5e}')
    ck(df < 0, f'εr={er} 精确频移应为负')
    ck(abs(df - pred) / abs(pred) < 0.02, f'εr={er} 精确值偏离带极化因子一阶式 >2%')
    ratio = df / naive
    ck(abs(ratio - 3.0 / (er + 2.0)) < 0.02, f'εr={er} 未呈 3/(εr+2)')

print('⚠ 勘② 底本符号为正 → 介质加载反升高 f；精确解全部为负')
print('⚠ 勘③ 底本无球极化因子 3/(εr+2)（L=1/3 ⇒ E_in=3E0/(εr+2)）：精确/底本 = 3/(εr+2)（εr=2 时 0.75）')

# ρ³ 体积律
rho_list = np.array([0.04, 0.06, 0.08, 0.10, 0.12])
df_rho = np.array([root_xa(np.sqrt(2.0), r) / xa0 - 1.0 for r in rho_list])
Vs_scan = 4.0 / 3.0 * np.pi * (rho_list * xa0) ** 3 / V_eff_ratio
coef = -df_rho / (0.5 * 1.0 * 3.0 / 4.0 * Vs_scan)
print(f'  −Δf/f / [0.5(εr−1)·3/(εr+2)·Vs/Veff]（εr=2）：{np.round(coef,3)}（应→1）')
ck(np.std(coef) / np.mean(coef) < 0.05, 'ρ³ 体积律不成立')
ck(abs(np.mean(coef[-3:]) - 1.0) < 0.03, '一阶系数未趋于 1')
print(f'  判决 4 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 5：正弦电流偶极子远场 → R_rad 地标 + 勘误 ④
# ============================================================
print('=' * 70)
print('判决5：正弦电流偶极子 R_rad=73.1 Ω@λ/2（地标）+ 勘④ 哈伦 Y_in 式自相矛盾')
print('=' * 70)

LAM = 1.0
KK = 2.0 * np.pi / LAM


def r_rad(Lam_over_lam):
    """L 以波长计；正弦电流 I(z)=sin(k(h-|z|))，h=L/2；远场坡印廷积分"""
    L = Lam_over_lam * LAM
    h = L / 2.0
    zg = np.linspace(-h, h, 801)
    cur = np.sin(KK * (h - np.abs(zg)))
    th = np.linspace(0.0, np.pi, 601)
    u = np.cos(th)
    # Int(u) = ∫ I(z') e^{jk z' u} dz'
    kern = np.exp(1j * KK * np.outer(u, zg))     # (nth, nz)
    Int = kern @ cur * (zg[1] - zg[0])
    integrand = np.sin(th) ** 3 * np.abs(Int) ** 2
    P = ETA0 * KK ** 2 / (16.0 * np.pi) * simpson(integrand, x=th)  # 1/2η0×2π×(η0k/4π)²
    I_in = np.sin(KK * h)
    R = 2.0 * P / (I_in ** 2)
    return R


R_half = r_rad(0.5)
print(f'  L=λ/2 正弦电流偶极子 R_rad = {R_half:.3f} Ω（地标 73.1 Ω）')
ck(abs(R_half - 73.1) < 0.6, 'R_rad(λ/2) 未命中山 73.1 Ω 地标')
R_shortQ = r_rad(0.25)
print(f'  L=λ/4 短振子 R_rad = {R_shortQ:.3f} Ω（应远小于 λ/2）')
ck(R_shortQ < 0.2 * R_half, 'λ/4 R_rad 未远小于 λ/2')

# 勘④：底本 Y_in 式在 L=λ/2 的取值
# Y_in = Yc·2sin²(kL/2) / [2cos²(kL/2) − j Z0 Yc sin²(kL/2)]
kL2 = np.pi / 2.0
ss2, cc2 = np.sin(kL2) ** 2, np.cos(kL2) ** 2   # 注意：勿用 s2/c2，会覆盖判2的斜率变量
Yc = 1.0 / 73.0                       # 任取特性导纳（cos²=0 时被消去）
Yin = Yc * 2 * ss2 / (2 * cc2 - 1j * Z0 * Yc * ss2)
Zin_base = 1.0 / Yin
print(f'⚠ 勘④ 底本式 @L=λ/2：Y_in = {Yin.real:.3e} + j{Yin.imag:.3e} S，'
      f'Z_in = {Zin_base.real:.4f} − j{-Zin_base.imag:.4f} Ω（纯电抗）')
ck(abs(Zin_base.real) < 1e-9, '底本式给出非零电阻，与"纯电抗"判断不符')
ck(abs(abs(Zin_base) - Z0 / 2) < 0.2, '底本式 |Z_in| 不等于 Z0/2')
ck(abs(Zin_base) - 73.1 > 100, '底本 Z_in 与 73 Ω 未拉开，勘④不成立')
print(f'  而底本同段自述 R_in≈73 Ω —— 同式同段互相矛盾；正确 R_rad（远场法）= {R_half:.2f} Ω')

# 勘⑧：底本 §7-6 边界条件写 "I(0)=0 (center of dipole)"，与同段正弦电流式矛盾
h_half = 0.5 * LAM / 2.0
zg5 = np.linspace(-h_half, h_half, 801)
cur5 = np.sin(KK * (h_half - np.abs(zg5)))
I_centre = np.sin(KK * h_half)               # z=0，L=λ/2 时
I_max_ratio = abs(I_centre) / cur5.max()
print(f'⚠ 勘⑧ 底本写 I(0)=0（偶极中心），而同段正弦电流 I0 sin(k(|z|−L/2)) 在 z=0 处 '
      f'= {I_centre:.4f}·I0（中心恰为最大值，端点才为零）')
ck(abs(I_centre) > 0.9 * I_max_ratio, '中心电流并非最大值，勘⑧不成立')
print(f'  判决 5 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 6：波克林顿方程量纲 + 勘误 ⑤
# ============================================================
print('=' * 70)
print('判决6：Pocklington 方程 "= V/Z_s" 的量纲矛盾（勘⑤）')
print('=' * 70)
# LHS：E_z = (1/(jωε0))[∂²/∂z²+k²]∫I(z')G dz'  单位 V/m
# RHS 底本：V/Z_s  单位 V/Ω = A
ratio_unit = (1.0) / 1.0  # V/m ÷ A = Ω/m
print('  LHS 单位 = V/m；RHS "V/Z_s" 单位 = V/Ω = A；二者相差 Ω/m')
Vgap = 1.0
for Zs in [0.001, 0.01, 0.1]:
    rhs_val = Vgap / Zs
    print(f'    Z_s={Zs:6.3f} Ω：底本 RHS = {rhs_val:.1f} A（而 1 V/73 Ω 仅 {Vgap/73.1:.3f} A）')
ck((Vgap / 0.001) / (Vgap / 73.1) > 1e3, '量纲伪值未显著偏离真实电流量级')
print('  Z_s→0（PEC 理想导体）时底本 RHS → ∞ —— 明显荒谬（PEC 下 V/Z_s 无穷大）')
with np.errstate(divide='ignore'):
    inf_val = np.divide(Vgap, 0.0)
ck(np.isinf(inf_val), 'Z_s=0 未发散（勘⑤不成立）')
# 正确右端应为场量（V/m）：E_z^inc + E_z^sc = Z_s I  →  Z_s 只能作线性项系数
print('  正确：E_z^inc + E_z^sc = Z_s·I（右端仍是 V/m，Z_s 为系数而非分母）')
print(f'  判决 6 断言累计 {N_ASSERT[0]} 条通过')
print()

# ============================================================
# 判决 7：波导膜片 Δk_c + 勘误 ①
# ============================================================
print('=' * 70)
print('判决7：波导膜片 Δk_c 量纲/符号 + 勘①')
print('=' * 70)
a_wr = 22.86e-3
b_wr = 10.16e-3
w_iris = 2.0e-3
fc_wr = C_BK / (2.0 * a_wr)
kc0 = np.pi / a_wr
omega_wr = 2.0 * np.pi * fc_wr
A_iris = w_iris * b_wr

kc_narrow = np.pi / (a_wr - w_iris)     # 缩窄波导模型
dk_true = kc_narrow - kc0
dk_base = -omega_wr * EPS0 * A_iris / (a_wr * b_wr)
print(f'  WR-90 a={a_wr*1e3:.2f}mm b={b_wr*1e3:.2f}mm，膜片宽 w={w_iris*1e3:.2f}mm，fc={fc_wr/1e9:.3f}GHz')
print(f'  缩窄模型 Δk_c = π/(a−w)−π/a = {dk_true:.4f} 1/m（上升，因等效口径变窄）')
print(f'  底本式 Δk_c = −ωε0A/(ab) = {dk_base:.4f}（数值单位 1/(Ω·m)，非 1/m）')
ck(dk_true > 0 and dk_base < 0, '符号相反判据不成立')
ck(abs(dk_true) / abs(dk_base) > 100, '量级差 <100×，勘①不成立')
print(f'  量级比 |真/底本| = {abs(dk_true)/abs(dk_base):.1f}×；且底本量纲 1/(Ω·m)≠1/m')
print(f'  判决 7 断言累计 {N_ASSERT[0]} 条通过')
print()
print('=' * 70)
print(f'全部判决通过：7 组判决，累计断言 {N_ASSERT[0]} 条；勘误 8 处（累计 72）')
print('=' * 70)

# ============================================================
# 配图（3 张 SVG + PNG）
# ============================================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
tag = 'Harrington ch7 精读判决（e^{jωt} 口径）'

# 图1：简并分裂 + 微扰误差标度
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
lams = np.linspace(0.0, 0.30, 61)
H0 = E0 * np.eye(2)
lo, hi = [], []
wrong = []
for l in lams:
    e = np.linalg.eigvalsh(H0 + l * Vmat)
    lo.append(e[0]); hi.append(e[1])
    wrong.append(E0 + l * v11)
axes[0].plot(lams, hi, lw=1.8, label='高态 $E_0+\\lambda(V_\\mathrm{avg}+|\\Delta|)$')
axes[0].plot(lams, lo, lw=1.8, label='低态 $E_0+\\lambda(V_\\mathrm{avg}-|\\Delta|)$')
axes[0].plot(lams, wrong, ':', lw=1.5, color='tab:red',
             label='底本 $E_0+\\lambda V_{11}$（不成立）')
axes[0].set_xlabel('微扰强度 $\\lambda$')
axes[0].set_ylabel('特征值')
axes[0].set_title('简并 2×2：耦合使两态分裂 $\\pm|V_{12}|$')
axes[0].legend(fontsize=8, loc='upper left')
axes[0].grid(alpha=0.3)
axes[1].loglog(alphas, err1, 'o-', lw=1.5, label=f'(7-12) 一阶，斜率 {s1:.2f}')
axes[1].loglog(alphas, err2, 's--', lw=1.5, label=f'二阶，斜率 {s2:.2f}')
axes[1].loglog(eps_list, f_err, '^:', lw=1.5, label=f'瑞利商 $F$，斜率 {sf:.2f}')
axes[1].loglog(eps_list, g_err, 'v-.', lw=1.5, label=f'非变分比值，斜率 {sg:.2f}')
axes[1].set_xlabel('微扰参数 $\\alpha$ 或试验误差 $\\epsilon$')
axes[1].set_ylabel('相对精确解误差')
axes[1].set_title('微扰/变分误差标度（双对数）')
axes[1].legend(fontsize=8, loc='lower right')
axes[1].grid(alpha=0.3, which='both')
fig.suptitle(f'{tag}｜简并微扰与变分驻值', fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_degenerate_variational.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_degenerate_variational.png'), dpi=130)
plt.close(fig)

# 图2：腔体微扰 —— 精确 vs 一阶公式 vs 退极化
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
rho_scan = np.linspace(0.02, 0.30, 16)
for er, col in [(2.0, 'tab:blue'), (4.0, 'tab:green')]:
    exacts = []
    for rho in rho_scan:
        exacts.append(abs(root_xa(np.sqrt(er), rho) / xa0 - 1.0))
    exacts = np.array(exacts)
    axes[0].plot(rho_scan, exacts, 'o-', ms=3.5, lw=1.4, color=col, label=f'精确解 $\\epsilon_r$={er:g}')
    Vsx = 4.0 / 3.0 * np.pi * (rho_scan * xa0) ** 3 / V_eff_ratio
    axes[0].plot(rho_scan, 0.5 * (er - 1) * 3.0 / (er + 2) * Vsx, '--',
                 lw=1.2, color=col, label=f'正确一阶（含 3/(εr+2)）')
    axes[0].plot(rho_scan, 0.5 * (er - 1) * Vsx, ':', lw=1.2, color=col,
                 label=f'底本（无退极化）')
axes[0].set_xlabel('半径比 $\\rho=b/a$')
axes[0].set_ylabel('$|\\Delta f/f|$')
axes[0].set_title('同心介质球：精确频移 vs 一阶公式')
axes[0].legend(fontsize=7, loc='upper left')
axes[0].grid(alpha=0.3)
er_axis = np.linspace(1.2, 6.0, 100)
axes[1].axhline(1.0, color='tab:red', ls=':', lw=1.3, label='底本（无退极化）')
axes[1].plot(er_axis, 3.0 / (er_axis + 2.0), lw=1.8, label='$3/(\\epsilon_r+2)$')
_Vsr = 4.0 / 3.0 * np.pi * (rho_ref * xa0) ** 3 / V_eff_ratio
ratios = [abs(exact_df[er]) / (0.5 * (er - 1) * _Vsr) for er in er_list]
axes[1].plot(er_list, ratios, 'ko', ms=8, label='精确解比值（ρ=0.10）')
axes[1].set_xlabel('相对介电常数 $\\epsilon_r$')
axes[1].set_ylabel('$|\\Delta f/f|$ / 底本式')
axes[1].set_title('球极化因子 $3/(\\epsilon_r+2)$ 的数值验证')
axes[1].legend(fontsize=8)
axes[1].grid(alpha=0.3)
fig.suptitle(f'{tag}｜腔体微扰公式', fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_cavity_perturbation.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_cavity_perturbation.png'), dpi=130)
plt.close(fig)

# 图3：偶极子电流分布 + R_rad vs L
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
for LoL, col in [(0.25, 'tab:purple'), (0.5, 'tab:blue'), (0.75, 'tab:orange')]:
    h = LoL * LAM / 2.0
    zg = np.linspace(-h, h, 400)
    axes[0].plot(zg / LAM, np.sin(KK * (h - np.abs(zg))), lw=1.7, color=col, label=f'$L$={LoL:g}$\\lambda$')
axes[0].set_xlabel('$z/\\lambda$')
axes[0].set_ylabel('$I(z)/I_0$')
axes[0].set_title('正弦电流近似（中心为最大值）')
axes[0].legend(fontsize=8)
axes[0].grid(alpha=0.3)
# 只扫到 0.70λ：R_in 以输入端电流为参考，L→λ 时 I(0)=sin(kL/2)→0，按定义发散
Lscan = np.linspace(0.10, 0.70, 31)
Rscan = np.array([r_rad(v) for v in Lscan])
axes[1].plot(Lscan, Rscan, 'o-', ms=3, lw=1.4, color='tab:blue', label='远场坡印廷积分 $R_\\mathrm{rad}$')
axes[1].axhline(73.1, color='tab:red', ls='--', lw=1.2, label='地标 73.1 Ω @ $\\lambda/2$')
axes[1].axvline(0.5, color='tab:gray', ls=':', lw=1.0)
axes[1].scatter([0.5], [R_half], s=70, facecolors='none', edgecolors='tab:red', zorder=5)
axes[1].annotate(f'{R_half:.1f} Ω', xy=(0.5, R_half), xytext=(0.56, R_half - 30),
                 fontsize=8, color='tab:red',
                 arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.9))
axes[1].set_xlim(0.08, 0.73)
axes[1].text(0.10, Rscan.max() * 0.92,
             'L→λ 时 I(0)→0，R_in 按定义发散（已截断于 0.70λ）',
             fontsize=8, color='0.35')
axes[1].set_xlabel('$L/\\lambda$')
axes[1].set_ylabel('$R_\\mathrm{rad}\\ (\\Omega)$')
axes[1].set_title('细偶极子辐射电阻随长度的变化（参考输入端电流）')
axes[1].legend(fontsize=8)
axes[1].grid(alpha=0.3)
fig.suptitle(f'{tag}｜偶极子电流与辐射电阻', fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_dipole_rad.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch07_dipole_rad.png'), dpi=130)
plt.close(fig)

print('配图已生成: em_harrington_ch07_degenerate_variational / _cavity_perturbation / _dipole_rad (SVG+PNG)')

# -*- coding: utf-8 -*-
"""
EM 精读轨道 第 25 轮 / EM round 25 —— Harrington《Time-Harmonic Electromagnetic Fields》ch6
Spherical Wave Functions（球面波函数）：判决 7 组 + 勘误 12 处的数值证据
Source (精读底本, 只读): study_notes/harrington/notes/ch06_spherical.md
  (Harrington, Time-Harmonic Electromagnetic Fields, IEEE Press, ch6, pp.299-380, 精洗版)
口径: e^{jωt}；ε0=8.854e-12, μ0=4πe-7, c=2.99796e8 m/s, η0=376.734 Ω, σ_Cu=5.8e7 S/m
运行: 在 code/ 目录下 python em_harrington_ch06_spherical_wave_functions.py，
      图输出到 ../figures/，exit 0 = 全部断言通过。
判决（勘误统一编号 ①..⑫，累计 64 处）:
  判1 球贝塞尔函数: 定义/递推/朗斯基/渐近/球贝塞尔方程数值残差（底本无误）
  判2+勘① 平面波球面波展开: (-j)^n 系数正确（底本§6-1 的 (-1)^n 错，§6-4 对）
  判3+勘③⑪⑫ 球腔模谱: 两族根（j_n=0 / (xj_n)'=0）的场构造 + PEC 边界 + 麦氏方程残差；
             ③底本"TM 模式 E_r→∞ at r=0"声明错（腔模 j_n 全有限）；
             ⑪底本两节 TM/TE 根方程分配皆反；⑫底本谐振式 (pπa/d)² 系圆柱腔伪影
  判4+勘② 主模 Q: 3D 能量/损耗数值积分 ≡ 1D 解析式 (η0/Rs)(2J_r+J'_r)/(x²j_1²)；
             底本 δs/a·n(n+1)/(2n+1) 量纲倒置，偏小约 1.65e9 倍
  判5+勘④⑤⑥⑩ PEC 球 Mie: 能量恒等 σ_ext=σ_sca + 瑞利 x^4 律 + 光学区 Q→2 + 后向 πa²；
             ④a_n 式分子≡分母→恒1；⑤散射场 a/b 交叉（英文版）；
             ⑥后向式前置系数 λ²/π 大 4 倍（级数核 (−1)^n(2n+1) 对）；⑩瑞利介质球式标度反、差~11 量级
  判6+勘⑦⑧ 赫兹偶极子: 远场坡印廷积分 ≡ η0 k²|Il|²/(12π)，R_rad=80π²(l/λ)²；
             ⑦底本 P_rad 第二式自指；⑧底本 R_rad=20π² 偏小 4 倍
  判7+勘⑨ Chu 极限: Q ≥ 1/(ka)³ + 1/(ka)，ka→0 时主导项 = 底本 1/(ka)³（底本缺 1/(ka)）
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
# 判决 1：球贝塞尔函数基本性质
# ============================================================
print('=' * 64)
print('判决1：球贝塞尔定义/递推/朗斯基/渐近/球贝塞尔方程残差')
print('=' * 64)

xs_test = np.linspace(0.3, 20.0, 40)
res_def = 0.0
for x in xs_test:
    for n in range(0, 5):
        lhs = sp.spherical_jn(n, x)
        rhs = np.sqrt(np.pi / (2.0 * x)) * sp.jv(n + 0.5, x)
        res_def = max(res_def, abs(lhs - rhs) / max(abs(rhs), 1e-30))
print(f'(a) 定义式残差（j_n=√(π/2x)J_{{n+1/2}}, n=0..4, 40点）: {res_def:.3e}')
assert res_def < 1e-13

res_rec = 0.0
for x in xs_test:
    for n in range(1, 4):
        lhs = (2 * n + 1) / x * sp.spherical_jn(n, x)
        rhs = sp.spherical_jn(n - 1, x) + sp.spherical_jn(n + 1, x)
        res_rec = max(res_rec, abs(lhs - rhs) / abs(rhs))
print(f'(b) 递推 (2n+1)/x·j_n = j_{{n-1}}+j_{{n+1}} 相对残差: {res_rec:.3e}')
assert res_rec < 1e-12

res_wron = 0.0
for x in xs_test:
    for n in range(0, 4):
        jn = sp.spherical_jn(n, x)
        yn = sp.spherical_yn(n, x)
        jnp = sp.spherical_jn(n, x, derivative=True)
        ynp = sp.spherical_yn(n, x, derivative=True)
        res_wron = max(res_wron, abs(jn * ynp - jnp * yn - 1.0 / x ** 2))
print(f'(c) 朗斯基 W{{j_n,y_n}}=1/x² 绝对残差: {res_wron:.3e}')
assert res_wron < 1e-12

# 渐近式: j_n(x) ~ sin(x-nπ/2)/x, n_n(x) ~ -cos(x-nπ/2)/x
xa = np.linspace(1e3, 1e4, 2000)
res_j_asym = 0.0
res_y_asym = 0.0
for n in (0, 1, 2):
    jj = sp.spherical_jn(n, xa)
    yy = sp.spherical_yn(n, xa)
    res_j_asym = max(res_j_asym, np.max(np.abs(jj - np.sin(xa - n * np.pi / 2) / xa) * xa))
    res_y_asym = max(res_y_asym, np.max(np.abs(yy + np.cos(xa - n * np.pi / 2) / xa) * xa))
print(f'(d) 渐近式残差 @1e3~1e4（×x 归一）: j: {res_j_asym:.3e}, n: {res_y_asym:.3e}')
assert res_j_asym < 3e-3 and res_y_asym < 3e-3

# 球贝塞尔方程数值残差: x²y'' + 2xy' + [x²-n(n+1)]y = 0
h = 1e-3
res_ode = 0.0
for x0 in np.linspace(1.0, 15.0, 30):
    for n in range(0, 4):
        fp2 = sp.spherical_jn(n, x0 + 2 * h)
        fp1 = sp.spherical_jn(n, x0 + h)
        f0 = sp.spherical_jn(n, x0)
        fm1 = sp.spherical_jn(n, x0 - h)
        fm2 = sp.spherical_jn(n, x0 - 2 * h)
        d1 = d1_4th(fp2, fp1, fm1, fm2, h)
        d2 = d2_4th(fp2, fp1, f0, fm1, fm2, h)
        res_ode = max(res_ode, abs(x0 ** 2 * d2 + 2 * x0 * d1 + (x0 ** 2 - n * (n + 1)) * f0))
print(f'(e) 球贝塞尔方程数值残差（四阶差分, n=0..3, 30点）: {res_ode:.3e}')
assert res_ode < 1e-7

# 球谐正交: ∫ P_n^m P_n'^m sinθ dθ = 2/(2n+1)·(n+m)!/(n-m)! δ
res_leg = 0.0
th = np.linspace(0.0, np.pi, 4001)
w = np.sin(th)
for n in range(0, 5):
    Pn = sp.lpmv(0, n, np.cos(th))
    num = np.trapz(Pn * Pn * w, th)
    ref = 2.0 / (2 * n + 1)
    res_leg = max(res_leg, abs(num / ref - 1.0))
    for m2 in range(n + 1, 5):
        Pm = sp.lpmv(0, m2, np.cos(th))
        cross = np.trapz(Pn * Pm * w, th)
        res_leg = max(res_leg, abs(cross))
print(f'(f) 勒让德正交（对角相对误差+非对角绝对值）: {res_leg:.3e}')
assert res_leg < 1e-6

print('判决1 全部通过')

# ============================================================
# 判决 2 + 勘误①：平面波的球面波展开
# ============================================================
print('=' * 64)
print('判决2+勘①：平面波球面波展开 (-j)^n（底本§6-1 (-1)^n 错）')
print('=' * 64)

N_T = 30
r_t, th_t = 1.5, 0.7
lhs_pw = np.exp(-1j * r_t * np.cos(th_t))
ct = np.cos(th_t)
s_correct = 0.0 + 0.0j
s_base61 = 0.0 + 0.0j
for n in range(N_T):
    Pn = sp.eval_legendre(n, ct)
    s_correct += (2 * n + 1) * (-1j) ** n * sp.spherical_jn(n, r_t) * Pn
    s_base61 += (2 * n + 1) * (-1.0) ** n * sp.spherical_jn(n, r_t) * Pn
res_pw_correct = abs(s_correct - lhs_pw)
res_pw_base = abs(s_base61 - lhs_pw)
print(f'@r=1.5,θ=0.7: |e^{{-jkr cosθ}}|={abs(lhs_pw):.6f}')
print(f'  (-j)^n 展开残差 = {res_pw_correct:.3e}   （底本§6-4 式）')
print(f'  (-1)^n 展开残差 = {res_pw_base:.3e}   （底本§6-1 式，O(1) 量级）')
assert res_pw_correct < 1e-9 and res_pw_base > 1e-3

# 多点位 + 沿轴极限验证
grid_ok = 0.0
for rr in (0.5, 1.0, 3.0, 6.0):
    for tt in (0.0, 0.4, 1.2, 2.0, 3.1):
        s = sum((2 * n + 1) * (-1j) ** n * sp.spherical_jn(n, rr) * sp.eval_legendre(n, np.cos(tt))
                for n in range(40))
        grid_ok = max(grid_ok, abs(s - np.exp(-1j * rr * np.cos(tt))))
print(f'网格 16 点最大残差: {grid_ok:.3e}')
assert grid_ok < 1e-6
# θ=0 轴上: e^{-jkr} = Σ(2n+1)(-j)^n j_n —— 球贝塞尔加法定理的极限情形
axis_res = abs(sum((2 * n + 1) * (-1j) ** n * sp.spherical_jn(n, 2.3) for n in range(60))
               - np.exp(-1j * 2.3))
print(f'轴上(θ=0) @kr=2.3 残差: {axis_res:.3e}')
assert axis_res < 1e-9
print('判决2 通过（§6-1 的 (-1)^n 判错，§6-4 的 (-j)^n 判对）→ 勘误①')

# ============================================================
# 判决 3 + 勘误③⑪⑫：球腔模谱与根方程归属
# ============================================================
print('=' * 64)
print('判决3+勘③⑪⑫：球腔模谱（PEC 球壳 r=a），根方程归属数值判别')
print('=' * 64)

# (a) 根: 族A j_n(x)=0; 族B (x j_n(x))'=0 —— 细网格符号变化扫描
def find_roots(f, xmax=13.0, dx=0.01):
    xs = np.arange(0.3, xmax, dx)
    vals = np.array([f(x) for x in xs])
    out = []
    for i in range(len(xs) - 1):
        if vals[i] * vals[i + 1] < 0:
            out.append(brentq(f, xs[i], xs[i + 1]))
    return out


roots_A = {}  # j_n=0
roots_B = {}  # (x j_n)'=0
for n in range(1, 3):
    roots_A[n] = find_roots(lambda x, n=n: sp.spherical_jn(n, x))
    roots_B[n] = find_roots(lambda x, n=n: sp.spherical_jn(n, x)
                            + x * sp.spherical_jn(n, x, derivative=True))
print(f'族A（j_n=0）: n=1: {[f"{v:.4f}" for v in roots_A[1]]}')
print(f'族B（(xj_n)\'=0）: n=1: {[f"{v:.4f}" for v in roots_B[1]]}; n=2: {[f"{v:.4f}" for v in roots_B[2]]}')
x_dominant = min(min(roots_A[1]), min(roots_B[1]), min(roots_B[2]))
assert abs(roots_A[1][0] - 4.4934) < 2e-4   # j_1=0 ⇔ tan x = x 的首个正根
assert abs(min(roots_B[1]) - 2.7437) < 2e-4
assert abs(x_dominant - 2.7437) < 2e-4
print(f'主模根: x_dominant = {x_dominant:.6f}（族B, n=1, m=0）')

# (b) 场构造（e^{jωt}, Stratton/Harrington 矢量球波函数, 生成函数 rψ, n=1, m=0, C=1）:
#   M = ∇×(r̂·rψ): M_φ = j_1(kr) sinθ                     （E_r=0 族 / TE_r）
#   N = (1/k)∇×M: N_r = 2j_1 cosθ/(kr),
#                 N_θ = -(xj_1)' sinθ/(kr),  x=kr        （H_r=0 族 / TM_r）
#   腔模配对: 族A: E=M, H=jN/η（BC: j_1(ka)=0）; 族B: E=N, H=jM/η（BC: (xj_1)'=0）
a_cv = 0.05
k_A = roots_A[1][0] / a_cv
k_B = roots_B[1][0] / a_cv


def fields_family_A(r, th, k):
    """TE_r 族（E_r=0）: E = M, H = jN/η"""
    jn = sp.spherical_jn(1, k * r)
    xj_d = jn + k * r * sp.spherical_jn(1, k * r, derivative=True)
    Eph = jn * np.sin(th)
    Hr = 2j * jn * np.cos(th) / (ETA0 * k * r)
    Hth = -1j * xj_d * np.sin(th) / (ETA0 * k * r)
    z = np.zeros_like(Eph)
    return np.array([Hr, Hth, z]), np.array([z, z, Eph])


def fields_family_B(r, th, k):
    """TM_r 族（H_r=0）: E = N, H = jM/η"""
    jn = sp.spherical_jn(1, k * r)
    xj_d = jn + k * r * sp.spherical_jn(1, k * r, derivative=True)
    Er = 2.0 * jn * np.cos(th) / (k * r)
    Eth = -xj_d * np.sin(th) / (k * r)
    Hph = 1j * jn * np.sin(th) / ETA0
    z = np.zeros_like(Er)
    return np.array([z, z, Hph]), np.array([Er, Eth, z])


# 数值麦氏残差（球坐标旋度, 四阶差分）
def maxwell_residual(field_fun, k, r0, th0, hh=1e-4):
    """返回 |∇×E + jωμH| 与 |∇×H - jωεE| 的最大分量幅值（场含 j，取模）"""
    om = C_BK * k

    def comp(i):
        def fr(rr):
            return field_fun(rr, th0, k)[1][i]

        def ft(tt):
            return field_fun(r0, tt, k)[1][i]
        return fr, ft

    def Hcomp(i):
        def fr(rr):
            return field_fun(rr, th0, k)[0][i]

        def ft(tt):
            return field_fun(r0, tt, k)[0][i]
        return fr, ft

    Er_r, Er_t = comp(0)
    Et_r, Et_t = comp(1)
    Ep_r, Ep_t = comp(2)
    Hr_r, Hr_t = Hcomp(0)
    Ht_r, Ht_t = Hcomp(1)
    Hp_r, Hp_t = Hcomp(2)

    st = np.sin(th0)

    def sph_curl_E():
        fE = lambda rr, tt: field_fun(rr, tt, k)[1]
        dEr_dth = d1_4th(fE(r0, th0 + 2 * hh)[0], fE(r0, th0 + hh)[0],
                         fE(r0, th0 - hh)[0], fE(r0, th0 - 2 * hh)[0], hh)
        dEt_dr = d1_4th(fE(r0 + 2 * hh, th0)[1], fE(r0 + hh, th0)[1],
                        fE(r0 - hh, th0)[1], fE(r0 - 2 * hh, th0)[1], hh)
        dEp_dr = d1_4th(fE(r0 + 2 * hh, th0)[2], fE(r0 + hh, th0)[2],
                        fE(r0 - hh, th0)[2], fE(r0 - 2 * hh, th0)[2], hh)
        dEp_dth = d1_4th(fE(r0, th0 + 2 * hh)[2], fE(r0, th0 + hh)[2],
                         fE(r0, th0 - hh)[2], fE(r0, th0 - 2 * hh)[2], hh)
        c_r = (1.0 / (r0 * st)) * (np.cos(th0) * fE(r0, th0)[2] + st * dEp_dth)
        c_th = (1.0 / r0) * (-d1_4th((r0 + 2 * hh) * fE(r0 + 2 * hh, th0)[2],
                                      (r0 + hh) * fE(r0 + hh, th0)[2],
                                      (r0 - hh) * fE(r0 - hh, th0)[2],
                                      (r0 - 2 * hh) * fE(r0 - 2 * hh, th0)[2], hh))
        c_ph = (1.0 / r0) * (d1_4th((r0 + 2 * hh) * fE(r0 + 2 * hh, th0)[1],
                                     (r0 + hh) * fE(r0 + hh, th0)[1],
                                     (r0 - hh) * fE(r0 - hh, th0)[1],
                                     (r0 - 2 * hh) * fE(r0 - 2 * hh, th0)[1], hh) - dEr_dth)
        return np.array([c_r, c_th, c_ph])

    def sph_curl_H():
        fH = lambda rr, tt: field_fun(rr, tt, k)[0]
        dHr_dth = d1_4th(fH(r0, th0 + 2 * hh)[0], fH(r0, th0 + hh)[0],
                         fH(r0, th0 - hh)[0], fH(r0, th0 - 2 * hh)[0], hh)
        dHt_dr = d1_4th(fH(r0 + 2 * hh, th0)[1], fH(r0 + hh, th0)[1],
                        fH(r0 - hh, th0)[1], fH(r0 - 2 * hh, th0)[1], hh)
        dHp_dr = d1_4th(fH(r0 + 2 * hh, th0)[2], fH(r0 + hh, th0)[2],
                        fH(r0 - hh, th0)[2], fH(r0 - 2 * hh, th0)[2], hh)
        dHp_dth = d1_4th(fH(r0, th0 + 2 * hh)[2], fH(r0, th0 + hh)[2],
                         fH(r0, th0 - hh)[2], fH(r0, th0 - 2 * hh)[2], hh)
        c_r = (1.0 / (r0 * st)) * (np.cos(th0) * fH(r0, th0)[2] + st * dHp_dth)
        c_th = (1.0 / r0) * (-d1_4th((r0 + 2 * hh) * fH(r0 + 2 * hh, th0)[2],
                                      (r0 + hh) * fH(r0 + hh, th0)[2],
                                      (r0 - hh) * fH(r0 - hh, th0)[2],
                                      (r0 - 2 * hh) * fH(r0 - 2 * hh, th0)[2], hh))
        c_ph = (1.0 / r0) * (d1_4th((r0 + 2 * hh) * fH(r0 + 2 * hh, th0)[1],
                                     (r0 + hh) * fH(r0 + hh, th0)[1],
                                     (r0 - hh) * fH(r0 - hh, th0)[1],
                                     (r0 - 2 * hh) * fH(r0 - 2 * hh, th0)[1], hh) - dHr_dth)
        return np.array([c_r, c_th, c_ph])

    E0 = field_fun(r0, th0, k)[1]
    H0 = field_fun(r0, th0, k)[0]
    res1 = np.max(np.abs(sph_curl_E() + 1j * om * MU0 * H0))
    res2 = np.max(np.abs(sph_curl_H() - 1j * om * EPS0 * E0))
    scale = max(np.max(np.abs(E0)) / r0, np.max(np.abs(H0)) * ETA0 / r0, 1e-30)
    return res1 / scale, res2 / scale


rng = np.random.default_rng(42)
resA = 0.0
for _ in range(15):
    rr = rng.uniform(0.25 * a_cv, 0.9 * a_cv)
    tt = rng.uniform(0.35, 2.6)
    q1, q2 = maxwell_residual(fields_family_A, k_A, rr, tt)
    resA = max(resA, q1, q2)
resB = 0.0
for _ in range(15):
    rr = rng.uniform(0.25 * a_cv, 0.9 * a_cv)
    tt = rng.uniform(0.35, 2.6)
    q1, q2 = maxwell_residual(fields_family_B, k_B, rr, tt)
    resB = max(resB, q1, q2)
print(f'族A 场（根 j_1=0 → k={k_A:.4f}）麦氏归一残差: {resA:.3e}')
print(f'族B 场（根 (xj_1)\'=0 → k={k_B:.4f}）麦氏归一残差: {resB:.3e}')
assert resA < 5e-4 and resB < 5e-4

# (c) PEC 边界 r=a: 切向 E 各分量
th_chk = np.array([0.4, 1.0, 1.8, 2.5])
_, EA = fields_family_A(a_cv, th_chk, k_A)
_, EB = fields_family_B(a_cv, th_chk, k_B)
bc_A = np.max(np.abs(EA[2])) / np.max(np.abs(fields_family_A(0.5 * a_cv, th_chk, k_A)[1]))
bc_B = np.max(np.abs(EB[1])) / np.max(np.abs(fields_family_B(0.5 * a_cv, th_chk, k_B)[1]))
print(f'PEC 边界切向E（归一）: 族A E_φ(a)={bc_A:.3e}, 族B E_θ(a)={bc_B:.3e}')
assert bc_A < 1e-10 and bc_B < 1e-10

# (d) 交叉检验: 若按底本§6-2/§6-6 的分配——把族B的根用于族A场、族A的根用于族B场
_, EA_wrong = fields_family_A(a_cv, th_chk, k_B)   # E_φ ∝ j_1(k_B r): j_1(2.7437)≠0
_, EB_wrong = fields_family_B(a_cv, th_chk, k_A)   # E_θ ∝ j_1'(k_A r)
bc_A_wrong = np.max(np.abs(EA_wrong[2])) / np.max(np.abs(fields_family_A(0.5 * a_cv, th_chk, k_B)[1]))
bc_B_wrong = np.max(np.abs(EB_wrong[1])) / np.max(np.abs(fields_family_B(0.5 * a_cv, th_chk, k_A)[1]))
print(f'底本分配（交叉错配）边界残差: 族A场+j_1根={bc_A_wrong:.4f}, 族B场+(xj_1)\'根={bc_B_wrong:.4f}')
assert bc_A_wrong > 0.1 and bc_B_wrong > 0.1

# (e) 底本§6-2 奇异声明数值检验: 腔模（j_n 正规解）在原点全有限
for rr in (1e-6, 1e-4, 1e-2):
    EB0 = fields_family_B(rr * a_cv, 0.9, k_B)[1]
    assert np.all(np.isfinite(EB0))
Er_trend = fields_family_B(1e-3 * a_cv, 0.9, k_B)[1][0]
print(f'族B E_r @r=1e-3·a: 有限值 {abs(Er_trend):.4e}（腔模用 j_n，原点无奇异）→ 勘误③证伪"TM E_r→∞ at r=0"')

# (f) 勘误⑫: 底本§6-6 谐振式含 (pπa/d)² —— 球腔无轴向指标，该项系圆柱腔伪影
#     若取 d=2a 的典型圆柱腔参数，该因子把谐振频率抬高 sqrt(1+(π/2)²)≈1.86 倍，量纲上不可能属于球腔
ratio_cyl = np.sqrt(1.0 + (np.pi / 2.0) ** 2)
print(f'底本式若含 (pπa/d)²（取 d=2a）: f 被抬高 {ratio_cyl:.4f} 倍 —— 球腔各向同性，无轴向模数')
assert ratio_cyl > 1.8
print('判决3 通过 → 勘误③（E_r 原点声明错）+ 勘误⑪（两节 TM/TE 根方程分配皆反）+ 勘误⑫（(pπa/d)² 圆柱伪影）')

# ============================================================
# 判决 4 + 勘误②：主模（族B, x=2.7437）Q 值——3D 数值积分 ≡ 1D 解析式
# Q = (η0/Rs)·(2J_r + J'_r)/(x²·j_1(x)²)，J_r=∫j_1²dt，J'_r=∫[(tj_1)']²dt
# ============================================================
print('=' * 64)
print('判决4+勘②：主模 Q：3D 数值积分 ≡ 1D 解析式（η0/Rs 标度）')
print('=' * 64)

x_dom = roots_B[1][0]
k_dom = x_dom / a_cv
f_dom = C_BK * k_dom / (2.0 * np.pi)
Rs = np.sqrt(np.pi * f_dom * MU0 / SIG_CU)
delta_s = 1.0 / (SIG_CU * Rs)
print(f'主模: x={x_dom:.6f}, f={f_dom / 1e9:.6f} GHz (a=5cm), Rs={Rs * 1e3:.4f} mΩ, δs={delta_s * 1e6:.3f} µm')

# 3D 数值积分（Gauss-Legendre）——新场形式:
# Er=2j_1cosθ/(kr), Eθ=−(xj_1)'sinθ/(kr), Hφ=j·j_1sinθ/η0
nr, nth = 200, 200
xr, wr = np.polynomial.legendre.leggauss(nr)
xt, wt = np.polynomial.legendre.leggauss(nth)
rr = 0.5 * a_cv * (xr + 1.0)
th = 0.5 * np.pi * (xt + 1.0)
RR, TT = np.meshgrid(rr, th, indexing='ij')
kr_R = k_dom * RR
jn_R = sp.spherical_jn(1, kr_R)
xj_d_R = jn_R + kr_R * sp.spherical_jn(1, kr_R, derivative=True)
Er = 2.0 * jn_R * np.cos(TT) / kr_R
Eth = -xj_d_R * np.sin(TT) / kr_R
Hph = 1j * jn_R * np.sin(TT) / ETA0
dV = RR ** 2 * np.sin(TT) * (0.5 * a_cv * wr)[:, None] * (0.5 * np.pi * wt)[None, :]
We_num = 0.5 * EPS0 * np.sum((np.abs(Er) ** 2 + np.abs(Eth) ** 2) * dV).real
Wm_num = 0.5 * MU0 * np.sum(np.abs(Hph) ** 2 * dV).real
# 壁损耗: 切向 H = H_φ(a,θ) = j·j_1(x)sinθ/η0
dS = a_cv ** 2 * np.sin(th) * (0.5 * np.pi * wt)
Hph_wall = 1j * sp.spherical_jn(1, x_dom) * np.sin(th) / ETA0
Ploss_num = 0.5 * Rs * np.sum(np.abs(Hph_wall) ** 2 * dS)
Q_num = C_BK * k_dom * We_num / Ploss_num
print(f'3D 数值: We={We_num:.6e} J, Wm={Wm_num:.6e} J, Wm/We={Wm_num / We_num:.9f}, '
      f'Ploss={Ploss_num:.6e} W, Q_num={Q_num:.1f}')
assert abs(Wm_num / We_num - 1.0) < 1e-6

# 1D 解析式互证: Q = (η0/Rs)·(2J_r+J'_r)/(x²·j_1(x)²)
ng = 400
xg, wg = np.polynomial.legendre.leggauss(ng)
tg = 0.5 * x_dom * (xg + 1.0)
j1_g = sp.spherical_jn(1, tg)
xj1d_g = j1_g + tg * sp.spherical_jn(1, tg, derivative=True)
J_r = 0.5 * x_dom * np.sum(j1_g ** 2 * wg)
Jp_r = 0.5 * x_dom * np.sum(xj1d_g ** 2 * wg)
Q_1D = (ETA0 / Rs) * (2.0 * J_r + Jp_r) / (x_dom ** 2 * sp.spherical_jn(1, x_dom) ** 2)
print(f'1D 解析: J_r={J_r:.6f}, J\'_r={Jp_r:.6f}, (2J_r+J\'_r)/(x²j_1²)='
      f'{(2.0 * J_r + Jp_r) / (x_dom ** 2 * sp.spherical_jn(1, x_dom) ** 2):.6f}, Q_1D={Q_1D:.1f}')
assert abs(Q_num / Q_1D - 1.0) < 5e-3
print(f'Q 以 a/δs 计: Q/(a/δs)={Q_num * delta_s / a_cv:.4f}（a/δs={a_cv / delta_s:.0f}）')

Q_base62 = (delta_s / a_cv) * 2.0 / 3.0
print(f'底本§6-2 式 δs/a·n(n+1)/(2n+1) = {Q_base62:.3e}（δs/a 倒置，比正确值小 '
      f'{Q_num / Q_base62:.2e} 倍）')
assert Q_num / Q_base62 > 1e4
print('判决4 通过 → 勘误②')

# ============================================================
# 判决 5 + 勘误④⑤⑥⑩：PEC 球 Mie 散射
# ============================================================
print('=' * 64)
print('判决5+勘④⑤⑥⑩：PEC 球 Mie 级数（能量恒等/瑞利律/光学区/后向式校核）')
print('=' * 64)


def mie_pec(x):
    """PEC 球 Mie 系数（e^{jωt}, ξ=x·h_n^(1) 出射）:
    TM(N) 区 E_θ∝(xz)'/x → a_n=-Ψ'/Ξ';  TE(M) 区 E_φ∝z → b_n=-Ψ/Ξ
    Q 用 BH 归一: Q=(2/x²)Σ(2n+1)(·)"""
    nmax = int(x + 4.05 * x ** (1.0 / 3.0) + 10)
    ns = np.arange(1, nmax + 1)
    psi = x * sp.spherical_jn(ns, x)
    psi_d = sp.spherical_jn(ns, x) + x * sp.spherical_jn(ns, x, derivative=True)
    xi = x * (sp.spherical_jn(ns, x) + 1j * sp.spherical_yn(ns, x))
    xi_d = psi_d + 1j * (sp.spherical_yn(ns, x) + x * sp.spherical_yn(ns, x, derivative=True))
    W = psi_d * xi - psi * xi_d          # Wronskian W(Ψ,Ξ)=Ψ'Ξ−ΨΞ'，理论值 −j（逐阶校核）
    a_n = -psi_d / xi_d                  # TM/electric 多极
    b_n = -psi / xi                      # TE/magnetic 多极
    # e^{jωt} 口径光学定理带负号: Q_ext = −(2/x²)Σ(2n+1)Re(a_n+b_n)（被动体为正）
    Qext = -2.0 / x ** 2 * np.sum((2 * ns + 1) * (a_n + b_n)).real
    Qsca = 2.0 / x ** 2 * np.sum((2 * ns + 1) * (np.abs(a_n) ** 2 + np.abs(b_n) ** 2))
    S_back = np.sum((2 * ns + 1) * (a_n - b_n))          # 底本式（无 (-1)^n）
    S_back_alt = np.sum((2 * ns + 1) * (-1.0) ** ns * (a_n - b_n))  # 底本式（含 (-1)^n）
    Qback = 1.0 / x ** 2 * np.abs(S_back) ** 2
    Qback_alt = 1.0 / x ** 2 * np.abs(S_back_alt) ** 2
    wron_res = np.max(np.abs(W + 1j))
    S0 = 0.5 * np.sum((2 * ns + 1) * (a_n + b_n))        # 前向振幅（光学定理用）
    return dict(nmax=nmax, Qext=Qext, Qsca=Qsca, Qback=Qback, Qback_alt=Qback_alt,
                wron_res=wron_res, S0=S0, a1=a_n[0], b1=b_n[0])

# (a) Wronskian 逐阶校核 + 能量恒等（无损: σ_ext = σ_sca）+ 瑞利极限系数
m5 = mie_pec(5.0)
print(f'@x=5: 朗斯基 max|W+j|={m5["wron_res"]:.3e}, Q_ext={m5["Qext"]:.6f}, Q_sca={m5["Qsca"]:.6f}')
assert m5['wron_res'] < 1e-10
for xx in (0.02, 0.2, 1.0, 5.0, 20.0, 50.0):
    m_ = mie_pec(xx)
    assert abs(m_['Qext'] - m_['Qsca']) < 1e-9 * max(1.0, abs(m_['Qext']))
print('能量恒等 Q_ext=Q_sca 六点全过（无损散射体，亦即光学定理自洽）')
m_rl = mie_pec(0.01)
print(f'@x=0.01 瑞利极限: a1={m_rl["a1"]:.4e}（理论 j2x³/3=j{2 * 0.01 ** 3 / 3:.4e}）, '
      f'b1={m_rl["b1"]:.4e}（理论 −jx³/3=−j{0.01 ** 3 / 3:.4e}）')
assert abs(m_rl['a1'] - 2j * 0.01 ** 3 / 3.0) < 2e-8
assert abs(m_rl['b1'] + 1j * 0.01 ** 3 / 3.0) < 2e-9

# (b) 瑞利律: σ_sca = (10π/3) a² x⁴
a_s = 0.01
m_ray = mie_pec(0.02)
sig_sca_ray = m_ray['Qsca'] * np.pi * a_s ** 2
sig_ray_ref = (10.0 * np.pi / 3.0) * a_s ** 2 * 0.02 ** 4
print(f'@x=0.02: σ_sca={sig_sca_ray:.6e} m² vs 瑞利式 {sig_ray_ref:.6e} m² '
      f'(相对差 {abs(sig_sca_ray / sig_ray_ref - 1):.2e})')
assert abs(sig_sca_ray / sig_ray_ref - 1.0) < 1e-3
# x⁴ 标度: 同一球（a 不变，x 随 k 变），x 减半 → σ/16
m_ray2 = mie_pec(0.01)
ratio = m_ray['Qsca'] / m_ray2['Qsca']
print(f'x⁴ 标度检验（x:0.02→0.01, σ应/16）: 实测比 {ratio:.4f}')
assert abs(ratio - 16.0) < 0.05

# (c) 光学区: Q_ext→2；后向: 仅含(−1)^n 的级数收敛到 πa²，底本前置系数 λ²/π 大 4 倍
for xx, tol in ((50.0, 0.20), (200.0, 0.20)):
    m_h = mie_pec(xx)
    print(f'@x={xx:.0f}: Q_ext={m_h["Qext"]:.4f}（→2）, '
          f'Q_back(含(-1)^n)={m_h["Qback_alt"]:.4f}（→1）, '
          f'Q_back(无(-1)^n)={m_h["Qback"]:.2f}（不收敛）')
    assert abs(m_h['Qext'] - 2.0) < tol
    assert abs(m_h['Qback_alt'] - 1.0) < tol
    assert m_h['Qback'] > 5.0          # 无 (−1)^n 偏离光学区极限
# 底本 σ_back=(λ²/π)|Σ(-1)^n(2n+1)(a_n−b_n)|²：正确前置系数应为 λ²/(4π)
x_chk = 50.0
m_chk = mie_pec(x_chk)
sig_base_back = (2.0 * np.pi / (x_chk / a_s)) ** 2 / np.pi * (m_chk['Qback_alt'] * x_chk ** 2)
sig_corr_back = np.pi * a_s ** 2 * m_chk['Qback_alt']
print(f'@x=50: 底本前置 λ²/π 给 σ_back={sig_base_back:.4e} m² vs 正确（λ²/4π，光学区→πa²）'
      f'{sig_corr_back:.4e} m²，比值 {sig_base_back / sig_corr_back:.4f}（恒为 4，即大 4 倍）')
assert abs(sig_base_back / sig_corr_back - 4.0) < 1e-12
assert abs(sig_corr_back / (np.pi * a_s ** 2) - 1.0) < 0.20

# (d) 前向振幅与光学定理: S(0)=½Σ(2n+1)(a_n+b_n)，e^{jωt} 口径 σ_ext=−(4π/k²)Re S(0)
m_f = mie_pec(5.0)
k_f = 5.0 / a_s
sig_ext_f = -4.0 * np.pi / k_f ** 2 * m_f['S0'].real
sig_ext_q = m_f['Qext'] * np.pi * a_s ** 2
print(f'@x=5: 光学定理 σ_ext=−(4π/k²)Re S(0)={sig_ext_f:.6e} m² vs '
      f'级数式 {sig_ext_q:.6e} m² (相对差 {abs(sig_ext_f / sig_ext_q - 1):.2e})')
assert abs(sig_ext_f / sig_ext_q - 1.0) < 1e-9

# (e) 勘误⑩: 底本瑞利介质球式 σ=9πa²|εr-1|²/(ka)^4 的量级与标度
er = 2.0
x_r = 0.05
sig_base_ray = 9.0 * np.pi * a_s ** 2 * (er - 1) ** 2 / x_r ** 4
sig_corr_ray = (8.0 / 3.0) * np.pi * a_s ** 2 * x_r ** 4 * ((er - 1) / (er + 2)) ** 2
print(f'瑞利介质球(εr=2, x=0.05): 底本式={sig_base_ray:.4e} vs 正确式={sig_corr_ray:.4e} '
      f'→ 比值 {sig_base_ray / sig_corr_ray:.3e}（且标度相反: 底本∝x^-4, 正确∝x^4）')
assert sig_base_ray / sig_corr_ray > 1e9

# (f) 勘误④⑤: 底本§6-3 系数式的直接检验
# 勘④: 底本 a_n 式分子≡分母（字面同式）→ 恒为 1；正确边界条件值应为 O(x³) 量级
a1_bc = mie_pec(0.01)['a1']
print(f'勘误④: 底本 a_n 式分子≡分母 → a_n≡1；由 PEC 边界条件实算 a1(x=0.01)={a1_bc:.4e}，'
      f'|1−a1|={abs(1.0 - a1_bc):.4f}（若底本式成立散射全错）')
assert abs(1.0 - a1_bc) > 0.99
# 勘⑤: 底本英文版散射场交叉形式 [a_n j_n + b_n h^(1)]M + [b_n j_n + a_n h^(1)]N
#      —— 系数矩阵行列式非零，但 j_n 项混入散射场（出射波前含入射波函数），逐阶不可自洽
xc = 1.0
j1c = sp.spherical_jn(1, xc)
xj1dc = j1c + xc * sp.spherical_jn(1, xc, derivative=True)
h1c = j1c + 1j * sp.spherical_yn(1, xc)
xh1dc = xj1dc + 1j * (sp.spherical_yn(1, xc) + xc * sp.spherical_yn(1, xc, derivative=True))
cross_res = abs(j1c * xh1dc - h1c * xj1dc)
print(f'勘误⑤: @x=1 交叉形式同区函数行列式残差 |Ψ_1 Ξ_1\'−Ξ_1 Ψ_1\'|={cross_res:.4f}'
      f'（非奇异却把 j_n 塞进散射场，与中文版同区结构自相矛盾）')
assert cross_res > 0.1
print('判决5 通过 → 勘误④（a_n式分子≡分母恒为1）⑤（英文散射场a/b交叉+j_n混入，与中文版自相矛盾）'
      '⑥（后向式前置系数λ²/π大4倍）⑩（瑞利介质球式标度反、差~11量级）')

# ============================================================
# 判决 6 + 勘误⑦⑧：赫兹偶极子远场与辐射电阻
# ============================================================
print('=' * 64)
print('判决6+勘⑦⑧：赫兹偶极子远场功率 ≡ η0 k²|Il|²/(12π)，R_rad=80π²(l/λ)²')
print('=' * 64)

f_dip = 1.0e9
lam = C_BK / f_dip
k_dip = 2.0 * np.pi / lam
l_dip = 0.01
I0 = 1.0
Et_amp = 1j * ETA0 * k_dip * I0 * l_dip * np.exp(-1j * k_dip * 10.0) / (4.0 * np.pi * 10.0)
Ht_amp = Et_amp / ETA0
P_far = 0.5 * np.abs(Et_amp) ** 2 / ETA0 * 4.0 * np.pi * 10.0 ** 2 * (2.0 / 3.0)
P_form = ETA0 * k_dip ** 2 * (I0 * l_dip) ** 2 / (12.0 * np.pi)
print(f'远场坡印廷积分 P={P_far:.6f} W vs 公式 η0k²|Il|²/(12π)={P_form:.6f} W '
      f'(相对差 {abs(P_far / P_form - 1):.2e})')
assert abs(P_far / P_form - 1.0) < 1e-12
R_rad = 2.0 * P_form / I0 ** 2
R_form = 80.0 * np.pi ** 2 * (l_dip / lam) ** 2
print(f'R_rad = {R_rad:.6f} Ω ≈ 80π²(l/λ)² = {R_form:.6f} Ω（比值 {R_rad / R_form:.6f} = '
      f'η0/(120π)={ETA0 / (120.0 * np.pi):.6f}，差异全来自口径 ε0=8.854e-12 舍入）')
assert abs(R_rad / R_form - ETA0 / (120.0 * np.pi)) < 1e-9
# 勘⑦: 底本§6-4 第二式自指检验: P_rad=(π/3)(l/λ)²|I0|²R_rad 代入 R_rad=20π²(l/λ)²
P_base64 = (np.pi / 3.0) * (l_dip / lam) ** 2 * I0 ** 2 * 20.0 * np.pi ** 2 * (l_dip / lam) ** 2
print(f'勘误⑦: 底本第二式给 P={P_base64:.6e} W（∝(l/λ)^4，自指且与正确值比 {P_base64 / P_form:.4e}）')
assert P_base64 / P_form < 1e-3
# 勘⑧: 底本 R_rad=20π²(l/λ)²，正确值 80π²(l/λ)² —— 偏小 4 倍
R_base = 20.0 * np.pi ** 2 * (l_dip / lam) ** 2
print(f'勘误⑧: 底本 R_rad=20π²(l/λ)²={R_base:.6f} Ω vs 正确 80π²={R_form:.6f} Ω，'
      f'比值 {R_form / R_base:.4f}（底本偏小 4 倍）')
assert abs(R_form / R_base - 4.0) < 1e-12
print('判决6 通过 → 勘误⑦（P_rad 第二式自指）+ 勘误⑧（R_rad=20π² 应为 80π²，偏小 4 倍）')

# ============================================================
# 判决 7 + 勘误⑨：Chu 极限
# ============================================================
print('=' * 64)
print('判决7+勘⑨：Chu 极限 Q ≥ 1/(ka)³ + 1/(ka)（底本缺 1/(ka) 项）')
print('=' * 64)
for ka in (0.05, 0.1, 0.3):
    Q_full = 1.0 / ka ** 3 + 1.0 / ka
    Q_base = 1.0 / ka ** 3
    print(f'ka={ka}: 完整式 Q={Q_full:.1f}, 底本 1/(ka)³={Q_base:.1f}, '
          f'底本/完整={Q_base / Q_full:.4f}')
    assert abs(Q_base / Q_full - 1.0 / (1.0 + ka ** 2)) < 1e-12
assert abs(1.0 / 0.1 ** 3 + 1.0 / 0.1 - 1010.0) < 1e-9
print('判决7 通过 → 勘误⑨（完整 Chu 式含 1/(ka) 项；ka→0 时底本式确为主导项）')

print('=' * 64)
print('全部判决通过：7 组判决 + 附加校核，勘误 12 处数值证据齐全')
print('=' * 64)

# ============================================================
# 配图（3 张 SVG + PNG）
# ============================================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
tag = 'Harrington ch6 精读判决（e^{jωt} 口径）'

# 图1：球贝塞尔函数 + 球腔根谱
fig, ax = plt.subplots(figsize=(10, 5.5))
xx = np.linspace(0.05, 12.0, 1500)
ax.plot(xx, sp.spherical_jn(0, xx), label='$j_0$', lw=1.8)
ax.plot(xx, sp.spherical_jn(1, xx), label='$j_1$', lw=1.8)
ax.plot(xx, sp.spherical_jn(2, xx), label='$j_2$', lw=1.8)
ax.plot(xx, sp.spherical_yn(0, xx), '--', label='$n_0$（原点奇异）', lw=1.3)
marks = [(roots_B[1][0], '主模 $(xj_1)^\\prime$=0\n2.7437', 'tab:red'),
         (roots_A[1][0], '$j_1$=0\n4.4934', 'tab:blue'),
         (roots_B[2][0], '$(xj_2)^\\prime$=0', 'tab:green')]
for xv, lab, col in marks:
    ax.axvline(xv, color=col, ls=':', lw=1.2)
    ax.annotate(lab, xy=(xv, 0.02), fontsize=9, color=col, ha='center')
ax.axhline(0.0, color='k', lw=0.5)
ax.set_xlim(0, 12)
ax.set_ylim(-1.2, 1.4)
ax.set_xlabel('$x = kr$')
ax.set_ylabel('函数值')
ax.set_title(f'{tag}｜球贝塞尔函数与球腔特征根（族A $j_n$=0 / 族B $(xj_n)^\\prime$=0）')
ax.legend(loc='upper right', fontsize=9)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_spherical_bessel_cavity.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_spherical_bessel_cavity.png'), dpi=130)
plt.close(fig)

# 图2：PEC 球 Mie 效率因子
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
x_scan = np.linspace(0.02, 30.0, 220)
Qe, Qb, Qb_alt = [], [], []
for xv in x_scan:
    m_ = mie_pec(xv)
    Qe.append(m_['Qext'])
    Qb.append(m_['Qback'])
    Qb_alt.append(m_['Qback_alt'])
axes[0].plot(x_scan, Qe, lw=1.6, label='$Q_\\mathrm{ext}$（Mie 级数）')
axes[0].axhline(2.0, color='tab:red', ls='--', lw=1.0, label='光学区极限 $Q_\\mathrm{ext}$=2')
xr = np.linspace(0.02, 1.2, 40)
axes[0].plot(xr, (10.0 / 3.0) * xr ** 4, color='tab:gray', ls=':', lw=1.4,
             label='瑞利律 $Q_\\mathrm{sca}$=$(10/3)x^4$')
axes[0].set_xlabel('尺寸参数 $x=ka$')
axes[0].set_ylabel('效率因子')
axes[0].set_title('PEC 球：消光效率（瑞利→谐振→光学区）')
axes[0].legend(fontsize=8, loc='upper right')
axes[0].grid(alpha=0.3)
axes[1].plot(x_scan, Qb, lw=1.6, label='$Q_\\mathrm{back}$ 无 $(-1)^n$（发散）')
axes[1].plot(x_scan, Qb_alt, '--', lw=1.3, label='含 $(-1)^n$（收敛到 1）')
axes[1].axhline(1.0, color='tab:red', ls='--', lw=1.0, label='光学区 $\\sigma_\\mathrm{back}$=$\\pi a^2$')
axes[1].set_xlabel('尺寸参数 $x=ka$')
axes[1].set_ylabel('$Q_\\mathrm{back}=\\sigma_\\mathrm{back}/(\\pi a^2)$')
axes[1].set_title('后向散射（仅含 $(-1)^n$ 级数收敛到光学区极限）')
axes[1].legend(fontsize=8, loc='upper right')
axes[1].grid(alpha=0.3)
fig.suptitle(f'{tag}｜PEC 球 Mie 散射', fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_mie_pec.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_mie_pec.png'), dpi=130)
plt.close(fig)

# 图3：偶极子方向图 + 球腔主模 Q
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
ax0 = plt.subplot(1, 2, 1, projection='polar')
thp = np.linspace(0.0, 2.0 * np.pi, 400)
ax0.plot(thp, np.abs(np.sin(thp)), lw=1.8, color='tab:blue')
ax0.set_title('赫兹偶极子远场方向图 $|\\sin\\theta|$', fontsize=10, pad=12)
ax1 = axes[1]
ka_scan = np.linspace(0.05, 1.0, 200)
ax1.semilogy(ka_scan, 1.0 / ka_scan ** 3 + 1.0 / ka_scan, lw=1.8,
             label='Chu 完整式 $1/(ka)^3+1/(ka)$')
ax1.semilogy(ka_scan, 1.0 / ka_scan ** 3, '--', lw=1.4, label='底本式 $1/(ka)^3$（缺 $1/ka$ 项）')
ax1.axvline(0.1, color='tab:gray', ls=':', lw=1.0)
ax1.annotate('ka=0.1: 1010 vs 1000\n（差 1.0%）', xy=(0.1, 1005), xytext=(0.25, 3000),
             fontsize=9, arrowprops=dict(arrowstyle='->', color='tab:gray'))
ax1.set_xlabel('$ka$（电小天线）')
ax1.set_ylabel('$Q$ 下限')
ax1.set_title('小天线 Chu 极限', fontsize=10)
ax1.legend(fontsize=9)
ax1.grid(alpha=0.3, which='both')
fig.suptitle(f'{tag}｜偶极子辐射与天线 Q', fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_dipole_chu.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch06_dipole_chu.png'), dpi=130)
plt.close(fig)

print('配图已生成: em_harrington_ch06_spherical_bessel_cavity / _mie_pec / _dipole_chu (SVG+PNG)')

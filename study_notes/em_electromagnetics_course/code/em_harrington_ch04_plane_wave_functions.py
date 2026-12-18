# -*- coding: utf-8 -*-
"""
Harrington《Time-Harmonic Electromagnetic Fields》ch4 Plane Wave Functions / 平面波函数
底本：study_notes/harrington/notes/ch04_plane_waves.md（精洗版，pp.144-230）
时谐约定：e^{jωt}、传播因子 e^{-γz}；底本口径常数：
    EPS0=8.854e-12 F/m, MU0=4π×10^-7 H/m, C_BK=2.99796e8 m/s, η0=376.734 Ω

内容：
  判决1  分离变量自洽（亥姆霍兹数值代入 + 分离方程）
  判决2  WR-90 矩形波导 TE10（fc/β/λg/η_TE/vp·vg/η_TE·η_TM/导体衰减 0.108 dB/m）
  判决3  圆波导贝塞尔根（J1' 首根 1.8412、J0 首根 2.4048、单模窗比 1.306、双极化正交）
  判决4  对称介质 slab 特征方程数值解（β∈(k2,k1) + 模数=floor(2V/π)+1 → 勘误⑥）
  判决5  E/H 面 T 结 S 矩阵酉性（E 通 / H 底本残差 0.5 / 修正后通）
  判决6  矩形波导模正交 + TE10 功率重构式 ≡ 坡印廷直接积分（勘误④）
  勘误① §4-7 H 面 T 结 S 矩阵非酉
  勘误② §4-8 带状线"有效介电常数"实为微带线公式（带状线 ε_eff≡εr）
  勘误③ §4-8 Z0 两式自相矛盾（0.441 vs 1.441），FD 电容独立求解判决
  勘误④ §4-6 TE 功率式乱码，重构并数值验证
  勘误⑤ §4-7 小孔耦合 r0² 应为 r0³（SI 量纲判决）
  勘误⑥ §4-5 slab 模数公式多乘 n1

图（脚本相对路径）：
  figures/em_harrington_ch04_dispersion_wr90.svg/.png
  figures/em_harrington_ch04_slab_modes.svg/.png
  figures/em_harrington_ch04_orthogonality_smatrix.svg/.png
"""
import math
import cmath
import numpy as np
from scipy import special
from scipy.optimize import brentq
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")

EPS0 = 8.854e-12
MU0 = 4.0e-7 * math.pi
C_BK = 2.99796e8                 # 底本口径光速
ETA0 = math.sqrt(MU0 / EPS0)     # 376.734 Ω
SIGMA_CU = 5.8e7

print("=" * 78)
print("Harrington ch4 Plane Wave Functions —— 判决 6 组 + 勘误 6 处（全部数值证据）")
print("=" * 78)

# ----------------------------------------------------------------------
# 判决1 分离变量：ψ=XYZ 数值代入亥姆霍兹 ∇²ψ+k²ψ=0
# ----------------------------------------------------------------------
print("\n[判决1] 分离变量自洽（直角坐标）")
rng = np.random.default_rng(42)
kx, ky, kz = 3.0, 4.0, 5.0                # 分离常数（rad/m），k²=kx²+ky²+kz²
k = math.sqrt(kx**2 + ky**2 + kz**2)
h = 1e-3
def psi(x, y, z):
    return math.cos(kx * x) * math.cos(ky * y) * cmath.exp(-1j * kz * z)
def d2_4th(fp2, fp1, f0, fm1, fm2):
    """四阶五点二阶导数（截断误差 O(h⁴f⁽⁶⁾)，机器精度下残差 ~1e-10）"""
    return (-fp2 + 16 * fp1 - 30 * f0 + 16 * fm1 - fm2) / (12 * h * h)
res_max = 0.0
for _ in range(50):
    x0, y0, z0 = rng.uniform(-0.5, 0.5, 3)
    p0 = psi(x0, y0, z0)
    lap = (d2_4th(psi(x0 + 2*h, y0, z0), psi(x0 + h, y0, z0), p0, psi(x0 - h, y0, z0), psi(x0 - 2*h, y0, z0))
         + d2_4th(psi(x0, y0 + 2*h, z0), psi(x0, y0 + h, z0), p0, psi(x0, y0 - h, z0), psi(x0, y0 - 2*h, z0))
         + d2_4th(psi(x0, y0, z0 + 2*h), psi(x0, y0, z0 + h), p0, psi(x0, y0, z0 - h), psi(x0, y0, z0 - 2*h)))
    res_max = max(res_max, abs(lap + k**2 * p0) / abs(p0))
print(f"  亥姆霍兹残差（50 随机点，四阶五点差分）: {res_max:.3e} ≤ 1e-8")
assert res_max < 1e-8
print(f"  分离方程 kx²+ky²+kz²=k²: {kx**2+ky**2+kz**2:.6f} vs k²={k**2:.6f}（构造恒等）✓")

# ----------------------------------------------------------------------
# 判决2 WR-90 矩形波导 TE10 全参数
# ----------------------------------------------------------------------
print("\n[判决2] WR-90 矩形波导 TE10（a=2.286cm, b=1.016cm）")
a_wg, b_wg = 0.02286, 0.01016
f_op = 10e9
fc10 = C_BK / (2 * a_wg)                       # 主模截止
kc10 = math.pi / a_wg
k_op = 2 * math.pi * f_op / C_BK
beta10 = math.sqrt(k_op**2 - kc10**2)
lam_g = 2 * math.pi / beta10
vp = 2 * math.pi * f_op / beta10
vg = C_BK**2 / vp
eta_TE = ETA0 / math.sqrt(1 - (fc10 / f_op)**2)
eta_TM = ETA0 * math.sqrt(1 - (fc10 / f_op)**2)
print(f"  fc(TE10) = {fc10/1e9:.4f} GHz；f=10GHz: β={beta10:.2f} rad/m, λg={lam_g*1e3:.2f} mm")
print(f"  vp={vp/1e8:.4f}×10^8 m/s (>c), vg={vg/1e8:.4f}×10^8 m/s (<c), vp·vg/c²={vp*vg/C_BK**2:.12f}")
print(f"  η_TE={eta_TE:.1f} Ω, η_TM={eta_TM:.1f} Ω, η_TE·η_TM/η0²={eta_TE*eta_TM/ETA0**2:.12f}")
assert abs(vp * vg / C_BK**2 - 1) < 1e-10
assert abs(eta_TE * eta_TM / ETA0**2 - 1) < 1e-12
# 导体衰减（TE10 式）：αc = Rs/(bη√(1-(fc/f)²)) · (1+2b/a·(fc/f)²)
Rs = math.sqrt(math.pi * f_op * MU0 / SIGMA_CU)
alpha_c = Rs / (b_wg * ETA0 * math.sqrt(1 - (fc10/f_op)**2)) * (1 + 2*b_wg/a_wg*(fc10/f_op)**2)
print(f"  Rs(铜)={Rs*1e3:.3f} mΩ, αc={alpha_c:.5f} Np/m = {alpha_c*8.68589:.4f} dB/m（工程参考≈0.11 dB/m）")
assert abs(alpha_c * 8.68589 - 0.108) < 0.005
# 介质损耗式：αd = k·tanδ/(2√(1-(fc/f)²))（等价 k²tanδ/2β）
tand = 1e-3
alpha_d = k_op * tand / (2 * math.sqrt(1 - (fc10/f_op)**2))
alpha_d_alt = k_op**2 * tand / (2 * beta10)
print(f"  αd 双式一致性（tanδ=1e-3 填充）: {alpha_d:.6f} vs {alpha_d_alt:.6f} Np/m，相对差 {abs(alpha_d/alpha_d_alt-1):.2e}")
assert abs(alpha_d / alpha_d_alt - 1) < 1e-12

# ----------------------------------------------------------------------
# 判决3 圆波导贝塞尔根 + 双极化正交
# ----------------------------------------------------------------------
print("\n[判决3] 圆波导（半径 a=1cm）")
p11_TE = special.jnp_zeros(1, 1)[0]       # J1'(x)=0 首根 → TE11
p01_TM = special.jn_zeros(0, 1)[0]        # J0(x)=0 首根 → TM01
p21_TE = special.jnp_zeros(2, 1)[0]       # J2' 首根 → TE21
a_circ = 0.01
fc_TE11 = p11_TE / (2 * math.pi * a_circ * math.sqrt(MU0 * EPS0))
fc_TM01 = p01_TM / (2 * math.pi * a_circ * math.sqrt(MU0 * EPS0))
print(f"  p'11(J1'首根)={p11_TE:.4f}（底本≈1.841✓）, p01(J0首根)={p01_TM:.4f}, p'21={p21_TE:.4f}")
print(f"  单模窗比 TM01/TE11 = {fc_TM01/fc_TE11:.4f}；a=1cm: fc(TE11)={fc_TE11/1e9:.3f} GHz, fc(TM01)={fc_TM01/1e9:.3f} GHz")
assert abs(p11_TE - 1.8412) < 5e-4
assert abs(p01_TM - 2.4048) < 5e-4
# TE11 双极化正交：横向场 ∝ cosφ 与 sinφ，截面内积 ∫cosφ·sinφ ρdρdφ
nr, nphi = 120, 360
rho = np.linspace(0, a_circ, nr)
phi = np.linspace(0, 2 * math.pi, nphi, endpoint=False)
RHO, PHI = np.meshgrid(rho, phi, indexing="ij")
pol1 = np.cos(PHI)
pol2 = np.sin(PHI)
inner = np.sum(pol1 * pol2 * RHO) * (rho[1] - rho[0]) * (phi[1] - phi[0])
norm1 = np.sum(pol1**2 * RHO) * (rho[1] - rho[0]) * (phi[1] - phi[0])
print(f"  TE11 双极化正交: ∫cosφ·sinφ·ρdρdφ / ∫cos²φ·ρdρdφ = {inner/norm1:.3e} ≤ 1e-14")
assert abs(inner / norm1) < 1e-13

# ----------------------------------------------------------------------
# 判决4 + 勘误⑥ 对称介质 slab：特征方程数值解 + 模数公式
# ----------------------------------------------------------------------
print("\n[判决4/勘误⑥] 对称介质 slab（n1=1.5, n2=1.45, λ0=1.55µm, 2d=10µm）")
n1, n2, lam0, d_slab = 1.5, 1.45, 1.55e-6, 5e-6
k0_slab = 2 * math.pi / lam0
NA = math.sqrt(n1**2 - n2**2)
V_slab = k0_slab * d_slab * NA
print(f"  NA={NA:.5f}, V=k0·d·NA={V_slab:.4f}, 2V/π={2*V_slab/math.pi:.4f}")

def slab_roots(V):
    """对称 slab 导模：偶模 u·tan u = w，奇模 -u·cot u = w，u²+w²=V²。
    按单调分支枚举（每分支恰一根，规避 tan 极点伪根）：
      偶分支 k: u∈(kπ, kπ+π/2)，kπ < V
      奇分支 k: u∈(kπ+π/2, (k+1)π)，kπ+π/2 < V
    分支总数恒等于 floor(2V/π)+1。"""
    roots = []
    eps = 1e-9
    def w_of(u):
        return math.sqrt(max(V**2 - u**2, 0.0))
    k = 0
    while k * math.pi < V:                       # 偶模分支
        lo, hi = k * math.pi + eps, k * math.pi + math.pi / 2 - eps
        if hi > lo:
            f = lambda u: u * math.tan(u) - w_of(u)
            if f(lo) * f(hi) < 0:
                roots.append(("even", brentq(f, lo, hi)))
        k += 1
    k = 0
    while k * math.pi + math.pi / 2 < V:         # 奇模分支
        lo, hi = k * math.pi + math.pi / 2 + eps, (k + 1) * math.pi - eps
        if hi > lo:
            f = lambda u: -u / math.tan(u) - w_of(u)
            if f(lo) * f(hi) < 0:
                roots.append(("odd", brentq(f, lo, hi)))
        k += 1
    return sorted(roots, key=lambda t: t[1])

modes = slab_roots(V_slab)
n_modes = len(modes)
n_formula = math.floor(2 * V_slab / math.pi) + 1
lam1 = lam0 / n1
n_base_text = math.floor(4 * d_slab * math.sqrt(n1**2 - n2**2) / lam1)
print(f"  数值求根：{n_modes} 个导模（" + ", ".join(f"{t}:{u:.4f}" for t, u in modes) + "）")
print(f"  模数公式判决：floor(2V/π)+1 = {n_formula} ✓ 与数值一致；底本式 floor(4d√(n1²-n2²)/λ1) = {n_base_text} ✗（多乘 n1={n1}）")
assert n_modes == n_formula
assert n_base_text != n_modes
for t, u in modes:
    w = math.sqrt(V_slab**2 - u**2)
    beta_m = math.sqrt((k0_slab * n1)**2 - (u / d_slab)**2)
    assert k0_slab * n2 < beta_m < k0_slab * n1, "导模 β 必须落在 (k2, k1)"
print(f"  全部导模 β∈(k0n2, k0n1) ✓（底本导模存在条件复现）")
ratio_err = (4 * d_slab * math.sqrt(n1**2 - n2**2) / lam1) / (2 * V_slab / math.pi)
print(f"  底本式/正确式之比 = {ratio_err:.4f} ≡ n1（勘误⑥定量）")

# ----------------------------------------------------------------------
# 判决5 + 勘误① E/H 面 T 结 S 矩阵酉性
# ----------------------------------------------------------------------
print("\n[判决5/勘误①] T 结 S 矩阵酉性（[S][S]†=I）")
s2 = 1 / math.sqrt(2)
S_E = np.array([[0, s2, s2],
                [s2, -0.5, 0.5],
                [s2, 0.5, -0.5]])
S_H_base = np.array([[-0.5, s2, s2],
                     [s2, 0, 0],
                     [s2, 0, 0]])
S_H_fix = np.array([[0.0, s2, s2],          # 标准理想 H 面 tee（E 臂匹配 S11=0）
                    [s2, 0.5, -0.5],
                    [s2, -0.5, 0.5]])
def unitarity_res(S):
    return np.max(np.abs(S @ S.conj().T - np.eye(3)))
r_E, r_Hb, r_Hf = unitarity_res(S_E), unitarity_res(S_H_base), unitarity_res(S_H_fix)
print(f"  E 面 tee（底本）: ||SS†-I||max = {r_E:.3e} ✓ 酉")
print(f"  H 面 tee（底本）: ||SS†-I||max = {r_Hb:.3e} ✗ 非酉 —— 与 §4-4 无损耗酉性判据自相矛盾（勘误①）")
print(f"  H 面 tee（修正为标准理想形 [[0,1/√2,1/√2],[1/√2,1/2,-1/2],[1/√2,-1/2,1/2]]）: ||SS†-I||max = {r_Hf:.3e} ✓ 酉")
assert r_E < 1e-14
assert abs(r_Hb - 0.5) < 1e-12
assert r_Hf < 1e-14
sym_res = max(np.max(np.abs(S_E - S_E.T)), np.max(np.abs(S_H_fix - S_H_fix.T)))
print(f"  互易性 [S]=[S]^T: E tee 与修正 H tee 对称残差 {sym_res:.3e} ✓")

# ----------------------------------------------------------------------
# 判决6 + 勘误④ 矩形波导模正交 + TE10 功率重构
# ----------------------------------------------------------------------
print("\n[判决6/勘误④] 矩形波导模正交性与功率（WR-90 @10GHz）")
mu = MU0
om = 2 * math.pi * f_op

def rect_mode_fields(m, n, kind, H0=1.0, E0=1.0):
    """返回向量化横向场函数 (X,Y) -> (Ex, Ey, Hx, Hy)，传播因子 e^{-jβz} 已分离。
    β 用 cmath.sqrt：凋落模（10GHz 下 TE01/TM11）得纯虚 β，正交性不受影响。"""
    kc2 = (m * math.pi / a_wg)**2 + (n * math.pi / b_wg)**2
    beta_m = cmath.sqrt(k_op**2 - kc2)
    if kind == "TE":
        def f(X, Y):
            Ex = 1j * om * mu / kc2 * H0 * (n * math.pi / b_wg) * np.cos(m*math.pi*X/a_wg) * np.sin(n*math.pi*Y/b_wg)
            Ey = -1j * om * mu / kc2 * H0 * (m * math.pi / a_wg) * np.sin(m*math.pi*X/a_wg) * np.cos(n*math.pi*Y/b_wg)
            Hx = 1j * beta_m / kc2 * H0 * (m * math.pi / a_wg) * np.sin(m*math.pi*X/a_wg) * np.cos(n*math.pi*Y/b_wg)
            Hy = 1j * beta_m / kc2 * H0 * (n * math.pi / b_wg) * np.cos(m*math.pi*X/a_wg) * np.sin(n*math.pi*Y/b_wg)
            return Ex, Ey, Hx, Hy
    else:
        eps = EPS0
        def f(X, Y):
            Ex = -1j * beta_m / kc2 * E0 * (m * math.pi / a_wg) * np.cos(m*math.pi*X/a_wg) * np.sin(n*math.pi*Y/b_wg)
            Ey = -1j * beta_m / kc2 * E0 * (n * math.pi / b_wg) * np.sin(m*math.pi*X/a_wg) * np.cos(n*math.pi*Y/b_wg)
            Hx = 1j * om * eps / kc2 * E0 * (n * math.pi / b_wg) * np.sin(m*math.pi*X/a_wg) * np.cos(n*math.pi*Y/b_wg)
            Hy = -1j * om * eps / kc2 * E0 * (m * math.pi / a_wg) * np.cos(m*math.pi*X/a_wg) * np.sin(n*math.pi*Y/b_wg)
            return Ex, Ey, Hx, Hy
    return f

def cross_power(mode_a, mode_b, nx=240, ny=160):
    """∫∫ ½(E_a × H_b*)·ẑ dS。均匀网格复合梯形积分：
    模场为整数阶三角多项式，DCT-I 型离散正交性保证交叉项机器精度归零。"""
    xs = np.linspace(0, a_wg, nx + 1)
    ys = np.linspace(0, b_wg, ny + 1)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Ex_a, Ey_a, _, _ = mode_a(X, Y)
    _, _, Hx_b, Hy_b = mode_b(X, Y)
    Sz = Ex_a * np.conj(Hy_b) - Ey_a * np.conj(Hx_b)
    return 0.5 * np.trapz(np.trapz(Sz, ys, axis=1), xs, axis=0)

TE10 = rect_mode_fields(1, 0, "TE")
TE20 = rect_mode_fields(2, 0, "TE")
TE01 = rect_mode_fields(0, 1, "TE")
TM11 = rect_mode_fields(1, 1, "TM")
pairs = [("TE10", "TE20", TE10, TE20), ("TE10", "TE01", TE10, TE01),
         ("TE10", "TM11", TE10, TM11), ("TE20", "TM11", TE20, TM11)]
max_cross = 0.0
P_self = cross_power(TE10, TE10).real
for na, nb, fa, fb in pairs:
    c = cross_power(fa, fb)
    rel = abs(c) / P_self
    max_cross = max(max_cross, rel)
    print(f"  ⟨{na}|{nb}⟩ 交叉复功率/自功率 = {rel:.3e}")
print(f"  模间正交最大残差 {max_cross:.3e} ≤ 1e-10 ✓（底本 §4-6 正交关系复现）")
assert max_cross < 1e-10
# TE10 功率重构：P = ωμβH0²ab/(4kc²)（m,n 有一为 0 的归一），坡印廷直接积分验证
H0 = 1.0
P_formula = om * mu * beta10 * H0**2 * a_wg * b_wg / (4 * kc10**2)
P_num = P_self
print(f"  TE10 功率：重构式 P=ωμβH0²ab/(4kc²)={P_formula:.6f} W vs 直接积分 {P_num:.6f} W，相对差 {abs(P_formula/P_num-1):.3e}")
assert abs(P_formula / P_num - 1) < 1e-9
print("  底本 §4-6 功率式乱码（k_c²/k_c²‖），以上重构式即其正确形态（勘误④）")

# ----------------------------------------------------------------------
# 勘误② 带状线"有效介电常数"实为微带线公式
# ----------------------------------------------------------------------
print("\n[勘误②] 带状线有效介电常数")
eps_r = 4.0
wb = 2.0
eps_eff_base = (eps_r + 1) / 2 + (eps_r - 1) / 2 / math.sqrt(1 + 12 / wb)
v_err = math.sqrt(eps_r / eps_eff_base)
print(f"  底本式（εr={eps_r}, w/b={wb}）: ε_eff={eps_eff_base:.4f}，而带状线全埋入均匀介质 → 纯 TEM，ε_eff≡εr={eps_r}")
print(f"  偏差 {(eps_eff_base/eps_r-1)*100:.1f}%；相速度因此偏高 √(εr/ε_eff)={v_err:.4f} 倍（+{(v_err-1)*100:.1f}%）")
assert abs(eps_eff_base / eps_r - 1) > 0.1
print("  该式实为微带线 ε_eff 公式（12h/w 项为开放场边缘修正），误植于带状线条目")

# ----------------------------------------------------------------------
# 勘误③ 带状线 Z0 两式矛盾 + FD 电容独立判决
# ----------------------------------------------------------------------
print("\n[勘误③] 带状线特性阻抗：0.441 vs 1.441，FD 拉普拉斯独立求解")
eps_r2 = 2.25
wb2 = 1.0
Z0_cohn = 30 * math.pi / math.sqrt(eps_r2) / (wb2 + 0.441)     # 第一式（Cohn 原式）
Z0_alt = 30 * math.pi / math.sqrt(eps_r2) / (wb2 + 1.441)       # 第二式（底本"w/b>0.35"）
print(f"  εr={eps_r2}, w/b={wb2}: 第一式(0.441)={Z0_cohn:.2f} Ω，第二式(1.441)={Z0_alt:.2f} Ω，相差 {(Z0_alt/Z0_cohn-1)*100:.1f}%")
# FD 独立判决（scipy 稀疏直接求解，无迭代收敛问题）：
# 全域 x∈[-2b,2b]（横向截断 2b，场按 ~e^{-π|x|/b} 衰减）、y∈[0,b]；
# 地板 y=0、y=b 与侧壁 x=±2b 均 V=0；条带 |x|≤w/2、y=b/2 置 V=1。
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
b_d = 1.0                       # 地板间距（归一）
w_d = wb2 * b_d
Lx = 4.0 * b_d
Nh = 100                        # 每 b 的网格数
nx, ny = int(Lx / b_d * Nh), int(b_d / b_d * Nh)
h = b_d / ny
assert abs(Lx / nx - h) < 1e-15, "要求正方形网格"
X = np.linspace(-Lx / 2, Lx / 2, nx + 1)
iy_mid = ny // 2                # ny 偶 → 中线恰在格点
strip_i = np.where(np.abs(X) <= w_d / 2 + 1e-12)[0]
strip_i = strip_i[(strip_i > 0) & (strip_i < nx)]      # 内部节点
N_int = (nx - 1) * (ny - 1)
Tx = sp.diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(nx - 1, nx - 1), format="csr")
Ty = sp.diags([1.0, -2.0, 1.0], [-1, 0, 1], shape=(ny - 1, ny - 1), format="csr")
A = (sp.kron(sp.eye(ny - 1), Tx) + sp.kron(Ty, sp.eye(nx - 1))).tocsr()
strip_p = (iy_mid - 1) * (nx - 1) + (strip_i - 1)      # 条带内部扁平索引
is_strip = np.zeros(N_int, dtype=bool)
is_strip[strip_p] = True
free = np.where(~is_strip)[0]
b_rhs = -A[free][:, strip_p].toarray() @ np.ones(len(strip_p))   # 外边界全 0，右端项仅来自条带
V_F = spsolve(A[free][:, free].tocsc(), b_rhs)
Vg = np.zeros((nx + 1, ny + 1))
jj = free // (nx - 1) + 1
ii = free % (nx - 1) + 1
Vg[ii, jj] = V_F
Vg[strip_i, iy_mid] = 1.0
# 能量法求 C：C = ε∫|∇V|²dA（V0=1），梯边（staggered）差分与离散解自洽
dVdx = (Vg[1:, :] - Vg[:-1, :]) / h
dVdy = (Vg[:, 1:] - Vg[:, :-1]) / h
energy = (np.sum(dVdx**2) + np.sum(dVdy**2)) * h * h
C = EPS0 * eps_r2 * energy
Z0_fd = math.sqrt(MU0 * EPS0 * eps_r2) / C
print(f"  FD 电容独立判决（{nx}×{ny} 网格直接解）: C={C*1e12:.2f} pF/m → Z0={Z0_fd:.2f} Ω")
print(f"  判决：FD 结果与第一式(0.441) 偏差 {abs(Z0_fd/Z0_cohn-1)*100:.1f}%，与第二式(1.441) 偏差 {abs(Z0_fd/Z0_alt-1)*100:.1f}% → 0.441 式正确，1.441 无据（勘误③）")
assert abs(Z0_fd / Z0_cohn - 1) < 0.05
assert abs(Z0_fd / Z0_alt - 1) > 0.3

# ----------------------------------------------------------------------
# 勘误⑤ 小孔耦合量纲判决（SI 指数代数）
# ----------------------------------------------------------------------
print("\n[勘误⑤] 小孔耦合式量纲（SI 指数：kg·m·s·A）")
def dims_mul(*terms):
    out = np.zeros(4)
    for t in terms:
        out += np.array(t)
    return out
OM = (0, 0, -1, 0)          # ω: s⁻¹
MU = (1, 1, -2, -2)         # μ: kg·m·s⁻²·A⁻²
R2 = (0, 2, 0, 0)           # r0²
R3 = (0, 3, 0, 0)           # r0³
GRADH = (0, -2, 0, 1)       # ∂H/∂x: A·m⁻²
HH = (0, -2, 0, 2)          # H·H': A²·m⁻²
AM = (0, 3, 0, 0)           # 磁极化率 α_m = 4r³/3（Bethe），量纲 m³
PWR = (1, 2, -3, 0)         # 功率 W
VM = (1, 1, -3, -1)         # V/m
d_base = dims_mul(OM, MU, R2, GRADH)
d_fix_struct = dims_mul(OM, MU, AM, HH) - np.array(PWR)
print(f"  底本式 ωμ·r0²·∂H/∂x 量纲指数 (kg,m,s,A) = {tuple(d_base.astype(int))} ≡ V/m ≠ 无量纲 ✗")
print(f"  Bethe 正确结构 ωμ·α_m·H·H'/P 量纲指数 = {tuple(d_fix_struct.astype(int))} ≡ 1 ✓（α_m=4r³/3）")
assert tuple(d_base.astype(int)) == (1, 1, -3, -1)      # V/m
assert tuple(d_fix_struct.astype(int)) == (0, 0, 0, 0)  # 无量纲
print("  判决：r0 应取三次方（磁极化率 α_m=4r³/3，量纲 m³）且耦合系数须含场/功率归一；底本 r0² 梯度式在 SI 下量纲为 V/m，无法充当无量纲耦合系数（勘误⑤）")

# ----------------------------------------------------------------------
# 图1 WR-90 TE10 色散关系
# ----------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fs = np.linspace(fc10 * 1.02, 18e9, 400)
ks = 2 * math.pi * fs / C_BK
betas = np.sqrt(ks**2 - kc10**2)
fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
ax.plot(ks / 1e3, betas / 1e3, lw=2.4, color="tab:blue", label="TE10 in WR-90")
kk = np.linspace(0, 2 * math.pi * 18e9 / C_BK, 100)
ax.plot(kk / 1e3, kk / 1e3, "--", color="gray", lw=1.4, label="light line (free space)")
ax.axvline(kc10 / 1e3, color="tab:red", ls=":", lw=1.6)
ax.annotate(f"kc={kc10:.1f} rad/m (fc={fc10/1e9:.3f} GHz)", xy=(kc10/1e3, 20),
            xytext=(kc10/1e3 + 40, 60), fontsize=9, color="tab:red",
            arrowprops=dict(arrowstyle="->", color="tab:red"))
f_mark = 10e9
k_mark = 2 * math.pi * f_mark / C_BK
b_mark = math.sqrt(k_mark**2 - kc10**2)
ax.plot(k_mark / 1e3, b_mark / 1e3, "o", color="tab:red", ms=7)
vp_m = 2 * math.pi * f_mark / b_mark
vg_m = C_BK**2 / vp_m
ax.annotate(f"10 GHz: vp={vp_m/1e8:.2f}e8 m/s (>c)\nvg={vg_m/1e8:.2f}e8 m/s (<c), vp·vg=c²",
            xy=(k_mark/1e3, b_mark/1e3), xytext=(k_mark/1e3 + 60, b_mark/1e3 - 120),
            fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("k or beta (rad/mm)")
ax.set_ylabel("beta (rad/mm)")
ax.set_title("WR-90 TE10 dispersion (Harrington ch4, verdict 2)")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_dispersion_wr90.svg"))
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_dispersion_wr90.png"), dpi=150)
plt.close(fig)

# ----------------------------------------------------------------------
# 图2 slab 模式：特征方程图解 + 模数公式判决
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=150)
ax = axes[0]
us = np.linspace(0.01, min(V_slab, 3 * math.pi) - 0.01, 4000)
rhs = np.sqrt(np.clip(V_slab**2 - us**2, 0, None))
lhs_e = us * np.tan(us)
lhs_o = -us / np.tan(us)
ax.plot(us, rhs, "k-", lw=2, label="w=sqrt(V²-u²)")
for seg, (lo, hi) in enumerate([(0, math.pi/2), (math.pi, 3*math.pi/2), (2*math.pi, 5*math.pi/2)]):
    m_ = np.where((us > lo) & (us < hi))[0]
    if len(m_):
        ax.plot(us[m_], lhs_e[m_], color="tab:blue", lw=1.8,
                label="even: u·tan u" if seg == 0 else None)
for seg, (lo, hi) in enumerate([(math.pi/2, math.pi), (3*math.pi/2, 2*math.pi)]):
    m_ = np.where((us > lo) & (us < hi))[0]
    if len(m_):
        ax.plot(us[m_], lhs_o[m_], color="tab:orange", lw=1.8,
                label="odd: -u·cot u" if seg == 0 else None)
for t, u in modes:
    ax.plot(u, math.sqrt(V_slab**2 - u**2), "o", color="tab:red", ms=6)
    ax.annotate(f"{t} u={u:.2f}", xy=(u, math.sqrt(V_slab**2 - u**2)),
                xytext=(u + 0.12, math.sqrt(V_slab**2 - u**2) + 0.35), fontsize=7.5)
ax.set_xlim(0, min(V_slab, 3 * math.pi))
ax.set_ylim(0, V_slab * 1.15)
ax.set_xlabel("u = kx·d")
ax.set_ylabel("w = alpha·d")
ax.set_title(f"Symmetric slab eigen-equations (V={V_slab:.2f}, {n_modes} guided modes)")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
ax = axes[1]
ds = np.linspace(0.2e-6, 12e-6, 300)
counts_num, counts_fix, counts_base = [], [], []
for dd in ds:
    Vv = k0_slab * dd * NA
    counts_num.append(len(slab_roots(Vv)))
    counts_fix.append(math.floor(2 * Vv / math.pi) + 1)
    counts_base.append(math.floor(4 * dd * math.sqrt(n1**2 - n2**2) / (lam0 / n1)))
ax.plot(ds * 1e6, counts_base, "r-", lw=2, label="base text: floor(4d·sqrt(n1²-n2²)/λ1)")
ax.plot(ds * 1e6, counts_fix, "b--", lw=2, label="corrected: floor(2V/pi)+1")
ax.plot(ds * 1e6, counts_num, "k:", lw=2.2, label="numerical root count")
ax.axvline(d_slab * 1e6, color="gray", ls=":", lw=1)
ax.annotate("d=5um: base=7, true=5", xy=(5, 5), xytext=(6.4, 3.2), fontsize=9,
            arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("half-thickness d (um), lambda0=1.55um, n1=1.5, n2=1.45")
ax.set_ylabel("number of guided TE modes")
ax.set_title("Mode-count formula verdict (erratum 6)")
ax.legend(fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_slab_modes.svg"))
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_slab_modes.png"), dpi=150)
plt.close(fig)

# ----------------------------------------------------------------------
# 图3 模正交矩阵 + S 矩阵酉性残差
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=150)
ax = axes[0]
names = ["TE10", "TE20", "TE01", "TM11"]
flds = [TE10, TE20, TE01, TM11]
M = np.zeros((4, 4))
for i in range(4):
    for j in range(4):
        M[i, j] = abs(cross_power(flds[i], flds[j])) / P_self
im = ax.imshow(M, cmap="viridis", vmin=0, vmax=1.05)
ax.set_xticks(range(4), names, fontsize=8)
ax.set_yticks(range(4), names, fontsize=8)
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{M[i,j]:.0e}" if M[i, j] < 1e-3 else f"{M[i,j]:.2f}",
                ha="center", va="center", fontsize=7,
                color="white" if M[i, j] > 0.5 else "black")
ax.set_title("Mode power orthogonality |<m|n>|/P10 (WR-90 @10GHz)")
fig.colorbar(im, ax=ax, shrink=0.85)
ax = axes[1]
bars = ax.bar(["E-tee\n(base)", "H-tee\n(base)", "H-tee\n(fixed)"],
              [r_E, r_Hb, r_Hf], color=["tab:green", "tab:red", "tab:blue"])
ax.set_yscale("log")
ax.axhline(1e-12, color="gray", ls="--", lw=1)
ax.text(2.35, 1.3e-12, "unitarity floor 1e-12", fontsize=8, color="gray")
for b, v in zip(bars, [r_E, r_Hb, r_Hf]):
    ax.text(b.get_x() + b.get_width()/2, max(v, 1e-16) * 1.6, f"{v:.1e}",
            ha="center", fontsize=8)
ax.set_ylabel("||SS†-I|| max")
ax.set_title("T-junction S-matrix unitarity (erratum 1)")
ax.set_ylim(1e-17, 2)
ax.grid(alpha=0.3, axis="y")
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_orthogonality_smatrix.svg"))
fig.savefig(os.path.join(OUT_DIR, "em_harrington_ch04_orthogonality_smatrix.png"), dpi=150)
plt.close(fig)

print("\n" + "=" * 78)
print("全部判决通过：判决6组 + 勘误6处，3 张图已输出至 figures/（脚本相对路径）")
print("  em_harrington_ch04_dispersion_wr90.svg/.png")
print("  em_harrington_ch04_slab_modes.svg/.png")
print("  em_harrington_ch04_orthogonality_smatrix.svg/.png")
print("=" * 78)

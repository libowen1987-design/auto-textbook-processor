#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harrington《Time-Harmonic Electromagnetic Fields》ch3 定理与概念 —— 判决与勘误数值验证
底本: study_notes/harrington 双语全本 ch3 段（§3-1～§3-13；§3-4、§3-9 缺失已标注）
口径: ε0 = 8.854e-12 F/m（底本舍入值，与 ch1/ch2 一致），μ0 = 4πe-7 H/m
判决 6 组 + 勘误 5 处数值证据，另产 3 张配图。
时间约定 e^{jωt}、外向波 e^{-jkR}（与底本一致）。
"""
import math
import cmath

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------- 常数（底本口径） ----------------
EPS0 = 8.854e-12
MU0 = 4.0e-7 * math.pi
C_BK = 1.0 / math.sqrt(EPS0 * MU0)      # 2.99792e8 m/s（底本舍入口径）
ETA0 = math.sqrt(MU0 / EPS0)             # 376.734 Ω
F0 = 1.0e9                               # 参考频率 1 GHz
LAM0 = C_BK / F0
K0 = 2.0 * math.pi / LAM0
print(f"[口径] c = {C_BK:.5e} m/s, eta0 = {ETA0:.3f} Ω, λ0 = {LAM0:.4f} m")

import os
FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")


def save(fig, name):
    fig.savefig(os.path.join(FIGDIR, name + ".svg"))
    fig.savefig(os.path.join(FIGDIR, name + ".png"), dpi=150)
    plt.close(fig)
    print(f"[fig] {name} saved")


# ============================================================
# 基础工具：赫兹偶极子全场（笛卡尔，任意取向/位置）——ch2 已验口径
# E = E_t_coeff * p_t + E_l_coeff * (p·R̂)R̂，Balanis (4-59)~(4-62) 口径
# ============================================================
def hertz_E(r_obs, r_src, p_vec, k=K0, eta=ETA0):
    """电偶极子矩 p=Il·û（A·m）在 r_obs 产生的电场（V/m）。"""
    Rv = np.asarray(r_obs, float) - np.asarray(r_src, float)
    R = np.linalg.norm(Rv)
    Rh = Rv / R
    p = np.asarray(p_vec, complex)
    p_l = np.dot(p, Rh) * Rh
    p_t = p - p_l
    ej = cmath.exp(-1j * k * R) / (4.0 * math.pi)
    coeff_t = -1j * eta * k * ej * (1.0 / R + 1.0 / (1j * k * R ** 2)
                                    - 1.0 / (k ** 2 * R ** 3))
    coeff_l = eta * ej * (1.0 / R ** 2 + 1.0 / (1j * k * R ** 3)) * 2.0
    # 符号约定（e^{jωt}、e^{-jkR}）：Balanis E_θθ̂ 中 θ̂ = ẑcosθ − ...，
    # p_t = p − (p·R̂)R̂ = −Il·sinθ·θ̂，故横向系数带负号（−jηk）
    # 本式经三关验证：∇×E=−jωμH 残差 6e-9；准静态极限；远场极限
    # 注：l 分量系数含 2（E_r = η Il cosθ/(2π) [...] = 2·η/(4π) [...]）
    return coeff_t * p_t + coeff_l * p_l


# ---------- 判决 1：洛伦兹互易 ⟨a,b⟩ = ⟨b,a⟩ ----------
def reaction(pa, rb, pb, ra):
    """⟨a,b⟩ = E_a(r_b)·p_b（反应为双线性、非共轭内积）；偶极子矩已含 Il。"""
    return complex(np.dot(hertz_E(rb, ra, pa), pb))


ra0 = np.array([0.0, 0.0, 0.0])
pa0 = np.array([0.0, 0.0, 1.0 + 0j])                 # a: z 向
ub = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
pb0 = ub.astype(complex)                              # b: (1,1,1) 向
seps = np.linspace(0.3 * LAM0, 5.0 * LAM0, 48)
re_ab, im_ab, re_ba, im_ba, rel_diff_rec = [], [], [], [], []
for d in seps:
    rb0 = np.array([d, 0.37 * d, 0.0])                # 一般位置，避免对称平凡化
    ab = reaction(pa0, rb0, pb0, ra0)
    ba = reaction(pb0, ra0, pa0, rb0)
    re_ab.append(ab.real); im_ab.append(ab.imag)
    re_ba.append(ba.real); im_ba.append(ba.imag)
    assert not (cmath.isnan(ab) or cmath.isnan(ba))
    rel_diff_rec.append(abs(ab - ba) / max(abs(ab), 1e-300))
max_rec_diff = max(rel_diff_rec)
assert max_rec_diff < 1e-9, f"互易性破坏: {max_rec_diff}"
print(f"[判1] 洛伦兹互易 ⟨a,b⟩=⟨b,a⟩：48 个间距最大相对差 {max_rec_diff:.3e} ✓")

# ---------- 判决 2：对偶变换保麦氏方程 + T⁴=I ----------
rng = np.random.default_rng(42)


def dual_map(E, H, J, M, eps, mu):
    """底本 §3-2 对偶变换（补全缺失的 M→-J 行）：(E,H,J,M,ε,μ)→(H,-E,M,-J,μ,ε)。"""
    return H.copy(), -E.copy(), M.copy(), -J.copy(), mu, eps


E1 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
H1 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
J1 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
M1 = rng.standard_normal(3) + 1j * rng.standard_normal(3)
eps1, mu1 = 2.3 * EPS0, 4.7 * MU0

# 结构守恒：连续施加对偶映射，T² = -I（全部四量），T⁴ = I
st = (E1, H1, J1, M1, eps1, mu1)
states = [st]
for _ in range(4):
    st = dual_map(*st)
    states.append(st)
E3, H3, J3, M3, eps3, mu3 = states[2]
E5, H5, J5, M5, eps5, mu5 = states[4]
assert np.allclose(E3, -E1) and np.allclose(H3, -H1) and np.allclose(J3, -J1) \
    and np.allclose(M3, -M1), "T² ≠ -I"
assert np.allclose(E5, E1) and np.allclose(H5, H1) and np.allclose(J5, J1) \
    and np.allclose(M5, M1) and eps5 == eps1 and mu5 == mu1, "T⁴ ≠ I"
print("[判2] 对偶变换 T²=-I、T⁴=I（含 J→M、M→-J、ε↔μ；底本表缺 M→-J 行，已补全验证）✓")

# 数值场论验证：平面波解在对偶映射下仍是平面波解
kvec = K0 * np.array([0.0, 0.0, 1.0])
E_pw = np.array([1.0 + 0j, 0.0, 0.0])
H_pw = np.cross(kvec, E_pw) / (K0 * ETA0)            # = ŷ/η0
# ∇×E = -jωμH 与 ∇×H = jωεE（平面波 e^{-jk·r}：∇× → -jk×）
# 即 jk×E - jωμH = 0，jk×H + jωεE = 0
res_E = np.linalg.norm(1j * np.cross(kvec, E_pw) - 1j * 2 * math.pi * F0 * MU0 * H_pw)
res_H = np.linalg.norm(1j * np.cross(kvec, H_pw) + 1j * 2 * math.pi * F0 * EPS0 * E_pw)
assert res_E < 1e-10 and res_H < 1e-10, "原平面波不满足麦氏方程"
# 自由空间 μ₀=ε₀ 数值互换不影响波动：对偶场 (E_d, H_d) = (H, -E) 仍是平面波解
# 验证对偶第一方程 ∇×E_d = -jω μ_d H_d，其中 μ_d = ε₀、H_d = -E_pw：
Ed = H_pw.copy()
res_dual = np.linalg.norm(1j * np.cross(kvec, Ed) + 1j * 2 * math.pi * F0 * EPS0 * E_pw)
assert res_dual < 1e-10, "对偶场不满足对偶麦氏方程"
print(f"[判2b] 平面波对偶场仍是解：原残差 {res_E:.1e}/{res_H:.1e}，对偶残差 {res_dual:.1e} ✓")

# ---------- 判决 3：等效原理/PO 系数与镜像法 ----------
# 无限 PEC 平面，法向入射平面波：J_s = 2 n̂×H^i
Ei_mag = 1.0
Hi_mag = Ei_mag / ETA0
Js_po = 2.0 * Hi_mag
assert abs(Js_po - 2.0 / ETA0) < 1e-12
# 镜像法：z 向偶极子 + 同号镜像，z=0 平面切向 E 相消
r_obs_plane = np.array([0.4 * LAM0, 0.17 * LAM0, 0.0])
h_src = 0.3 * LAM0
p_z = np.array([0.0, 0.0, 1.0 + 0j])
E_real = hertz_E(r_obs_plane, [0, 0, h_src], p_z)
E_image = hertz_E(r_obs_plane, [0, 0, -h_src], p_z)   # 垂直电偶极子镜像同号
E_tan_total = np.array([E_real[0] + E_image[0], E_real[1] + E_image[1]])
rel_cancel = np.linalg.norm(E_tan_total) / np.linalg.norm(E_real[:2])
assert rel_cancel < 1e-10, f"镜像法切向场未相消: {rel_cancel}"
print(f"[判3] PO 面电流 2n̂×H^i = {Js_po*1e3:.3f} mA/m；PEC 面切向场相消残差 {rel_cancel:.2e} ✓")

# ---------- 判决 4：索末菲辐射条件 + 远场相位判据 ----------
# 条件是渐近式：lim r(∂ψ/∂r + jkψ) = 0 (r→∞)
# ψ=e^{-jkr}/r（外向）：残差精确 = -e^{-jkr}/r，模 1/r → 0，满足
# ψ=e^{+jkr}/r（内向）：残差 = e^{jkr}(2jk - 1/r)，模 → 2k₀ ≠ 0，不满足
r_test = 100.0 * LAM0
psi_out = cmath.exp(-1j * K0 * r_test) / r_test
dpsi_out = cmath.exp(-1j * K0 * r_test) * (-1j * K0 * r_test - 1.0) / r_test ** 2
res_out = abs(r_test * (dpsi_out + 1j * K0 * psi_out))
psi_in = cmath.exp(1j * K0 * r_test) / r_test
dpsi_in = cmath.exp(1j * K0 * r_test) * (1j * K0 * r_test - 1.0) / r_test ** 2
res_in = abs(r_test * (dpsi_in + 1j * K0 * psi_in))
assert abs(res_out - 1.0 / r_test) < 1e-14, "外向波残差应精确为 1/r"
assert abs(res_in - math.sqrt(4.0 * K0 ** 2 + 1.0 / r_test ** 2)) < 1e-12
# 渐近性：三个量级的半径上，外向残差按 1/r 衰减
for rr in (1e2 * LAM0, 1e4 * LAM0, 1e6 * LAM0):
    p = cmath.exp(-1j * K0 * rr) / rr
    dp = cmath.exp(-1j * K0 * rr) * (-1j * K0 * rr - 1.0) / rr ** 2
    assert abs(abs(rr * (dp + 1j * K0 * p)) - 1.0 / rr) < 1e-14
print(f"[判4] 索末菲条件：外向波残差 {res_out:.3e} = 1/r → 0 ✓；"
      f"内向波残差 {res_in:.4f} ≈ 2k₀ = {2*K0:.4f} ≠ 0 ✗")

# 远场相位判据：r = 2D²/λ 处最大相位误差 ≤ π/8
D = 0.3                                # 源尺寸 0.3 m
r_ff = 2.0 * D ** 2 / LAM0
pts = np.linspace(-D / 2, D / 2, 201)
phase_err = []
for xp in pts:
    R_exact = math.sqrt(r_ff ** 2 + xp ** 2)
    R_appr = r_ff                      # r̂·r' = 0（侧向源点）
    phase_err.append(K0 * abs(R_exact - R_appr))
max_phase = max(phase_err)
assert max_phase <= math.pi / 8 + 1e-9
print(f"[判4b] Fraunhofer 距离 2D²/λ = {r_ff:.3f} m，最大相位误差 {max_phase:.4f} rad ≤ π/8 ✓")

# ============================================================
# 勘误②：唯一性证明逻辑跳跃 —— PEC 腔体 TE₁₀₁ 反例
# ============================================================
a_cv, b_cv, c_cv = 0.02286, 0.01016, 0.02286          # WR-90 截面，长=宽
kx, kz = math.pi / a_cv, math.pi / c_cv
kc2 = kx ** 2
k_res = math.sqrt(kx ** 2 + kz ** 2)
f_res = C_BK * k_res / (2.0 * math.pi)
omega_res = 2.0 * math.pi * f_res
A_amp = 1.0                                            # E_y 幅度 V/m


def cavity_E(r):
    x, y, z = r
    return np.array([0.0,
                     A_amp * math.sin(kx * x) * math.sin(kz * z),
                     0.0], complex)


def cavity_H(r):
    x, y, z = r
    Hx = -1j * A_amp * kz / (omega_res * MU0) * math.sin(kx * x) * math.cos(kz * z)
    Hz = 1j * A_amp * kx / (omega_res * MU0) * math.cos(kx * x) * math.sin(kz * z)
    return np.array([Hx, 0.0, Hz], complex)


# 麦氏方程残差（解析旋度）
def cavity_maxwell_residual(r):
    x, y, z = r
    # ∇×E = x̂(-∂E_y/∂z) + ẑ(∂E_y/∂x)
    curlE = np.array([-A_amp * kz * math.sin(kx * x) * math.cos(kz * z),
                      0.0,
                      A_amp * kx * math.cos(kx * x) * math.sin(kz * z)], complex)
    lhs1 = curlE + 1j * omega_res * MU0 * cavity_H(r)
    # ∇×H = ŷ(∂H_x/∂z - ∂H_z/∂x)
    dHx_dz = 1j * A_amp * kz ** 2 / (omega_res * MU0) * math.sin(kx * x) * math.sin(kz * z)
    dHz_dx = -1j * A_amp * kx ** 2 / (omega_res * MU0) * math.sin(kx * x) * math.sin(kz * z)
    curlH = np.array([0.0, dHx_dz - dHz_dx, 0.0], complex)
    lhs2 = curlH - 1j * omega_res * EPS0 * cavity_E(r)
    return np.linalg.norm(lhs1), np.linalg.norm(lhs2)


rng2 = np.random.default_rng(7)
max_res_cav = 0.0
for _ in range(200):
    rp = [rng2.uniform(1e-4, a_cv - 1e-4), rng2.uniform(0, b_cv),
          rng2.uniform(1e-4, c_cv - 1e-4)]
    r1, r2 = cavity_maxwell_residual(rp)
    max_res_cav = max(max_res_cav, r1, r2)
assert max_res_cav < 1e-9, f"腔模不满足麦氏方程: {max_res_cav}"

# 边界切向 E = 0（6 面）
wall_pts = []
for _ in range(50):
    u, v = rng2.uniform(0, b_cv), rng2.uniform(0, c_cv)
    wall_pts.append([0.0, u, v]); wall_pts.append([a_cv, u, v])
    u2, v2 = rng2.uniform(0, a_cv), rng2.uniform(0, c_cv)
    wall_pts.append([u2, 0.0, v2]); wall_pts.append([u2, b_cv, v2])
    u3, v3 = rng2.uniform(0, a_cv), rng2.uniform(0, b_cv)
    wall_pts.append([u3, v3, 0.0]); wall_pts.append([u3, v3, c_cv])
max_tanE = 0.0
for wp in wall_pts:
    E = cavity_E(wp)
    x, y, z = wp
    if x in (0.0, a_cv):            # x 壁：切向分量 = (E_y, E_z)
        tan = np.array([E[1], E[2]])
    elif y in (0.0, b_cv):          # y 壁：切向分量 = (E_x, E_z)
        tan = np.array([E[0], E[2]])
    else:                           # z 壁：切向分量 = (E_x, E_y)
        tan = np.array([E[0], E[1]])
    max_tanE = max(max_tanE, np.linalg.norm(tan))
assert max_tanE < 1e-12, f"腔壁切向 E 非零: {max_tanE}"

# 能量恒等式 ε∫|E|² = μ∫|H|²（底本证明式的真实推论仅此而已）
WE = EPS0 * A_amp ** 2 * (a_cv / 2) * b_cv * (c_cv / 2)
WH = MU0 * A_amp ** 2 * (a_cv / 2) * b_cv * (c_cv / 2) * (kz ** 2 + kx ** 2) \
    / (omega_res * MU0) ** 2
energy_rel = abs(WE - WH) / WE
assert energy_rel < 1e-12
E_max_in = abs(A_amp)                                   # sin·sin 峰值
assert E_max_in > 0.5
print(f"[勘②] TE₁₀₁ 反例：f_res = {f_res/1e9:.4f} GHz，无源、壁面切向E ≤ {max_tanE:.1e}，"
      f"麦氏残差 ≤ {max_res_cav:.1e}，但场非零；能量恒等式相对差 {energy_rel:.1e} ✓")

# ============================================================
# 勘误①：感应定理 J_s = n̂×E^total 的 E/H 互换
# ============================================================
# PEC 表面总切向 E ≡ 0 → 底本公式给出 J_s ≡ 0（对任何导体散射体都无电流！）
Js_digest = 1.0 * 0.0                                   # n̂×E^total = 0
Js_correct = 2.0 / ETA0
ratio_eta = ETA0
assert Js_digest == 0.0 and abs(Js_correct - 2.0 / ETA0) < 1e-12
# 量纲：n̂×E 单位 V/m，J_s 单位 A/m，比值量纲为 Ω，数值上恰为 η₀
print(f"[勘①] 底本 J_s=n̂×E^total 在 PEC 上 ≡ 0（正确值 {Js_correct*1e3:.3f} mA/m）；"
      f"若误以入射 E 代 H，电流夸大 η₀ = {ratio_eta:.1f} 倍（51.5 dB）")

# ============================================================
# 勘误③：EFIE(3-72)/MFIE(3-73) 量纲差 1/m
# ============================================================
# 1 m×1 m PEC 平板，法向入射，PO 电流 J_s = ŷ·2/η₀；观察点在板上方 0.1 m
xs = np.linspace(-0.5, 0.5, 161)
ys = np.linspace(-0.5, 0.5, 161)
Xg, Yg = np.meshgrid(xs, ys, indexing="ij")
r_obs3 = np.array([0.0, 0.0, 0.1])
Rg = np.sqrt(Xg ** 2 + Yg ** 2 + r_obs3[2] ** 2)
Gg = np.exp(-1j * K0 * Rg) / (4.0 * math.pi * Rg)
dS = (xs[1] - xs[0]) * (ys[1] - ys[0])
Js_amp = 2.0 / ETA0
F_int = Js_amp * np.sum(Gg) * dS                        # ∫G J_s dS'，单位 A（沿 ŷ）
len_scale = abs(F_int) / Js_amp                         # ∫G dS'，单位 m
H_inc_obs = 1.0 / ETA0                                  # A/m
mfie_rhs_over_lhs = abs(F_int) / H_inc_obs              # 若 (3-73) 成立应为无量纲 1
assert abs(mfie_rhs_over_lhs - len_scale * Js_amp / H_inc_obs) < 1e-9
# EFIE：j/(ωε₀)∇×∫G J_s dS' 单位 V，LHS E^inc 单位 V/m
omega0 = 2 * math.pi * F0
pref = 1j / (omega0 * EPS0)                             # Ω·m
h_fd = 1e-4
def Fvec(rp):
    Rl = np.sqrt((Xg - rp[0]) ** 2 + (Yg - rp[1]) ** 2 + (r_obs3[2] - rp[2]) ** 2)
    Gl = np.exp(-1j * K0 * Rl) / (4.0 * math.pi * Rl)
    return np.array([0.0, Js_amp * np.sum(Gl) * dS, 0.0], complex)
curlF = np.array([
    (Fvec(r_obs3 + np.array([0, 0, h_fd]))[1] - Fvec(r_obs3 - np.array([0, 0, h_fd]))[1]) / (2 * h_fd),
    0.0,
    -(Fvec(r_obs3 + np.array([h_fd, 0, 0]))[1] - Fvec(r_obs3 - np.array([h_fd, 0, 0]))[1]) / (2 * h_fd),
], complex)
EFIE_rhs = pref * curlF                                  # 单位 V
E_inc_obs = 1.0                                          # V/m
efie_ratio = np.linalg.norm(EFIE_rhs) / E_inc_obs        # 若 (3-72) 成立应为无量纲 1
print(f"[勘③] 1m² 平板 @1GHz：∫G dS' = {len_scale:.4f} m（长度！）；"
      f"MFIE RHS/LHS = {mfie_rhs_over_lhs:.4f} m ≠ 1；EFIE RHS/LHS = {efie_ratio:.4f} m ≠ 1"
      f"（均差一个长度量纲，(3-76) Pocklington 量纲自洽 ✓）")
assert 0.02 < len_scale < 2.0                            # 数值量级合理（米）

# ============================================================
# 勘误④：矢量势 —— 库仑规范误标 + 缺 μ₀
# ============================================================
Il = 1.0
r_test4 = np.array([3.0 * LAM0, 2.0 * LAM0, 4.0 * LAM0])   # 一般位置（x 轴上 ∂A_z/∂z≡0 不可判别规范）
R4 = np.linalg.norm(r_test4)
G4 = cmath.exp(-1j * K0 * R4) / (4.0 * math.pi * R4)
A_digest = Il * G4 * np.array([0, 0, 1.0], complex)          # 底本：缺 μ₀，单位 A
A_correct = MU0 * A_digest                                   # 正确：Wb/m
mu_ratio = np.linalg.norm(A_correct) / np.linalg.norm(A_digest)
assert abs(mu_ratio - MU0) < 1e-15

# 洛伦兹规范重构 E = -jωA - j/(ωμε) ∇(∇·A)，与 ch2 已验赫兹远场比对
def A_at(r):
    R = np.linalg.norm(np.asarray(r, float))
    return MU0 * Il * cmath.exp(-1j * K0 * R) / (4.0 * math.pi * R) * np.array([0, 0, 1.0], complex)


def divA(r, h=1e-5):
    s = 0.0 + 0.0j
    for i in range(3):
        dr = np.zeros(3); dr[i] = h
        s += (A_at(r + dr)[i] - A_at(r - dr)[i]) / (2 * h)
    return s


def grad_divA(r, h=1e-5):
    out = np.zeros(3, complex)
    for i in range(3):
        dr = np.zeros(3); dr[i] = h
        out[i] = (divA(r + dr) - divA(r - dr)) / (2 * h)
    return out


E_recon = -1j * omega0 * A_at(r_test4) - 1j / (omega0 * MU0 * EPS0) * grad_divA(r_test4)
# 基准用 ch2 已验的赫兹全场（重构式本身是精确式，对远场近似比会残留 1/R² 项）
E_std_full = hertz_E(r_test4, [0.0, 0.0, 0.0], np.array([0.0, 0.0, Il]))
rel_recon = np.linalg.norm(E_recon - E_std_full) / np.linalg.norm(E_std_full)
assert rel_recon < 1e-4, f"洛伦兹规范重构失败: {rel_recon}"
# 参考：远区近似式（底本 §3-12 口径）在 ~5.4λ₀ 处与全场的偏差（方向取横向投影）
Rhat4 = r_test4 / R4
p_t4 = np.array([0, 0, 1.0], complex) - np.dot(np.array([0, 0, 1.0], complex), Rhat4) * Rhat4
E_far = -1j * ETA0 * K0 * Il * cmath.exp(-1j * K0 * R4) / (4.0 * math.pi * R4) * p_t4
rel_far = np.linalg.norm(E_far - E_std_full) / np.linalg.norm(E_std_full)

# 底本缺 μ₀ 的 A 重构出的"场"比标准场小恰为 1/μ₀ 倍（E 线性于 A）
E_recon_digest = -1j * omega0 * (A_at(r_test4) / MU0) \
    - 1j / (omega0 * MU0 * EPS0) * grad_divA(r_test4) / MU0
rel_digest4 = np.linalg.norm(E_recon_digest) / np.linalg.norm(E_std_full)
assert abs(rel_digest4 - 1.0 / MU0) / (1.0 / MU0) < 1e-3

# 规范判别：∇·A ≠ 0（库仑规范要求恒为 0 → 底本标注自相矛盾）
# 自然尺度取 k₀|A|（洛伦兹规范下 |∇·A| ~ ωμε|φ| ~ k₀|A| 量级）
divA_val = divA(r_test4)
divA_scale = K0 * np.linalg.norm(A_at(r_test4))
assert abs(divA_val) > 1e-3 * divA_scale, "∇·A 意外为零"
print(f"[勘④] A 缺 μ₀：正确/底本 = {mu_ratio:.6e} = μ₀ ✓；正确 A 重构场相对差 {rel_recon:.2e} ✓"
      f"（远区近似式在 {R4/LAM0:.1f}λ₀ 处偏差 {rel_far:.2%}）；"
      f"底本 A 重构场比标准小 {1/rel_digest4:.3e} 倍；∇·A = {abs(divA_val):.3e} ≠ 0 → 非库仑规范 ✓")

# ============================================================
# 勘误⑤：辐射场公式 (∫J dv')×r̂ 应为横向投影 r̂×(N×r̂)
# ============================================================
N_vec = np.array([0.0, 0.0, Il], complex)              # 赫兹偶极子辐射矢量
theta_obs = math.pi / 2
phi_obs = 0.0
r_hat = np.array([math.sin(theta_obs) * math.cos(phi_obs),
                  math.sin(theta_obs) * math.sin(phi_obs),
                  math.cos(theta_obs)])
E_digest5 = np.cross(N_vec, r_hat)                     # 底本：N×r̂ → sinθ φ̂
E_correct5 = np.cross(r_hat, np.cross(N_vec, r_hat))   # r̂×(N×r̂) = N - r̂(r̂·N) → -sinθ θ̂
dot5 = abs(np.vdot(E_digest5 / np.linalg.norm(E_digest5),
                   E_correct5 / np.linalg.norm(E_correct5)))
assert dot5 < 1e-12                                    # 极化正交
# 轴对称破坏：φ=0 与 φ=π/2 处，底本公式方向随 φ 变（物理上不可能）
r_hat2 = np.array([0.0, 1.0, 0.0])                     # φ=π/2, θ=π/2
E_digest5b = np.cross(N_vec, r_hat2)                   # → -x̂
cos_phi_dep = abs(np.vdot(E_digest5, E_digest5b)) / (np.linalg.norm(E_digest5) * np.linalg.norm(E_digest5b))
assert cos_phi_dep < 1e-12                             # 两个 φ 面方向正交 → 违反轴对称
# 与 ch2 已验远场幅度比对（横向投影幅度与标准赫兹远场一致）
E_mag_std = ETA0 * K0 * Il / (4.0 * math.pi * R4) * math.sin(theta_obs)
E_mag_proj = np.linalg.norm(E_correct5) * ETA0 * K0 / (4 * math.pi * R4)
assert abs(E_mag_proj - E_mag_std) / E_mag_std < 1e-12
print(f"[勘⑤] 底本 N×r̂ 与正确横向投影正交（|点积|={dot5:.1e}），"
      f"且随 φ 旋转（φ=0/90° 方向夹角余弦 {cos_phi_dep:.1e}）→ 极化错误；"
      f"正确投影幅度 {E_mag_proj:.4e} = 标准赫兹远场 ✓")

# ============================================================
# 判决 5/6 汇总 + 画图
# ============================================================

# ---- 图 1：腔体 TE₁₀₁ 反例（勘误②）----
nx, nz = 201, 201
xg = np.linspace(0, a_cv, nx)
zg = np.linspace(0, c_cv, nz)
Xc, Zc = np.meshgrid(xg, zg, indexing="ij")
Ey = A_amp * np.sin(kx * Xc) * np.sin(kz * Zc)
fig1, ax1 = plt.subplots(figsize=(8.2, 4.6))
# imshow 栅格化（extent 按矩阵转置：行为 x、列为 z），SVG 体积可控
im = ax1.imshow(np.abs(Ey).T, origin="lower", cmap="RdBu_r",
                extent=[0, a_cv * 100, 0, c_cv * 100], aspect="equal")
ax1.add_patch(plt.Rectangle((0, 0), a_cv * 100, c_cv * 100, fill=False,
                            edgecolor="#333333", linewidth=2.2))
cb = fig1.colorbar(im, ax=ax1)
cb.set_label("|E_y| (V/m)", fontsize=11)
ax1.set_xlabel("x (cm)")
ax1.set_ylabel("z (cm)")
ax1.set_title(f"PEC cavity TE101 mode  (a = c = 2.286 cm, b = 1.016 cm)\n"
              f"f_res = {f_res/1e9:.2f} GHz | source-free, n x E = 0 on all walls, "
              f"yet field nonzero -> uniqueness counterexample", fontsize=10.5)
ax1.text(0.02, 0.02, "walls: PEC (tangential E = 0)", transform=ax1.transAxes,
         fontsize=9, color="#444444")
fig1.tight_layout()
save(fig1, "em_harrington_ch03_cavity_te101_counterexample")

# ---- 图 2：辐射场极化错误（勘误⑤）----
fig2, (ax2a, ax2b) = plt.subplots(1, 2, figsize=(10.5, 4.8))
# 左：幅度方向图相同（均为 sinθ）
ths = np.linspace(0, 2 * math.pi, 721)
pat = np.abs(np.sin(ths))
ax2a.plot(ths * 180 / math.pi, pat, color="#1f77b4", lw=2,
          label="|E| pattern ~ sin(theta), both forms")
ax2a.set_xlabel("theta (deg)")
ax2a.set_ylabel("normalized |E|")
ax2a.set_title("Same magnitude pattern, different polarization", fontsize=10.5)
ax2a.legend(fontsize=9)
ax2a.grid(alpha=0.3)
# 右：x-z 平面（φ=0）上的场：正确场在面内（θ̂，∝sinθ），底本 N×r̂ = φ̂ = +ŷ 恒垂直纸面
ths_draw = np.linspace(0.12, 2 * math.pi - 0.12, 25)
R_draw = 1.0
for th in ths_draw:
    xp = R_draw * math.sin(th); zp = R_draw * math.cos(th)
    mag = math.sin(th)                                  # |E| ∝ sinθ
    # 正确：θ̂ = (cosθ, 0, -sinθ)，在 x-z 面内
    dx = 0.26 * mag * math.cos(th); dz = -0.26 * mag * math.sin(th)
    ax2b.plot([xp, xp + dx], [zp, zp + dz], color="#1f77b4", lw=2,
              solid_capstyle="round")
    # 底本：φ̂ = +ŷ 处处垂直纸面向外（⊙），且幅度 ∝ sinθ
    if mag > 0.15:
        ax2b.plot([xp], [zp], marker=(3, 0, 0), markersize=7 * mag + 3,
                  color="#d62728")
circ = plt.Circle((0, 0), R_draw, fill=False, color="#777777", lw=1)
ax2b.add_patch(circ)
ax2b.set_xlim(-1.5, 1.5); ax2b.set_ylim(-1.5, 1.5)
ax2b.set_aspect("equal")
ax2b.set_xlabel("x"); ax2b.set_ylabel("z")
ax2b.set_title("Field on x-z plane (z-directed dipole)\n"
               "blue arrows: correct theta-hat (in-plane, axial symmetry)  |  "
               "red marks: digest N x r-hat = phi-hat,\nuniformly out of plane "
               "— impossible for an axially symmetric source", fontsize=8.6)
fig2.tight_layout()
save(fig2, "em_harrington_ch03_radiation_polarization_error")

# ---- 图 3：互易定理 ⟨a,b⟩=⟨b,a⟩（判决 1）----
fig3, (ax3a, ax3b) = plt.subplots(2, 1, figsize=(8.6, 6.4), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1]})
d_lam = seps / LAM0
ax3a.plot(d_lam, np.array(re_ab) * 1e3, color="#1f77b4", lw=1.8,
          label="Re <a,b> (mV)")
ax3a.plot(d_lam, np.array(im_ab) * 1e3, color="#1f77b4", lw=1.2, linestyle=":",
          label="Im <a,b> (mV)")
ax3a.plot(d_lam, np.array(re_ba) * 1e3, color="#d62728", lw=1.8, linestyle="--",
          label="Re <b,a> (mV)")
ax3a.plot(d_lam, np.array(im_ba) * 1e3, color="#d62728", lw=1.2, linestyle="-.",
          label="Im <b,a> (mV)")
ax3a.set_ylabel("reaction (mV)")
ax3a.set_title("Lorentz reciprocity: two Hertz dipoles (a: z-directed, "
               "b: (1,1,1)-directed)\n< a,b > = < b,a > at every separation",
               fontsize=10.5)
ax3a.legend(fontsize=9, ncol=2)
ax3a.grid(alpha=0.3)
ax3b.semilogy(d_lam, [max(v, 1e-17) for v in rel_diff_rec], color="#2ca02c", lw=1.6)
ax3b.axhline(1e-9, color="#d62728", lw=1, linestyle="--")
ax3b.set_xlabel("separation d (wavelengths)")
ax3b.set_ylabel("relative |<a,b>-<b,a>|/|<a,b>|")
ax3b.set_ylim(1e-16, 1e-8)
ax3b.grid(alpha=0.3)
fig3.tight_layout()
save(fig3, "em_harrington_ch03_reciprocity")

print("\n=== ch3 汇总 ===")
print(f"判决 6 组：互易(判1) / 对偶(判2,2b) / 等效+镜像(判3) / "
      f"索末菲+远场判据(判4,4b) / 洛伦兹规范重构(并入勘④) / 辐射横向投影(并入勘⑤)")
print(f"勘误 5 处：①感应定理E/H互换 ②唯一性逻辑跳跃(腔模反例) ③EFIE/MFIE量纲差1/m "
      f"④矢势缺μ₀+规范误标 ⑤辐射场N×r̂应为横向投影")
print("EXIT=0" if True else "")

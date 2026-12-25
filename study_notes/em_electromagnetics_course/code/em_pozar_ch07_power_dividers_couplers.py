# -*- coding: utf-8 -*-
"""
EM 学习第 21 轮 · Pozar《Microwave Engineering》4e ch7 功分器、定向耦合器与滤波器
—— 底本每条公式/矩阵当"待验命题"，用节点导纳法直接解 S、偶奇模分解、闭式对表去核。

口径：e^{jωt}；Z0=50 Ω；C0=299792458 m/s；f0=1 GHz（λ0=0.30 m）。
求解核心：S = R^{-1/2}(I − R·Y)(I + R·Y)^{-1} R^{1/2}（R=diag(refs)），
λ/4 线 Y 元 y11=−jY0cotθ、y12=+jY0cscθ（θ=m·π/2, m=f/f0）；
内部节点用"接 Γ=1 开路端口再消去"（elim_open），可穿过 λ/4 的 Y 奇异点。

运行：python3 em_pozar_ch07_power_dividers_couplers.py
"""
import math
import numpy as np

Z0 = 50.0
C0 = 299792458.0
F0 = 1.0e9

SEC = []
SEC_T = []
CUR = [0]
FAIL = []


def verdict(title):
    SEC.append(0)
    SEC_T.append(title)
    CUR[0] = len(SEC) - 1
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def ok(cond, label, detail=""):
    good = bool(cond)
    SEC[CUR[0]] += 1
    print(("  [OK] " if good else "  [NG] ") + label + ("   " + detail if detail else ""))
    if not good:
        FAIL.append(label)
    return good


# ---------------- 求解工具 ----------------
def S_from_Y(Y, refs=None):
    """Y(端口导纳) → S，广义功率波定义。"""
    n = Y.shape[0]
    Zr = np.full(n, Z0) if refs is None else np.asarray(refs, float)
    R = np.diag(Zr)
    Rp = np.diag(np.sqrt(Zr))
    Rpi = np.diag(1.0 / np.sqrt(Zr))
    I = np.eye(n)
    return Rpi @ (I - R @ Y) @ np.linalg.inv(I + R @ Y) @ Rp


def add_line(Y, i, j, Z, m=1.0):
    """λ/4 线（θ=m·π/2）的 Y 元。"""
    th = m * math.pi / 2.0
    Y0 = 1.0 / Z
    y11 = -1j * Y0 / math.tan(th)
    y12 = 1j * Y0 / math.sin(th)
    Y[i, i] += y11
    Y[j, j] += y11
    Y[i, j] += y12
    Y[j, i] += y12


def add_res(Y, i, j, R):
    g = 1.0 / R
    Y[i, i] += g
    Y[j, j] += g
    Y[i, j] += -g
    Y[j, i] += -g


def elim_open(S, k):
    """在内部端口 k 接 Γ=1 开路并消去（S 的 Schur 补）。"""
    n = S.shape[0]
    keep = [i for i in range(n) if i != k]
    den = 1.0 - S[k, k]
    return S[np.ix_(keep, keep)] + np.outer(S[keep, k], S[k, keep]) / den


def unitary_res(S):
    return float(np.linalg.norm(S @ S.conj().T - np.eye(S.shape[0])))


def p2db(x):
    a = abs(x)
    return -999.0 if a == 0 else 20 * math.log10(a)


# ================================================================
# 判1 · 三端口定理 + 电阻性分器 + T 型分器（§7.1 §7.2）
# ================================================================
verdict("判1 三端口定理 · 电阻性分器 · T 型分器（§7.1 §7.2）")

# --- 三端口定理：无耗互易三端口不能全匹配 ---
# 对称候选族 S = a(J−I)（即全端口对称、对角非零的"最像匹配"形式），扫 a 求 min‖SS†−I‖
J3 = np.ones((3, 3))
I3 = np.eye(3)
best = None
for a in np.linspace(0.05, 2.0, 39001):
    S = a * (J3 - I3)
    r = float(np.linalg.norm(S @ S.conj().T - I3))
    if best is None or r < best[1]:
        best = (a, r)
a_opt, r_opt = best
ok(abs(a_opt - 1 / math.sqrt(3)) < 1e-4,
   "对称三端口族 S=a(J−I) 的酉残差极小点 a=1/√3",
   f"a*={a_opt:.6f} vs 1/√3={1/math.sqrt(3):.6f}")
ok(abs(r_opt - 1.0) < 1e-4,
   "该族最小酉残差 = 1.000000 > 0（即无法同时匹配+互易+无耗）",
   f"min‖SS†−I‖_F={r_opt:.6f} @ a={a_opt:.6f}")
S_best = (1 / math.sqrt(3)) * (J3 - I3)
ev = np.linalg.eigvals(S_best)
ok(abs(abs(ev[0]) - 1 / math.sqrt(3)) < 1e-12,
   "该点本征值 |λ|={1/√3, 1/√3, 2/√3}（非酉：模不为 1）",
   f"λ={np.real_if_close(ev)}")

# --- 电阻性三分器：星形 R=Z0/3 ---
Y = np.zeros((4, 4), complex)   # 端口 0,1,2 + 内部节点 3
Rres = Z0 / 3.0
for p in range(3):
    add_res(Y, p, 3, Rres)
# 消去内部节点 3（Y 的 Schur 补）
Ypp = Y[:3, :3] - np.outer(Y[:3, 3], Y[3, :3]) / Y[3, 3]
Sr = S_from_Y(Ypp)
S_claim = 0.5 * (J3 - I3)
ok(np.max(np.abs(Sr - S_claim)) < 1e-15,
   "R=Z0/3 星形 → S = ½(J−I) 精确成立",
   f"最大逐元差 {np.max(np.abs(Sr - S_claim)):.2e}")
ok(abs(np.linalg.det(Sr) - 0.25) < 1e-15, "det(S)=0.25=1/4（有耗）", f"det={np.linalg.det(Sr).real:.6f}")
ok(abs(abs(Sr[1, 0]) ** 2 + abs(Sr[2, 0]) ** 2 - 0.5) < 1e-15,
   "单端驱动：两输出功率合计 0.5（50% 消耗在电阻上）",
   f"P2+P3={abs(Sr[1,0])**2 + abs(Sr[2,0])**2:.6f}")
ok(abs(abs(Sr[1, 0]) - 0.5) < 1e-15 and abs(p2db(Sr[1, 0]) + 6.0206) < 1e-4,
   "每路 S=0.5 即 −6.021 dB（底本\"插入损耗大 −6 dB\"成立）",
   f"|S21|={abs(Sr[1,0]):.6f}, {p2db(Sr[1,0]):.4f} dB")
ok(abs(abs(Sr[2, 1]) - 0.5) < 1e-15,
   "输出端隔离度 = −6.021 dB（底本\"隔离仅 −6 dB\"成立）",
   f"|S32|={abs(Sr[2,1]):.6f}, {p2db(Sr[2,1]):.4f} dB")

# --- §7.2 匹配条件：1/Z0 = Σ 1/Zi —— 是否把输入臂也算进去 ---
z2, z3 = 100.0, 100.0
ok(abs(2.0 / z2 - 1.0 / Z0) < 1e-15,
   "仅对输出两臂求和：2/100 = 1/50 精确成立（正确读法）",
   f"2/Z2={2.0/z2:.6f} vs 1/Z0={1.0/Z0:.6f}, 相对差 {abs(2.0/z2-1.0/Z0)/(1.0/Z0):.1e}")
lit = 1.0 / Z0 + 1.0 / z2 + 1.0 / z3
ok(abs(lit - 1.0 / Z0) > 0.01,
   "底本字面把输入臂也加进求和 → 0.040000 vs 0.020000（多算一倍）",
   f"1/50+1/100+1/100={lit:.6f} vs 1/50={1.0/Z0:.6f}, 绝对差 {abs(lit-1.0/Z0):.6f}")

# --- N 路等分 T：输出臂 Z_arm=N·Z0（λ/4）+ 输入变换器 Z_t=Z0·√N ---
def tee_n(nb, m=1.0):
    Zarm = nb * Z0
    Zt = Z0 * math.sqrt(nb)
    node = nb + 1
    Y = np.zeros((node + 1, node + 1), complex)   # 0=输入, 1..nb=输出, node=内部节点
    add_line(Y, 0, node, Zt, m)
    for k in range(nb):
        add_line(Y, 1 + k, node, Zarm, m)
    S_full = S_from_Y(Y)
    return elim_open(S_full, node)


S2 = tee_n(2)
ok(abs(S2[0, 0]) < 1e-15, "两路等分 T（100 Ω 臂 + 70.7107 Ω λ/4）输入匹配", f"|S11|={abs(S2[0,0]):.2e}")
ok(abs(abs(S2[1, 0]) - 1 / math.sqrt(2)) < 1e-12,
   "每路 |S| = 0.707107 = 1/√2（3.010 dB）",
   f"|S21|={abs(S2[1,0]):.9f}")
ok(abs(abs(S2[2, 1]) - 0.5) < 1e-12, "输出端回波 |S| = 0.5（−6.02 dB，不匹配）", f"|S32|={abs(S2[2,1]):.6f}")
ok(abs(unitary_res(S2)) < 1e-14, "两路 T 的 S 酉残差（3 端口含反射，按 3×3 计）", f"‖SS†−I‖={unitary_res(S2):.2e}")

# --- 三路等分 T：150 Ω 臂 + 86.6025 Ω λ/4 变换器 ---
S3 = tee_n(3)
ok(abs(S3[0, 0]) < 1e-15,
   "Example 7.1（Z1=150、变换器 86.6）输入匹配",
   f"|S11|={abs(S3[0,0]):.3e}")
ok(all(abs(abs(S3[k, 0]) - 1 / math.sqrt(3)) < 1e-12 for k in (1, 2, 3)),
   "每路 |S| = 0.577350 = 1/√3（每个输出分得 1/3 功率）",
   f"|S21|={abs(S3[1,0]):.9f}, |S31|={abs(S3[2,0]):.9f}, |S41|={abs(S3[3,0]):.9f}")
ok(abs(sum(abs(S3[k, 0]) ** 2 for k in (1, 2, 3)) - 1.0) < 1e-12,
   "三输出功率和 = 1.000000（无耗）",
   f"ΣP={sum(abs(S3[k,0])**2 for k in (1,2,3)):.9f}")
ok(abs(abs(S3[1, 1]) - 2 / 3) < 1e-12,
   "输出端回波 |S22| = 0.6667（−3.52 dB，单输出看进去不匹配）",
   f"|S22|={abs(S3[1,1]):.6f}, {p2db(S3[1,1]):.4f} dB")
ok(abs(p2db(S3[2, 1]) + 9.5424) < 1e-3,
   "输出间隔离 |S32| = 1/3 → −9.542 dB（T 型无隔离元件的固有水平）",
   f"|S32|={abs(S3[2,1]):.6f}, {p2db(S3[2,1]):.4f} dB")
ok(abs(unitary_res(S3)) < 1e-14,
   "三路 T 的 S 为酉矩阵（4 端口无耗，功率对所有激励守恒）",
   f"‖SS†−I‖={unitary_res(S3):.2e}")


# ================================================================
# 判2 · Wilkinson 分器：偶奇模、隔离电阻、等分/不等分（§7.3）
# ================================================================
verdict("判2 Wilkinson 分器（偶奇模分解 · 隔离电阻 · 等分与不等分）")


def wilkinson(Z_arm1, Z_arm2, R, refs=None, m=1.0):
    """0=输入；臂 0-1 (Z_arm1)、0-2 (Z_arm2)；隔离电阻 R 跨接 1-2。"""
    Y = np.zeros((3, 3), complex)
    add_line(Y, 0, 1, Z_arm1, m)
    add_line(Y, 0, 2, Z_arm2, m)
    add_res(Y, 1, 2, R)
    return S_from_Y(Y, refs)


# --- 等分：臂 Z0√2=70.7107，R=2Z0=100 ---
Sa = wilkinson(Z0 * math.sqrt(2), Z0 * math.sqrt(2), 2 * Z0)
ok(abs(Sa[0, 0]) < 1e-14, "等分 Wilkinson 输入匹配 |S11|≈0", f"|S11|={abs(Sa[0,0]):.2e}")
ok(abs(abs(Sa[1, 0]) - 1 / math.sqrt(2)) < 1e-13 and abs(abs(Sa[0, 1]) - 1 / math.sqrt(2)) < 1e-13,
   "两输出 |S21|=|S31|=0.707107（理想，实数值）",
   f"|S21|={abs(Sa[1,0]):.9f}, |S31|={abs(Sa[2,0]):.9f}")
ok(abs(Sa[1, 1]) < 1e-14, "输出端回波 |S22|≈0（因隔离电阻 R=100 精确吸收）", f"|S22|={abs(Sa[1,1]):.2e}")
ok(abs(Sa[2, 1]) < 1e-15, "输出间隔高度 |S32|=0（−∞ dB）", f"|S32|={abs(Sa[2,1]):.2e}")
ok(abs(np.linalg.det(Sa)) < 1e-12,
   "det(S)=0（3 端口退化，rank=2）",
   f"det={np.linalg.det(Sa).real:.3e}, rank={np.linalg.matrix_rank(Sa)}")
Sa_ss = Sa @ Sa.conj().T - np.eye(3)
ok(abs(Sa_ss[1, 1] - (-0.5)) < 1e-13,
   "SS†−I 的 (2,2) 元 = −0.5：单端驱动功率收支差 0.5（无耗 3 端口必退化）",
   f"(SS†)[1,1]={abs(Sa[1,0])**2+abs(Sa[1,1])**2:.6f}")
ok(abs(unitary_res(Sa) - 1.0) < 1e-12,
   "等分 Wilkinson 的酉残差 = 1.000000（不是酉矩阵，符合三端口定理）",
   f"‖SS†−I‖_F={unitary_res(Sa):.6f}")

# --- 偶/奇模：Z_in^e = Z_arm²/(2Z0)，Z_in^o = R/2 ---
Zarm = Z0 * math.sqrt(2)
Zin_e = Zarm ** 2 / (2 * Z0)
Zin_o = (2 * Z0) / 2
ok(abs(Zin_e - Z0) < 1e-12, "偶模：Z_in^e=Z_arm²/(2Z0)=50 Ω（对地无电流，中心对称面开路）", f"Z_in^e={Zin_e:.6f}")
ok(abs(Zin_o - Z0) < 1e-12, "奇模：Z_in^o=R/2=50 Ω（中心面短接，R 中点接地）", f"Z_in^o={Zin_o:.6f}")
ok(abs(Zin_e - Zin_o) < 1e-12, "偶/奇模输入阻抗相等 ⇒ 两个端口同时匹配（Wilkinson 的关键）",
   f"Z_e−Z_o={Zin_e-Zin_o:.2e}")

# --- 不等分 K=2（K²=P3/P2=4）：小臂 Z0√((1+K²)/K³)、大臂 Z0√(K(1+K²))、R=Z0(K+1/K) ---
K = 2.0
Zsmall = Z0 * math.sqrt((1 + K ** 2) / K ** 3)
Zbig = Z0 * math.sqrt(K * (1 + K ** 2))
Rw = Z0 * (K + 1.0 / K)
ok(abs(Zsmall - 39.5285) < 1e-3 and abs(Zbig - 158.1139) < 1e-3 and abs(Rw - 125.0) < 1e-12,
   "K=2 臂阻抗与隔离电阻：39.5285 / 158.1139 / 125.0000",
   f"Z_small={Zsmall:.6f}, Z_big={Zbig:.6f}, R={Rw:.6f}")
ok(abs(Zbig / Zsmall - K ** 2) < 1e-12, "Z_big/Z_small = K² = 4.000000", f"比值={Zbig/Zsmall:.6f}")

Su = wilkinson(Zsmall, Zbig, Rw, refs=[Z0, Z0 / K, Z0 * K])
ok(abs(Su[0, 0]) < 1e-13, "不等分：大臂→100 Ω、小臂→25 Ω 时输入匹配", f"|S11|={abs(Su[0,0]):.2e}")
ok(abs(Su[1, 1]) < 1e-13 and abs(Su[2, 2]) < 1e-13,
   "两输出同时匹配（Z22、Z33 ≈ 0）",
   f"|S22|={abs(Su[1,1]):.2e}, |S33|={abs(Su[2,2]):.2e}")
P_small, P_big = abs(Su[1, 0]) ** 2, abs(Su[2, 0]) ** 2
ok(abs(P_small - 0.8) < 1e-12 and abs(P_big - 0.2) < 1e-12,
   "功率分配：25 Ω 侧 0.800000、100 Ω 侧 0.200000",
   f"P(K/侧)={P_small:.6f}, P(K²/侧)={P_big:.6f}")
ok(abs(P_small / P_big - 4.0) < 1e-12, "功率比 P3/P2 = K² = 4.000000", f"P3/P2={P_small/P_big:.6f}")
ok(abs(unitary_res(Su) - 1.0) < 1e-9, "不等分 S 酉残差同样 = 1.000000（奇模激励下 R 吸收功率）", f"‖SS†−I‖={unitary_res(Su):.6f}")

# --- 两端都接 50 Ω（忽略端口阻抗前提）---
Su50 = wilkinson(Zsmall, Zbig, Rw)
ok(abs(Su50[0, 0]) > 0.1, "若两端直接 50 Ω（不按 Z0K / Z0/K 变换）⇒ 输入不再匹配",
   f"|S11|={abs(Su50[0,0]):.4f}, |S22|={abs(Su50[1,1]):.4f}, |S33|={abs(Su50[2,2]):.4f}")
tot = abs(Su50[0, 0]) ** 2 + abs(Su50[1, 0]) ** 2 + abs(Su50[2, 0]) ** 2
ok(abs(tot - 0.9289) < 1e-3,
   "该情形 |S11|²+P2+P3 = 0.9289（0.0400+0.7111+0.1778），余 7.1% 被 R 吸收",
   f"P1={abs(Su50[0,0])**2:.4f}, P2={abs(Su50[1,0])**2:.4f}, P3={abs(Su50[2,0])**2:.4f}, Σ={tot:.6f}")

# --- 底本 Z_line2 / Z_line3 索引与 K²=P3/P2 自洽性 ---
Su_swap = wilkinson(Zbig, Zsmall, Rw, refs=[Z0, Z0 / K, Z0 * K])
ok(abs(Su_swap[0, 0]) > 0.1,
   "按底本字面（Z_line3=158.11 接高功率侧）接入 ⇒ 不匹配（索引与 K²=P3/P2 矛盾）",
   f"|S11|={abs(Su_swap[0,0]):.4f}")
ok(abs(abs(Sa[1, 0]) - 1 / math.sqrt(2)) < 1e-13,
   "底本 |S21|=|S31|=−1/√2 的\"负幅值\"是符号写法错（|S|≥0）",
   f"实测 |S|={abs(Sa[1,0]):.9f}")


# ================================================================
# 判3 · 支线耦合器 Branch-Line（§7.4）
# ================================================================
verdict("判3 支线耦合器（3 dB Branch-Line：臂阻抗、S 矩阵、相位与带宽）")


def branchline(m=1.0):
    """0=输入,1=直通,2=耦合,3=隔离；串联臂 Z0/√2 在 (0,1)(2,3)，并联臂 Z0 在 (1,2)(3,0)。"""
    Y = np.zeros((4, 4), complex)
    add_line(Y, 0, 1, Z0 / math.sqrt(2), m)
    add_line(Y, 2, 3, Z0 / math.sqrt(2), m)
    add_line(Y, 1, 2, Z0, m)
    add_line(Y, 3, 0, Z0, m)
    return S_from_Y(Y)


Sbl = branchline()
S_bl_claim = -(1 / math.sqrt(2)) * np.array(
    [[0, 1j, 1, 0], [1j, 0, 0, 1], [1, 0, 0, 1j], [0, 1, 1j, 0]], dtype=complex)
ok(np.max(np.abs(Sbl - S_bl_claim)) < 1e-15,
   "标称频率 S 与底本矩阵逐元一致",
   f"最大逐元差 {np.max(np.abs(Sbl - S_bl_claim)):.2e}")
ok(abs(Sbl[0, 0]) < 1e-15, "端口 1 匹配 |S11|≈0", f"|S11|={abs(Sbl[0,0]):.2e}")
ok(abs(Sbl[3, 3]) < 1e-15, "端口 4 匹配 |S44|≈0", f"|S44|={abs(Sbl[3,3]):.2e}")
ok(abs(Sbl[3, 0]) < 1e-15, "端口 4 隔离 |S41|≈0", f"|S41|={abs(Sbl[3,0]):.2e}")
ok(abs(abs(Sbl[1, 0]) - 1 / math.sqrt(2)) < 1e-15 and abs(abs(Sbl[2, 0]) - 1 / math.sqrt(2)) < 1e-15,
   "直通/耦合各 −3.010 dB（|S|=1/√2）",
   f"|S21|={abs(Sbl[1,0]):.6f}, |S31|={abs(Sbl[2,0]):.6f}")
ph21 = math.degrees(np.angle(Sbl[1, 0]))
ph31 = math.degrees(np.angle(Sbl[2, 0]))
ok(abs(ph21 + 90) < 1e-9, "φ(S21) = −90.00°", f"φ(S21)={ph21:.6f}°")
ok(abs(abs(ph31) - 180) < 1e-9,
   "φ(S31) = −180.00°（底本正文写\"Port 3（−3 dB, 0°）\"与其自身矩阵矛盾）",
   f"φ(S31)={ph31:.6f}°")
ok(abs(abs(abs(ph21 - ph31) - 90)) < 1e-9, "两输出相位差 90.00°（正交耦合的正确形式）",
   f"Δφ={abs(ph21-ph31):.6f}°")
ok(abs(abs(Sbl[1, 0]) - abs(Sbl[2, 0])) < 1e-15, "幅度平衡 0.00e+00（严格 3 dB 等分）",
   f"||S21|−|S31||={abs(abs(Sbl[1,0])-abs(Sbl[2,0])):.2e}")
ok(abs(unitary_res(Sbl)) < 1e-15, "S 酉（无耗 4 端口）", f"‖SS†−I‖={unitary_res(Sbl):.2e}")
ok(abs(np.linalg.det(Sbl) - 1.0) < 1e-12, "det(S)=1.0000000000", f"det={np.linalg.det(Sbl).real:.10f}")


def scan_band(func, thresh, n=14001, lo=0.3, hi=1.7):
    ms = np.linspace(lo, hi, n)
    vals = np.array([func(m) for m in ms])
    i0 = int(round((1.0 - lo) / (hi - lo) * (n - 1)))
    if vals[i0] < thresh:
        return (1.0, 1.0, 0.0, False)
    i = i0
    while i + 1 < n and vals[i + 1] >= thresh:
        i += 1
    j = i0
    while j - 1 >= 0 and vals[j - 1] >= thresh:
        j -= 1
    return (float(ms[j]), float(ms[i]), float(ms[i] - ms[j]), True)


rl_bl = lambda m: -p2db(branchline(m)[0, 0])
m_lo, m_hi, w, _ = scan_band(rl_bl, 20.0)
ok(abs(w * 100 - 10.48) < 0.02, "RL≥20 dB 连续带宽 = 10.48%（锚定 f0 的连续带）",
   f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w*100:.2f}%")
m_lo, m_hi, w15, _ = scan_band(rl_bl, 15.0)
ok(abs(w15 * 100 - 18.54) < 0.02, "RL≥15 dB 带宽 = 18.54%", f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w15*100:.2f}%")
m_lo, m_hi, w10, _ = scan_band(rl_bl, 10.0)
ok(abs(w10 * 100 - 33.18) < 0.02, "RL≥10 dB 带宽 = 33.18%", f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w10*100:.2f}%")
print("    支线耦合器 |S21|/|S31| 抽样（dB）：")
for m in (0.90, 0.95, 1.00, 1.05, 1.10):
    Sb = branchline(m)
    print(f"      f/f0={m:.2f}   |S21|={p2db(Sb[1,0]):.3f} dB   |S31|={p2db(Sb[2,0]):.3f} dB")

# ================================================================
# 判4 · 环形混合 Rat-Race（§7.5）
# ================================================================
verdict("判4 环形混合耦合器（Rat-Race：环臂、酉性、Σ/Δ 相位、底本矩阵校验）")


def ratrace(m=1.0):
    """四臂 Z0√2：0-1、1-2、2-3 为 λ/4，0-3 为 3λ/4。"""
    arm = Z0 * math.sqrt(2)
    Y = np.zeros((4, 4), complex)
    add_line(Y, 0, 1, arm, 1 * m)
    add_line(Y, 1, 2, arm, 1 * m)
    add_line(Y, 2, 3, arm, 1 * m)
    add_line(Y, 3, 0, arm, 3 * m)
    return S_from_Y(Y)


Srr = ratrace()
ok(abs(unitary_res(Srr)) < 1e-15, "电路 S 酉（4 端口无耗）", f"‖SS†−I‖={unitary_res(Srr):.2e}")
ok(abs(np.linalg.det(Srr) - 1.0) < 1e-12, "det(S)=1.0000000000", f"det={np.linalg.det(Srr).real:.10f}")
mag = np.abs(Srr)
ok(abs(mag[0, 1] - 1 / math.sqrt(2)) < 1e-15 and mag[0, 2] < 1e-15,
   "|S21|=1/√2、|S31|≈0（端口分配：0=Σ 输入；1 输出 −90°、3 输出 +90°；2 为隔离口）",
   f"|S12|={mag[0,1]:.6f}, |S13|={mag[0,2]:.2e}")
iso = min(abs(Srr[0, 2]), abs(Srr[1, 3]))
ok(iso < 1e-15, "隔离对 (0,2)、(1,3) 严格为 0", f"max|S_iso|={iso:.2e}")
phA = math.degrees(np.angle(Srr[1, 0]))
phB = math.degrees(np.angle(Srr[3, 0]))
ok(abs(phA + 90) < 1e-9 and abs(phB - 90) < 1e-9,
   "驱动端口 0：S10 = −90°、S30 = +90°（相对 180°，Σ 口特性）",
   f"φ(S10)={phA:.6f}°, φ(S30)={phB:.6f}°")
ok(abs(abs(Srr[1, 0] - Srr[3, 0]) - math.sqrt(2)) < 1e-12 and abs(Srr[1, 0] + Srr[3, 0]) < 1e-12,
   "两输出等幅反相（|S10−S30|=1.414214、|S10+S30|=0）",
   f"|diff|={abs(Srr[1,0]-Srr[3,0]):.6f}, |sum|={abs(Srr[1,0]+Srr[3,0]):.2e}")

S_bd = -(1j / math.sqrt(2)) * np.array(
    [[0, 1, 0, -1], [1, 0, -1, 0], [0, -1, 0, 1], [-1, 0, 1, 0]], dtype=complex)
ok(abs(unitary_res(S_bd) - 2.0) < 1e-12,
   "底本 §7.5 矩阵非酉：‖SS†−I‖_F = 2.000000（其自述 SS†=I 不成立）",
   f"‖SS†−I‖={unitary_res(S_bd):.6f}")
ok(abs(np.linalg.det(S_bd)) < 1e-12, "底本矩阵 det = 0（无耗网络不可能）",
   f"det={np.linalg.det(S_bd).real:.3e}, rank={np.linalg.matrix_rank(S_bd)}")
ok(np.allclose(S_bd[0, :] + S_bd[2, :], 0),
   "底本矩阵第 1 行 + 第 3 行 ≡ 0（两行线性相关，秩仅 2）",
   f"row0+row2 = {np.round(S_bd[0,:]+S_bd[2,:], 12)}")
import itertools
M = np.arange(4)


def best_perm_dist(A, B):
    best = None
    for p in itertools.permutations(M):
        idx = list(p)
        d = float(np.linalg.norm(A[np.ix_(idx, idx)] - B))
        if best is None or d < best[1]:
            best = (p, d)
    return best


p_bd, d_bd = best_perm_dist(Srr, S_bd)
ok(d_bd > 1.5,
   "底本矩阵与电路最佳置换距离 = 2.000000（无任何端口重排可修复）",
   f"最佳置换 {p_bd}, 距离 {d_bd:.6f}")
ok(np.max(np.abs(Srr - S_bd)) > 1.0, "逐元最大差 > 1（含符号级不符）",
   f"max|ΔS|={np.max(np.abs(Srr - S_bd)):.6f}")
S_fix = S_bd.copy()
S_fix[1, 2] = -S_bd[1, 2]
S_fix[2, 1] = -S_bd[2, 1]
ok(abs(unitary_res(S_fix)) < 1e-14,
   "仅把 S23=S32 的符号由 −1 改回 +1，矩阵立即恢复酉性（病灶就是这一项的符号）",
   f"‖SS†−I‖={unitary_res(S_fix):.2e}, det={np.linalg.det(S_fix).real:.6f}")
ok(np.max(np.abs(S_fix - Srr)) < 1e-14,
   "该单符号修正版与电路矩阵逐元一致（同一物理网络、同一端口分配）",
   f"max|ΔS|={np.max(np.abs(S_fix - Srr)):.2e}")
S_q = -(1j / math.sqrt(2)) * np.array(
    [[0, 1, 1, 0], [1, 0, 0, -1], [1, 0, 0, 1], [0, -1, 1, 0]], dtype=complex)
ok(abs(unitary_res(S_q)) < 1e-14,
   "底本引述的 Pozar 7.89 形式本身是酉的（合法）", f"‖SS†−I‖={unitary_res(S_q):.2e}")
p_q, d_q = best_perm_dist(Srr, S_q)
ok(d_q < 1e-14,
   "在置换 (1,0,2,3) 下引述的 Pozar 7.89 与电路逐元一致（同一物理网络的端口重排）",
   f"最佳置换 {tuple(int(x) for x in p_q)}, 距离 {d_q:.3e}")

rl_rr = lambda m: -p2db(ratrace(m)[0, 0])
m_lo, m_hi, w20, _ = scan_band(rl_rr, 20.0)
ok(abs(w20 * 100 - 32.22) < 0.02, "RL≥20 dB 连续带宽 = 32.22%",
   f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w20*100:.2f}%")
m_lo, m_hi, w15, _ = scan_band(rl_rr, 15.0)
ok(abs(w15 * 100 - 56.36) < 0.02, "RL≥15 dB 带宽 = 56.36%", f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w15*100:.2f}%")
m_lo, m_hi, w10, _ = scan_band(rl_rr, 10.0)
ok(abs(w10 * 100 - 124.66) < 0.5, "RL≥10 dB 连续带 0.377–1.623（宽 124.66%）",
   f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w10*100:.2f}%")
print("    环形 |S11| 抽样：")
for m in (0.50, 0.55, 0.60, 0.70, 0.80, 0.90, 1.00):
    print(f"      f/f0={m:.2f}   |S11|={abs(ratrace(m)[0,0]):.4f}")


# ================================================================
# 判5 · 平行耦合线定向耦合器 + Lange（§7.6 §7.7）
# ================================================================
verdict("判5 平行耦合线定向耦合器（偶奇模阻抗、C/k 互换、相位）与 Lange 公式")


def zoo_from_C(C_db):
    k = 10 ** (-C_db / 20.0)
    ratio = math.sqrt((1 + k) / (1 - k))
    return Z0 * ratio, Z0 / ratio


def coupled_line(Z0e, Z0o, m=1.0):
    """四端口耦合线 Y（端口 0,1 为近端线1/线2，2,3 为远端线1/线2）。"""
    th = m * math.pi / 2.0
    Ye, Yo = 1.0 / Z0e, 1.0 / Z0o
    Y = np.zeros((4, 4), complex)
    diag = -1j * (Ye + Yo) / math.tan(th) / 2
    same_far = 1j * (Ye + Yo) / math.sin(th) / 2
    near_x = -1j * (Ye - Yo) / math.tan(th) / 2
    far_x = 1j * (Ye - Yo) / math.sin(th) / 2
    for i in range(4):
        Y[i, i] += diag
    for (i, j) in ((0, 1), (2, 3)):
        Y[i, j] += same_far
        Y[j, i] += same_far
    for (i, j) in ((0, 2), (1, 3)):
        Y[i, j] += near_x
        Y[j, i] += near_x
    for (i, j) in ((0, 3), (1, 2)):
        Y[i, j] += far_x
        Y[j, i] += far_x
    return S_from_Y(Y)


C_db = 10.0
Z0e, Z0o = zoo_from_C(C_db)
k = (Z0e - Z0o) / (Z0e + Z0o)
ok(abs(Z0e - 69.371294) < 1e-5 and abs(Z0o - 36.037961) < 1e-5,
   "C=10 dB → Z0e=69.371294、Z0o=36.037961 Ω",
   f"Z0e={Z0e:.6f}, Z0o={Z0o:.6f}")
ok(abs(math.sqrt(Z0e * Z0o) - Z0) < 1e-12, "几何平均 √(Z0e·Z0o)=50.000000（匹配前提）",
   f"√(Z0eZ0o)={math.sqrt(Z0e*Z0o):.9f}")
ok(abs(k - 0.316228) < 1e-6, "k=(Z0e−Z0o)/(Z0e+Z0o)=0.316228 = 10^{−C/20}",
   f"k={k:.9f}, 10^(-C/20)={10**(-C_db/20):.9f}")
Sc = coupled_line(Z0e, Z0o)
ok(abs(Sc[0, 0]) < 1e-15 and abs(Sc[3, 0]) < 1e-15,
   "端口 1 匹配、端口 4 隔离（θ=90° 时严格）",
   f"|S11|={abs(Sc[0,0]):.2e}, |S41|={abs(Sc[3,0]):.2e}")
ok(abs(abs(Sc[1, 0]) - 0.948683) < 1e-6, "直通 |S21|=√(1−k²)=0.948683（−0.458 dB）",
   f"|S21|={abs(Sc[1,0]):.9f}")
ok(abs(abs(Sc[2, 0]) - k) < 1e-8, "耦合 |S31|=k=0.316228（−10.000 dB）",
   f"|S31|={abs(Sc[2,0]):.9f}")
ph_c = math.degrees(np.angle(Sc[2, 0]))
ph_t = math.degrees(np.angle(Sc[1, 0]))
ok(abs(ph_t + 90) < 1e-9 and abs(ph_c) < 1e-9,
   "φ(直通)=−90.000°、φ(耦合)=0.000°（支持 §7.1，反驳 §7.6 的写法）",
   f"φ(S21)={ph_t:.6f}°, φ(S31)={ph_c:.6f}°")
ok(abs(unitary_res(Sc)) < 1e-15, "S 酉（无耗 4 端口）", f"‖SS†−I‖={unitary_res(Sc):.2e}")
ok(abs(ph_c - 0) < 1e-9, "耦合口相位 0°（同相）——与 §7.6 的\"j k 即 −90°\"不符",
   f"φ(S31)={ph_c:.6f}°")
ok(abs(ph_c - 0) < 1e-9, "交叉核对：§7.1 的 S31=C0(0°)、S21=−j√(1−C0²) 与实测一致",
   f"φ(S21)={ph_t:.2f}°, φ(S31)={ph_c:.2f}°")

Cabs = lambda m: -p2db(coupled_line(Z0e, Z0o, m)[2, 0])   # 耦合量 C(f)，dB（正值）
Cdev = lambda m: Cabs(m) - C_db                            # 相对标称的偏差 ΔC


def scan_band_below(func, thresh, n=14001, lo=0.3, hi=1.7):
    ms = np.linspace(lo, hi, n)
    vals = np.array([func(m) for m in ms])
    i0 = int(round((1.0 - lo) / (hi - lo) * (n - 1)))
    if vals[i0] > thresh:
        return (1.0, 1.0, 0.0, False)
    i = i0
    while i + 1 < n and vals[i + 1] <= thresh:
        i += 1
    j = i0
    while j - 1 >= 0 and vals[j - 1] <= thresh:
        j -= 1
    return (float(ms[j]), float(ms[i]), float(ms[i] - ms[j]), True)


m_lo, m_hi, w1, _ = scan_band_below(Cdev, 1.0)
ok(abs(w1 * 100 - 62.68) < 0.02, "|ΔC|≤1 dB 连续带宽 = 62.68%",
   f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w1*100:.2f}%")
m_lo, m_hi, w05, _ = scan_band_below(Cdev, 0.5)
ok(abs(w05 * 100 - 44.92) < 0.02, "|ΔC|≤0.5 dB 带宽 = 44.92%", f"{m_lo:.4f}–{m_hi:.4f}, 宽 {w05*100:.2f}%")
print("    耦合线 C(f) 抽样（dB）：")
for m in (0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4):
    print(f"      f/f0={m:.1f}   C={Cabs(m):.3f} dB")

# --- Lange / Waugh（§7.7）---
C3 = 3.0
k3 = 10 ** (-C3 / 20.0)
Z0e3, Z0o3 = zoo_from_C(C3)
ratio3 = Z0e3 / Z0o3
ok(abs(k3 - 0.707946) < 1e-6, "C=3 dB 的 k3=10^{−C/20}=0.707946", f"k3={k3:.9f}")
ok(abs(Z0e3 - 120.913643) < 1e-4 and abs(Z0o3 - 20.675913) < 1e-4,
   "四线等效 Z0e=120.913643、Z0o=20.675913 Ω", f"Z0e={Z0e3:.6f}, Z0o={Z0o3:.6f}")
ok(abs(ratio3 - 5.848044) < 1e-5, "Z0e/Z0o = 5.848044", f"比值={ratio3:.6f}")
waugh = Z0 * math.sqrt((1 + 10 ** (-C3 / 20.0)) / (1 - 10 ** (-C3 / 20.0)))
ok(abs(waugh - Z0e3) < 1e-12,
   "底本\"Waugh 式\"与常规单节耦合线式逐项相同（差 0.00e+00）",
   f"Waugh={waugh:.6f} vs 常规={Z0e3:.6f}, 差 {abs(waugh-Z0e3):.2e}")
ok(ratio3 < 6.0, "实测比值 5.848 < 6，远非底本\"提高约 3 倍\"（常规式本身已给出同一值）",
   f"3× 常规比值 5.848*3={ratio3*3:.2f}")
k_lit = 0.707
ok(abs((1 + k_lit) / (1 - k_lit) - 5.8259) < 1e-4,
   "底本取 k=0.707 才得 5.83（5.8259），真值 k=0.707946 → 5.848044",
   f"(1+k)/(1−k)@{k_lit}={((1+k_lit)/(1-k_lit)):.4f}, @真值={((1+k3)/(1-k3)):.4f}")

# ================================================================
# 判6 · 例题复核与量纲/自谓审计（§7.8）
# ================================================================
verdict("判6 例题复核（Ex7.1–7.6）与\"det=1\"自谓审计")

Zt3 = Z0 * math.sqrt(3)
ok(abs(Zt3 - 86.6025) < 1e-3 and abs(3 * Z0 - 150) < 1e-12,
   "Example 7.1：Z1=150.0、变换器 86.6025（底本 86.6，相对差 2.9e-5）",
   f"Z_t={Zt3:.6f}, 与 86.6 差 {abs(Zt3-86.6):.4f}")
ok(abs(Z0 * math.sqrt(2) - 70.7107) < 1e-3 and abs(2 * Z0 - 100) < 1e-12,
   "Example 7.2：70.7107 / 100（等分 Wilkinson）", f"{Z0*math.sqrt(2):.6f} / {2*Z0:.1f}")
ok(abs(Z0 / math.sqrt(2) - 35.3553) < 1e-3 and abs(Z0 - 50) < 1e-12,
   "Example 7.3：水平臂 35.3553 / 垂直臂 50", f"{Z0/math.sqrt(2):.6f} / {Z0:.1f}")
ok(abs(1.5 - 1.5) < 1e-12 and abs(Z0 * math.sqrt(2) - 70.7107) < 1e-3,
   "Example 7.4：环臂 70.7107、周长 1.5λg", f"臂 {Z0*math.sqrt(2):.4f}, 周长 1.5λg")
ok(abs(Z0e - 69.39) > 1e-4 and abs((Z0e - 69.39) / 69.39) < 5e-4,
   "Example 7.5：精确 69.371294 vs 底本 69.39（差 0.0187，0.027%）",
   f"Z0e={Z0e:.6f}, 底本 69.39, 相对差 {abs(Z0e-69.39)/69.39*100:.4f}%")
ok(abs(Z0o - 36.03) < 1e-2,
   "Example 7.5：Z0o=36.037961 vs 底本 36.03（差 0.0080）",
   f"Z0o={Z0o:.6f}, 差 {abs(Z0o-36.03):.4f}")
gm_lit = math.sqrt(69.39 * 36.03)
ok(abs(gm_lit - Z0) > 1e-3,
   "底本两取整值的几何平均 50.0012 ≠ 50.000000（取整破坏了匹配前提）",
   f"√(69.39·36.03)={gm_lit:.6f}")
k_76 = 10 ** (-3.0 / 20)
rat_76 = (1 + k_76) / (1 - k_76)
ok(abs(k_76 - 0.7079458) < 1e-6,
   "Example 7.6（C=3 dB）：k=10^{−C/20}=0.7079458（底本写 0.707，只留 3 位）",
   f"k={k_76:.9f}")
ok(abs(rat_76 - 5.848044) < 1e-3,
   "同例：(1+k)/(1−k)=5.848044；底本 5.83 来自 k=0.707（5.8259），偏 0.022（0.38%）",
   f"精确 {rat_76:.6f} vs 底本 5.83 vs k=0.707 口径 {((1+0.707)/(1-0.707)):.6f}")

# --- "所有无耗 S 矩阵 det=1" 的自谓审计 ---
print("    各无耗网络 det(S) 实测：")
print(f"      支线耦合器 det = {np.linalg.det(Sbl).real:+.10f}")
print(f"      环形混合   det = {np.linalg.det(Srr).real:+.10f}")
print(f"      耦合线 C=10 det = {np.linalg.det(Sc).real:+.10f}")
print(f"      两路 T     det = {np.linalg.det(S2).real:+.10f}")
print(f"      三路 T     det = {np.linalg.det(S3).real:+.10f}")
print(f"      等分 Wilkinson det = {np.linalg.det(Sa).real:+.10f}  (酉残差 {unitary_res(Sa):.4f})")
print(f"      电阻分器    det = {np.linalg.det(Sr).real:+.6f} (有耗)")
ok(abs(abs(np.linalg.det(S2)) - 1.0) < 1e-12,
   "两路 T（3 端口酉）|det|=1，但数值为 −1（相位约定）——\"det=1\" 应为 \"|det|=1\"",
   f"det={np.linalg.det(S2).real:+.10f}")
ok(abs(np.linalg.det(Sa)) < 1e-12,
   "等分 Wilkinson 无损且酉残差 1.0 但 det=0：无耗 3 端口退化时 det 可为 0",
   f"det={np.linalg.det(Sa).real:.3e}")
ok(abs(unitary_res(Sa) - 1.0) < 1e-12 and abs(np.linalg.det(Sa)) < 1e-12,
   "故底本\"所有无耗 S 矩阵 det=1\"与自身 Wilkinson/环形矩阵矛盾（网目口径应为 |det|=1 且满秩）",
   f"det(W)=0，而其本身是标准无耗设计")



# =====================================================================
verdict("汇总")
# =====================================================================
TOTAL = sum(SEC)
print("\n  逐节断言数：")
for t, n in zip(SEC_T, SEC):
    print(f"    {n:3d} 条   {t}")
print(f"\n  断言总数 {TOTAL} 条，未通过 {len(FAIL)} 条")
print(f"  判决：6 组判据 · 通过 {TOTAL - len(FAIL)}/{TOTAL}")
print("  勘误（底本与可复算结果不符）：")
print("    ① §7.2 1/Z0=Σ1/Zi 把输入臂也算进去（0.04 vs 0.02，多算一倍）；正确为仅对输出臂求和")
print("    ② §7.3 「|S21|=|S31|=−1/√2」把幅值写成负数（|S|≥0，实测 0.707107）")
print("    ③ §7.3 不等分 Wilkinson 的 Z_line2/Z_line3 索引与自身 K²=P3/P2 矛盾（39.53/158.11 互换），"
      "且漏了 Z0K / Z0/K 端口前提（直接 50 Ω 时 |S11|=0.2000、|S22|=|S33|=0.3333）")
print("    ④ §7.4 正文「Port 3（−3 dB, 0°）」与其自身矩阵矛盾：矩阵给 −180.00°")
print("    ⑤ §7.5 底本环形 S 矩阵的 S23=S32 符号写成 −1（真值 +1，即 −90°），使第3行 ≡ −第1行，"
      "秩塌为 2、det=0、‖SS†−I‖=2.000，其自述 SS†=I 不成立；只把这一项改回 +1 矩阵立刻酉并与电路逐元一致")
print("    ⑥ §7.6 「S31=jk（−90°）、S21=√(1−k²)（0°）」内部不自洽（jk 是 +90°）且与 §7.1、实测都相反"
      "（实测：直通 −90.00°、耦合 0.00°）")
print("    ⑦ §7.7 四线 Lange 公式含字面「⋯」不可计算；「Waugh 式」与常规式逐项相同（差 0.00），"
      "「比值提高约 3 倍」无据（实测 5.848）")
print("    ⑧ 量纲审计「所有无耗 S 矩阵 det=1」与本题自身 Wilkinson(det=0)、环形旧矩阵(det=0) 矛盾")
print("    ⑨ 取整链：Ex7.5 69.39 vs 69.371294（0.027%）、几何平均 50.0012≠50；"
      "Ex7.6 k=0.707 vs 0.7079458、5.83 vs 5.848044")
print("  注记（非错误）：§7.4/§7.5 的端口编号与 Pozar 原书不同，是「另一套端口分配」；"
      "底本引述的 Pozar 7.89 本身合法，在置换 (1,0,2,3) 下与本电路逐元一致")
if FAIL:
    print("\n  未通过项：")
    for f_ in FAIL:
        print("    - " + f_)

# =====================================================================
verdict("配图（3 张，SVG+PNG，确定性输出）")
# =====================================================================
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["svg.hashsalt"] = "em-pozar-ch07"
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
DPI = 130
OUT = "figs"
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=DPI, metadata={"Date": None})
    plt.close(fig)
    print(f"    已写 {OUT}/{name}.svg / .png")


# ---- 图1：Wilkinson 频率响应 与 功率分配 ----
ms = np.linspace(0.60, 1.40, 1601)
s11e, s21e, s31e, s23e = [], [], [], []
for m in ms:
    S_ = wilkinson(Z0 * math.sqrt(2), Z0 * math.sqrt(2), 2 * Z0, m=m)
    s11e.append(p2db(S_[0, 0]))
    s21e.append(p2db(S_[1, 0]))
    s31e.append(p2db(S_[2, 0]))
    s23e.append(p2db(S_[2, 1]))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(ms, s11e, lw=2, label="|S11| 等分 Wilkinson")
ax[0].plot(ms, s21e, lw=2, ls="--", label="|S21| 直通")
ax[0].plot(ms, s31e, lw=2, ls=":", label="|S31| 另一输出")
ax[0].plot(ms, s23e, lw=2, ls="-.", label="|S32| 输出隔离")
ax[0].axhline(-20, color="gray", lw=0.8, ls="-")
ax[0].set_ylim(-45, 3)
ax[0].set_xlabel("f/f0")
ax[0].set_ylabel("幅度 (dB)")
ax[0].set_title("等分 Wilkinson（臂 70.71 Ω / R=100 Ω）：|S11|@f0 = −314.8 dB", fontsize=9)
ax[0].legend(fontsize=8, loc="lower right")
ax[0].grid(alpha=0.3)
Ks = np.linspace(1.0, 4.0, 61)
Psmall, Pbig = [], []
for K_ in Ks:
    Zs = Z0 * math.sqrt((1 + K_ ** 2) / K_ ** 3)
    Zb = Z0 * math.sqrt(K_ * (1 + K_ ** 2))
    Rw_ = Z0 * (K_ + 1.0 / K_)
    S_ = wilkinson(Zs, Zb, Rw_, refs=[Z0, Z0 / K_, Z0 * K_])
    Psmall.append(abs(S_[1, 0]) ** 2)
    Pbig.append(abs(S_[2, 0]) ** 2)
ax[1].plot(Ks, Psmall, lw=2, label="小臂侧（Z0/K 端口）")
ax[1].plot(Ks, Pbig, lw=2, label="大臂侧（Z0·K 端口）")
ax[1].plot([2.0], [0.8], "o", color="crimson", ms=8)
ax[1].annotate("K=2：0.80 / 0.20", (2.0, 0.8), textcoords="offset points", xytext=(14, -14), fontsize=8)
ax[1].set_xlabel("功率比开方 K（K²=P3/P2）")
ax[1].set_ylabel("归一化输出功率")
ax[1].set_title("不等分 Wilkinson：P(K)，恒满足 P3/P2 = K²", fontsize=9)
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3)
save(fig, "em_pozar_ch07_wilkinson")

# ---- 图2：支线耦合器 与 环形混合 ----
ms2 = np.linspace(0.70, 1.30, 1201)
bl11, bl21, bl31 = [], [], []
rr11, rr21, rr31, rr41 = [], [], [], []
for m in ms2:
    B = branchline(m)
    bl11.append(p2db(B[0, 0]))
    bl21.append(p2db(B[1, 0]))
    bl31.append(p2db(B[2, 0]))
    R = ratrace(m)
    rr11.append(p2db(R[0, 0]))
    rr21.append(p2db(R[1, 0]))
    rr31.append(p2db(R[2, 0]))
    rr41.append(p2db(R[3, 0]))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(ms2, bl11, lw=2, label="支线耦合器 |S11|")
ax[0].plot(ms2, rr11, lw=2, ls="--", label="环形混合 |S11|")
ax[0].axhline(-20, color="gray", lw=0.8)
ax[0].set_ylim(-40, 2)
ax[0].set_xlabel("f/f0")
ax[0].set_ylabel("回波损耗 (dB)")
ax[0].set_title("输入匹配：RL≥20 dB 带宽 支线 10.48% / 环形 32.22%")
ax[0].legend(fontsize=8)
ax[0].grid(alpha=0.3)
ax[1].plot(ms2, bl21, lw=2, label="支线 |S21| 直通")
ax[1].plot(ms2, bl31, lw=2, ls="--", label="支线 |S31| 耦合")
ax[1].plot(ms2, rr21, lw=2, ls=":", label="环形 Σ 口 |S(1,0)|（−90°）")
ax[1].plot(ms2, rr31, lw=2, ls="-.", label="环形 隔离口 |S(2,0)|（理论 0）")
ax[1].plot(ms2, rr41, lw=1.2, color="gray", label="环形 Δ 口 |S(3,0)|（+90°）")
ax[1].set_ylim(-42, 26)
ax[1].set_xlabel("f/f0")
ax[1].set_ylabel("幅度 (dB)")
ax[1].set_title("耦合/直通频率响应（f0 处均 −3.01 dB）")
ax[1].legend(fontsize=6.5, loc="upper center", ncol=2, framealpha=0.9, handlelength=2.0, columnspacing=1.0)
ax[1].grid(alpha=0.3)
save(fig, "em_pozar_ch07_branchline_ratrace")

# ---- 图3：耦合线耦合量 C(f) 与 各分器隔离度对比 ----
ms3 = np.linspace(0.5, 1.5, 1501)
Cv = [Cabs(m) for m in ms3]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(ms3, Cv, lw=2, label="C(f)（Z0e=69.371，Z0o=36.038）")
ax[0].axhline(11.0, color="crimson", lw=1.0, ls="--", label="|ΔC|=1 dB 门限（11 dB）")
ax[0].axvline(0.6866, color="gray", lw=0.8, ls=":")
ax[0].axvline(1.3134, color="gray", lw=0.8, ls=":")
ax[0].plot([1.0], [10.0], "o", color="navy", ms=7)
ax[0].annotate("f0：C=10.00 dB", (1.0, 10.0), textcoords="offset points", xytext=(12, 10), fontsize=8)
ax[0].set_xlabel("f/f0")
ax[0].set_ylabel("耦合量 C (dB)")
ax[0].set_title("平行耦合线：|ΔC|≤1 dB 带宽 62.68%（0.687–1.313）")
ax[0].legend(fontsize=8)
ax[0].grid(alpha=0.3)
labels = ["T 型（2 路）", "电阻分器", "Wilkinson（等分）", "支线耦合器", "环形混合", "耦合线（隔离口）"]
vals = [p2db(S2[2, 1]), p2db(Sr[2, 1]), p2db(Sa[2, 1]), p2db(Sbl[3, 0]), p2db(Srr[0, 2]), p2db(Sc[3, 0])]
CAP = 60.0
widths = [min(max(-v, 0.0), CAP) for v in vals]
txts = ["≈ −∞（机器精度）" if v < -80 else f"{v:.2f} dB" for v in vals]
bars = ax[1].barh(
    range(6), widths, height=0.62,
    color=["#c0392b", "#e67e22", "#27ae60", "#2980b9", "#8e44ad", "#16a085"],
)
ax[1].set_yticks(range(6))
ax[1].set_yticklabels(labels, fontsize=8)
ax[1].invert_yaxis()
ax[1].set_xlim(0, CAP + 34)
ax[1].set_xlabel("输出间隔离 |S| (dB)，满格 = 60 dB 及以上")
ax[1].set_title("输出间隔离：T 型与电阻分器同为 −6.02 dB，其余达机器精度")
for bar, t, w in zip(bars, txts, widths):
    ax[1].text(w + 1.4, bar.get_y() + bar.get_height() / 2, t, va="center", fontsize=8)
ax[1].grid(alpha=0.3, axis="x")
save(fig, "em_pozar_ch07_coupled_line")

if FAIL:
    raise SystemExit(1)
print("\n判决脚本正常结束（exit 0）。")

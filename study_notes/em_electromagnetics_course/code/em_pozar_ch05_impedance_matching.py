# -*- coding: utf-8 -*-
"""
EM 精读轨道 第 28 轮 / EM round 28 —— Pozar《Microwave Engineering》4e ch5
Impedance Matching and Tuning（阻抗匹配与调谐）判决脚本

底本：study_notes/pozar/notes/pozarch05_impedance_matching.md（4222 字符）
口径：e^{jωt}；无耗线；Z0 = 50 Ω；f0 = 1 GHz（λ0 = 0.3 m，β = 2π/λ0）
判决方式：底本公式一律当"待验命题"，用电路直解（节点导纳/传输线公式）与
矩阵/积分数值去做核对，不引原书页码内容。
"""
import math
import numpy as np

# ---------------- 基本量 ----------------
Z0 = 50.0
Y0 = 1.0 / Z0
C0 = 2.99792458e8
F0 = 1.0e9
LAM0 = C0 / F0
BETA = 2.0 * math.pi / LAM0

ASSERTS = []
VERDICTS = []
ERRATA = []
SEC = []
CUR = [0]


def ok(cond, msg):
    ASSERTS.append((bool(cond), msg))
    SEC[CUR[0]] += 1
    if not cond:
        print("  [FAIL] " + msg)
    return cond


def verdict(title):
    VERDICTS.append(title)
    SEC.append(0)
    CUR[0] = len(VERDICTS) - 1
    print("=" * 70)
    print(title)
    print("=" * 70)


def erratum(msg):
    ERRATA.append(msg)


# ---------------- 电路工具 ----------------
def z2y(z):
    return 1.0 / z


def y2z(y):
    return 1.0 / y


def zin_from_load(ZL, theta, Zc):
    """无耗线段（电长度 theta=βd，特性阻抗 Zc）看入阻抗"""
    t = math.tan(theta)
    return Zc * (ZL + 1j * Zc * t) / (Zc + 1j * ZL * t)


def s11_from_zin(zin, zref=Z0):
    return (zin - zref) / (zin + zref)


def vswr(g):
    a = abs(g)
    return (1 + a) / (1 - a) if a < 1 else float("inf")


def vswr_from_zin(zin, zref=Z0):
    return vswr(s11_from_zin(zin, zref))


def vswr_from_y(yin, yref=Y0):
    return vswr((yref - yin) / (yref + yin))


# ---------------- 判 1：L 型匹配网络 ----------------
verdict("判1  L 型两元件匹配：底本闭式解与电路直解对不上，正确闭式解由 Re(Y)、Im(Y) 两条约束反解")

def lsection_correct(ZL):
    """由电路直解反解出全部可行解 (order, B, Xs)
    order='shunt_first'：并联元件跨接在负载上，再串元件
    order='series_first'：串元件在负载侧，再并联元件
    """
    R = ZL.real
    X = ZL.imag
    YL = 1.0 / ZL
    G, BL = YL.real, YL.imag
    sols = []
    # (a) 先并后串：要求 G <= 1/Z0
    disc = G / Z0 - G * G
    if disc >= 0:
        Bt = math.sqrt(disc)
        for sgn in (+1, -1):
            B = sgn * Bt - BL
            Xs = sgn * Bt * Z0 / G
            sols.append(("shunt_first", B, Xs))
    # (b) 先串后并：要求 R <= Z0
    disc2 = R * Z0 - R * R
    if disc2 >= 0:
        Xt = math.sqrt(disc2)
        for sgn in (+1, -1):
            Xs = sgn * Xt - X
            B = sgn * Xt / (R * Z0)
            sols.append(("series_first", B, Xs))
    return sols


def apply_lsection(ZL, order, B, Xs):
    if order == "shunt_first":
        y1 = 1.0 / ZL + 1j * B
        return y2z(y1) + 1j * Xs
    z1 = ZL + 1j * Xs
    y1 = 1.0 / z1 + 1j * B
    return y2z(y1)


# 底本 5.1.1 闭式（照抄）
def lsection_base(ZL):
    R, X = ZL.real, ZL.imag
    if R > Z0:
        Q = math.sqrt(R / Z0 - 1.0)
        return ("shunt_first", Q / R, R / Q)
    else:
        Q = math.sqrt(Z0 / R - 1.0)
        return ("series_first", Q / Z0, Q * Z0)


for RL in (100.0, 200.0, 25.0, 12.5):
    ZL = complex(RL, 0.0)
    sols = lsection_correct(ZL)
    best = min(abs(s11_from_zin(apply_lsection(ZL, *s))) for s in sols)
    ok(best < 1e-12, f"R_L={RL}Ω：正确闭式解在 f0 处 |S11|<1e-12（实测 {best:.2e}）")
    order_b, B_b, X_b = lsection_base(ZL)
    zb = apply_lsection(ZL, order_b, B_b, X_b)
    gb = s11_from_zin(zb)
    print(f"  R_L={RL:5.1f}Ω  底本: Q->X={X_b:9.3f}Ω B={B_b:9.5f}S  =>  Zin={zb:.3f}  |S11|={abs(gb):.4f} VSWR={vswr(gb):.3f}")
    for s in sols:
        zi = apply_lsection(ZL, *s)
        print(f"      正解 {s[0]:12s} X_s={s[2]:9.3f}Ω B={s[1]:9.5f}S => Zin={zi:.3f} |S11|={abs(s11_from_zin(zi)):.1e}")
    ok(vswr(gb) > 1.5, f"R_L={RL}Ω：底本闭式 VSWR={vswr(gb):.3f} > 1.5（判为不匹配）")

# 关系式：底本 X 与正解 X 的比值
for RL in (100.0, 200.0):
    Q = math.sqrt(RL / Z0 - 1.0)
    ok(abs(RL / Q - (1 + 1 / Q ** 2) * (Q * Z0)) < 1e-9,
       f"R_L={RL}Ω 且 R>Z0：底本 X=R_L/Q 恒等于 (1+1/Q²)·QZ0，比值 {1 + 1/Q**2:.4f}（多乘 1+1/Q²）")
for RL in (25.0, 12.5):
    Q = math.sqrt(Z0 / RL - 1.0)
    ok(abs(Q * Z0 - (Z0 / RL) * (Q * RL)) < 1e-9,
       f"R_L={RL}Ω 且 R<Z0：底本 X=QZ0 恒等于 (Z0/R)·Q R_L，比值 {Z0/RL:.4f}")



# 8 种拓扑枚举：只有 2 种能在 f0 精确匹配
def topology_hits(ZL):
    sols = lsection_correct(ZL)
    hits = []
    for order in ("shunt_first", "series_first"):
        for sgn_x in (+1, -1):
            for sgn_b in (+1, -1):
                for (o, B, Xs) in sols:
                    if o != order or abs(Xs) < 1e-12 or abs(B) < 1e-12:
                        continue
                    if math.copysign(1.0, Xs) != sgn_x or math.copysign(1.0, B) != sgn_b:
                        continue
                    zin = apply_lsection(ZL, o, B, Xs)
                    if abs(s11_from_zin(zin)) < 1e-12:
                        hits.append((order, sgn_x, sgn_b, B, Xs))
    return hits


for RL in (100.0, 25.0):
    ZL = complex(RL, 0.0)
    hits = topology_hits(ZL)
    if RL > Z0:
        ordered = "先并（跨接负载）后串"
    else:
        ordered = "先串（接负载侧）后并"
    print(f"  R_L={RL:5.1f}Ω（{'R>Z0' if RL>Z0 else 'R<Z0'}，可行拓扑={ordered}）：")
    print(f"    8 种拓扑中可精确匹配的 = {len(hits)} 种")
    for h in hits:
        print(f"      {h[0]:12s} 串元件符号={h[1]:+d} 并元件符号={h[2]:+d}  X_s={h[4]:8.3f}Ω  B={h[3]:9.5f}S")
    ok(len(hits) == 2, f"R_L={RL}Ω：8 种拓扑中恰有 2 种能实现 f0 精确匹配（实测 {len(hits)}）")

erratum("勘① §5.1.1 R_L>Z0 的串联电抗 X=R_L/Q 恒偏大 (1+1/Q²) 倍：Q=1、R_L=100Ω 时底本给 100Ω、正解 50Ω，按底本值 |S11|=0.447、VSWR=2.618")
erratum("勘② §5.1.1 R_L<Z0 的串联电抗 X=Q·Z0 恒偏大 Z0/R_L 倍：R_L=25Ω 时底本给 50Ω、正解 25Ω；且该式只在「先串后并」拓扑成立")
print()

# ---------------- 判 2：单枝节调谐 ----------------
verdict("判2  并联单枝节：d 由 Re(Y)=Y0 定、ℓ 由 Im(Y) 归零定；底本把 j 写进了电纳本身")

def yin_at(ZL, d):
    th = BETA * d
    return 1.0 / zin_from_load(ZL, th, Z0)


def solve_d_single_stub(ZL, n=40000):
    """返回 (0, λ/2) 内使 Re(Y)=Y0 的全部 d"""
    lam = LAM0
    ds = np.linspace(1e-9, 0.4999 * lam, n)
    gv = np.array([yin_at(ZL, d).real - Y0 for d in ds])
    roots = []
    for i in range(len(ds) - 1):
        a, b = gv[i], gv[i + 1]
        if a == 0.0:
            roots.append(ds[i])
            continue
        if a * b < 0:
            lo, hi = ds[i], ds[i + 1]
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                gm = yin_at(ZL, mid).real - Y0
                if gm * a <= 0:
                    hi = mid
                else:
                    lo = mid
            roots.append(0.5 * (lo + hi))
    return roots


def stub_len_short(B_need):
    """并联短路枝节提供 -jB_need；返回 ℓ∈(0,λ/2)"""
    x = B_need / Y0
    return math.atan2(1.0, x) / BETA


def stub_len_open(B_need):
    """并联开路枝节提供 -jB_need；返回 ℓ∈(0,λ/2)"""
    y = -B_need / Y0
    x = math.atan(y)
    if x <= 0:
        x += math.pi
    return x / BETA


loads = [complex(50.0, 50.0), complex(25.0, -50.0), complex(100.0, 100.0)]
for ZL in loads:
    print(f"  负载 Z_L={ZL.real:.1f}{ZL.imag:+.1f}j Ω")
    roots = solve_d_single_stub(ZL)
    print(f"    可行 d 数量 = {len(roots)}；d/λ0 = {[round(r/LAM0, 5) for r in roots]}")
    ok(len(roots) >= 1, f"Z_L={ZL}：至少存在一个 d 使 Re(Y)=Y0（实测 {len(roots)} 个）")
    for d in roots:
        yv = yin_at(ZL, d)
        B_need = yv.imag
        for tag, fn in (("短路枝", stub_len_short), ("开路枝", stub_len_open)):
            ell = fn(B_need)
            ytot = yv + 1j * (-B_need)
            g_tot = (Y0 - ytot) / (Y0 + ytot)
            print(f"      d/λ0={d/LAM0:.5f} {tag} ℓ/λ0={ell/LAM0:.5f}  →  |S11|={abs(g_tot):.2e}  VSWR={vswr(g_tot):.6f}")
            ok(abs(g_tot) < 1e-10, f"Z_L={ZL} d/λ0={d/LAM0:.4f} {tag}：合枝节后 |S11|<1e-10（实测 {abs(g_tot):.2e}）")

# 底本 5.2 枝节电纳式：j 混进了 B（B 应为实值电纳）
for frac in (0.125, 0.375):
    ell = frac * LAM0
    B_sc_true = -Y0 * 1.0 / math.tan(BETA * ell)
    B_oc_true = +Y0 * math.tan(BETA * ell)
    base_sc = -1j * Y0 / math.tan(BETA * ell)
    base_oc = +1j * Y0 * math.tan(BETA * ell)
    print(f"    ℓ/λ0={frac}:  短路枝 B_true={B_sc_true:+.6f} S，底本 B_sc={base_sc:+.6f}（÷j 后与真值差 {abs(base_sc/1j-B_sc_true):.2e}）")
    print(f"                开路枝 B_true={B_oc_true:+.6f} S，底本 B_oc={base_oc:+.6f}（÷j 后与真值差 {abs(base_oc/1j-B_oc_true):.2e}）")
    ok(abs(base_sc / 1j - B_sc_true) < 1e-12, f"ℓ/λ0={frac}：底本短路枝式 ÷j 即正解实电纳")
    ok(abs(base_oc / 1j - B_oc_true) < 1e-12, f"ℓ/λ0={frac}：底本开路枝式 ÷j 即正解实电纳")
    zsc = 1j * Z0 * math.tan(BETA * ell)
    ok(abs((1.0 / zsc).real) < 1e-12, f"ℓ/λ0={frac}：短路枝输入导纳实部为 0（纯电纳）")

erratum("勘③ §5.2 枝节电纳式 B_sc=−jY0·cot(βℓ)、B_oc=+jY0·tan(βℓ) 把 j 写进了电纳本身：电纳是实数，应写 Y_sc=−jY0cot(βℓ)、Y_oc=+jY0tan(βℓ)；等价地 B_sc=−Y0cot(βℓ)、B_oc=+Y0tan(βℓ)")
print()



# ---------------- 判 3：双枝节调谐的可匹配区 / 禁区 ----------------
verdict("判3  双枝节：可匹配区随枝节间距变化（Fat 网格扫 Smith 圆图，并用 Nelder-Mead 独立复核）")

from scipy.optimize import minimize


def yin_double(ZL, theta, B1, B2):
    """两并联枝节、间距 θ（电长度）：枝节 1 距负载 θ，枝节 2 在输入面"""
    Ya = yin_at(ZL, theta / BETA)
    Yb = Ya + 1j * B1
    Zb = 1.0 / Yb
    Zc = zin_from_load(Zb, theta, Z0)
    return 1.0 / Zc + 1j * B2


def double_stub_max_re(ZL_arr, theta, nb=1201):
    """解析判据用：返回每个负载在枝节 1 处的归一化电导 g 及 max_B1 Re(Y_c)/Y0"""
    Ya = np.array([yin_at(z, theta / BETA) for z in ZL_arr])
    g = Ya.real / Y0
    Bgrid = np.linspace(-30.0 * Y0, 30.0 * Y0, nb)
    maxRe = np.zeros(ZL_arr.size)
    for B1 in Bgrid:
        Yb = Ya + 1j * B1
        Zb = 1.0 / Yb
        t = math.tan(theta)
        Zc = Z0 * (Zb + 1j * Z0 * t) / (Z0 + 1j * Zb * t)
        maxRe = np.maximum(maxRe, (1.0 / Zc).real / Y0)
    return g, maxRe


def best_double_stub(ZL, theta):
    def cost(x):
        Yin = yin_double(ZL, theta, x[0], x[1])
        return abs((Y0 - Yin) / (Y0 + Yin))

    best = None
    for seed in [(0.0, 0.0), (5 * Y0, 5 * Y0), (-5 * Y0, 5 * Y0), (20 * Y0, -20 * Y0)]:
        r = minimize(cost, seed, method="Nelder-Mead",
                     options={"xatol": 1e-12, "fatol": 1e-16, "maxiter": 8000,
                              "maxfev": 8000})
        if best is None or r.fun < best:
            best = r.fun
    return best


def smith_grid(nr=25, nphi=72):
    rs = np.linspace(0.0, 0.97, nr)
    ps = np.linspace(0.0, 2 * math.pi, nphi, endpoint=False)
    R, P = np.meshgrid(rs, ps)
    G = R * np.exp(1j * P)
    ZL = Z0 * (1 + G) / (1 - G)
    return G.ravel(), ZL.ravel()


Ggrid, Zgrid = smith_grid()
fracs = {}
for tag, dlam in (("λ/8", 0.125), ("λ/4", 0.25), ("3λ/8", 0.375)):
    theta = 2 * math.pi * dlam
    g, maxRe = double_stub_max_re(Zgrid, theta)
    num = maxRe >= 1.0 - 1e-12
    ana = g <= 1.0 + 1.0 / math.tan(theta) ** 2 + 1e-12
    mism = int((num != ana).sum())
    frac = float(num.mean())
    fracs[tag] = frac
    print(f"  间距 d={tag}（θ={math.degrees(theta):.0f}°）：可匹配点 {num.sum()}/{num.size} = {frac*100:.1f}%"
          f"   解析判据 g≤1+cot²θ 与数值判据不一致点数 = {mism}")
    ok(mism <= 0.01 * num.size, f"d={tag}：解析判据与数值扫图不一致点 {mism}/{num.size} ≤ 1%")
    print(f"      解析门槛 1+cot²θ = {1.0 + 1.0/math.tan(theta)**2:.3f}（枝节 1 处归一化电导上限）")

# 禁区的解析几何（本轮自推）：枝节 1 平面内禁区是以 Γ 圆心 −(1+cot²θ)/(2+cot²θ)、
# 半径 1/(2+cot²θ) 的圆；换算回负载平面即圆心逆旋 2θ
for tag, dlam in (("λ/8", 0.125), ("λ/4", 0.25), ("3λ/8", 0.375)):
    th = 2 * math.pi * dlam
    c = 1.0 / math.tan(th) ** 2
    u0 = -(1.0 + c) / (2.0 + c)
    rad = 1.0 / (2.0 + c)
    errs = []
    for phi in np.linspace(0.0, 2 * math.pi, 17, endpoint=False):
        G1b = u0 + rad * complex(math.cos(phi), math.sin(phi))
        gb = ((1.0 - G1b) / (1.0 + G1b)).real
        errs.append(abs(gb - (1.0 + c)))
    area_pct = (rad ** 2) * 100.0
    zc_load = u0 * complex(math.cos(2 * th), math.sin(2 * th))
    print(f"  禁区解析几何 {tag}：圆心(枝节1面) ReΓ1={u0:.4f} 半径={rad:.4f}"
          f" → 面积占比 {area_pct:.1f}% 不可匹配；负载平面圆心={zc_load.real:+.4f}{zc_load.imag:+.4f}j")
    ok(max(errs) < 1e-12, f"{tag}：圆上 17 点 g 与门槛 1+cot²θ={1+c:.4f} 一致（最大差 {max(errs):.2e}）")

ok(fracs["λ/4"] < fracs["λ/8"], f"λ/4 间距的可匹配区小于 λ/8：{fracs['λ/4']*100:.1f}% < {fracs['λ/8']*100:.1f}%")
ok(abs(fracs["3λ/8"] - fracs["λ/8"]) < 0.02,
   f"λ/8 与 3λ/8 可匹配区相同（tanθ=±1 给同一门槛 g≤2）：{fracs['λ/8']*100:.1f}% vs {fracs['3λ/8']*100:.1f}%")

# 独立复核：100 Ω 负载在两个间距下的最优匹配残差
for dlam, tag in ((0.125, "λ/8"), (0.25, "λ/4")):
    best = best_double_stub(complex(100.0, 0.0), 2 * math.pi * dlam)
    print(f"  Z_L=100Ω、d={tag}：Nelder-Mead 最优 |Γ_in| = {best:.3e}")
    if tag == "λ/4":
        ok(best > 0.1, f"Z_L=100Ω、d=λ/4：最优 |Γ_in|={best:.3e} > 0.1（确在禁区内）")
    else:
        ok(best < 1e-6, f"Z_L=100Ω、d=λ/8：最优 |Γ_in|={best:.3e} < 1e-6（可匹配）")

print(f"  实测汇总：λ/8 {fracs['λ/8']*100:.1f}%／λ/4 {fracs['λ/4']*100:.1f}%／3λ/8 {fracs['3λ/8']*100:.1f}%")

erratum(f"勘④ §5.3 「更大的枝节间距可缩小禁区」方向反了：实测（1800 个 Γ 面负载点）λ/8 与 3λ/8 可匹配 {fracs['λ/8']*100:.1f}%、λ/4 仅 {fracs['λ/4']*100:.1f}%；解析门槛 g≤1+cot²θ 在 λ/4（cot=0）最严（≤1），λ/8 与 3λ/8（cot²=1）放宽到 ≤2")
erratum(f"勘⑤ §5.3 「两枝节通常相隔 λ/8 或 λ/4」把 λ/4 当成常规选择之一，但 λ/4 恰是本节三点中禁区最大者（可匹配区 {fracs['λ/4']*100:.1f}% vs {fracs['λ/8']*100:.1f}%）")
print()

# ---------------- 判 4：λ/4 变换器 ----------------
verdict("判4  λ/4 变换器：Z1=√(Z0·R_L) 在 f0 处精确匹配；|Γ(θ)| 有闭式，VSWR≤2 带宽由 tan²θ*=2r−5+2/r 定")


def gamma_qw(r, theta):
    """单节 λ/4 变换器的 |Γ| 闭式（r = R_L/Z0，θ = βl，Z1=Z0√r）"""
    t = math.tan(theta)
    return abs(r - 1.0) / math.sqrt((r + 1.0) ** 2 + 4.0 * r * t * t)


# (1) 闭式 vs 由电路直解逐点算出的 |Γ|
maxdiff = 0.0
for r in (0.1, 0.25, 2.0, 4.0, 10.0):
    Z1 = Z0 * math.sqrt(r)
    for th in np.linspace(0.01, math.pi / 2 - 0.01, 400):
        zin = zin_from_load(complex(r * Z0, 0.0), th, Z1)
        maxdiff = max(maxdiff, abs(abs(s11_from_zin(zin)) - gamma_qw(r, th)))
ok(maxdiff < 1e-12, f"|Γ(θ)| 闭式与电路直解逐点相差 < 1e-12（实测最大 {maxdiff:.2e}，5 个 r × 400 点）")

# (2) f0 处精确匹配
for r in (2.0, 4.0, 10.0):
    Z1 = Z0 * math.sqrt(r)
    zin = zin_from_load(complex(r * Z0, 0.0), math.pi / 2, Z1)
    g = abs(s11_from_zin(zin))
    print(f"  r=R_L/Z0={r:.1f}：Z1=√(Z0R_L)={Z1:.3f}Ω  θ=90°时 |Γ|={g:.2e}  VSWR={vswr(g):.6f}")
    ok(g < 1e-12, f"r={r:.1f}：λ/4 处 |Γ|={g:.2e} < 1e-12（Z1=√(Z0R_L) 闭式成立）")

# (3) VSWR≤2 带宽：|Γ|=1/3 给出 tan²θ* = 2r − 5 + 2/r
bws = {}
for r in (2.0, 4.0, 10.0):
    t2 = 2.0 * r - 5.0 + 2.0 / r
    if t2 <= 0:
        bw_cf = 2.0  # θ*→0：VSWR 在 θ=0 处恰好压线，带宽已被全带边界封顶
        th_star = 0.0
    else:
        th_star = math.atan(math.sqrt(t2))
        bw_cf = 2.0 - 2.0 * th_star / (math.pi / 2)
    # 数值复核：在 f/f0∈(0,2) 上扫 VSWR，取 ≤2 的连续区间宽度
    ff = np.linspace(1e-6, 2.0 - 1e-6, 400001)
    th = ff * (math.pi / 2)
    Z1 = Z0 * math.sqrt(r)
    vs = np.array([vswr_from_zin(zin_from_load(complex(r * Z0, 0.0), t, Z1)) for t in th[::50]])
    mask = vs <= 2.0 + 1e-12
    # 用区间端点 f 值：最低/最高满足 VSWR<=2 的抽样频率
    f_lo = th[::50][mask].min() / (math.pi / 2)
    f_hi = th[::50][mask].max() / (math.pi / 2)
    bw_num = f_hi - f_lo
    bws[r] = bw_cf
    zline = Z0 * math.sqrt(r)
    vs0 = vswr_from_zin(zin_from_load(complex(r * Z0, 0.0), 1e-9, zline))
    print(f"  r={r:.1f}：tan²θ* = 2r−5+2/r = {t2:.3f} → θ*={math.degrees(th_star):.1f}°"
          f"  闭式带宽 {bw_cf*100:.2f}%  数值带宽 {bw_num*100:.2f}%  θ→0 时 VSWR={vs0:.3f}")
    ok(abs(bw_num - bw_cf) < 0.01, f"r={r:.1f}：VSWR≤2 带宽 闭式 {bw_cf*100:.2f}% 与数值 {bw_num*100:.2f}% 相差 < 1%")
    ok(abs(vs0 - r) < 1e-6, f"r={r:.1f}：θ→0（f→0）时 VSWR={vs0:.6f} 恰等于 r（低频退化为直接接负载）")

ok(bws[2.0] > bws[4.0] > bws[10.0],
   f"带宽随 r→1 单调增加：r=2 {bws[2.0]*100:.2f}% > r=4 {bws[4.0]*100:.2f}% > r=10 {bws[10.0]*100:.2f}%（与底本「趋近 1 而增加」一致）")
Z15 = Z0 * math.sqrt(1.5)
maxv = max(vswr_from_zin(zin_from_load(complex(1.5 * Z0, 0.0), th_, Z15))
           for th_ in np.linspace(1e-9, math.pi / 2 - 1e-9, 4000))
print(f"  r=1.5：全带最大 VSWR = {maxv:.3f}")
ok(maxv < 2.0, f"r=1.5：全带最大 VSWR={maxv:.3f} < 2——1<r<2 时 VSWR≤2 判据给不出频带边界")
print()

# ---------------- 判 5：渐变线（指数锥） ----------------
verdict("判5  指数渐变线：Γ=(aL/2)·sinc(βL)·e^{−jβL}，βL=nπ 处零陷，长度越长峰值越低")


def taper_exact(L, RL, beta):
    aL = math.log(RL / Z0)
    x = beta * L
    return (aL / 2.0) * np.sinc(x / math.pi) * np.exp(-1j * x)


def taper_numeric(L, RL, beta, n=200001):
    """按底本公式：Γ≈½∫₀ᴸ (d lnZ/dz) e^{−j2βz} dz，Z=Z0 e^{az}"""
    z = np.linspace(0.0, L, n)
    a = math.log(RL / Z0) / L
    integ = 0.5 * a * np.exp(-2j * beta * z)
    return np.trapezoid(integ, z)


DMAX = 0.0
for Llam, tag in ((0.25, "λ/4"), (0.373, "0.373λ"), (0.5, "λ/2"), (1.0, "λ")):
    L = Llam * LAM0
    ex = taper_exact(L, 4.0 * Z0, BETA)
    num = taper_numeric(L, 4.0 * Z0, BETA)
    d = abs(ex - num)
    DMAX = max(DMAX, d)
    print(f"  L={tag:<6s} βL={BETA*L/math.pi:.3f}π：Γ_exact={abs(ex):.6e}  Γ_数值积分={abs(num):.6e}  差 {d:.2e}")
    ok(d < 1e-9, f"L={tag}：闭式 (aL/2)sinc(βL)e^{{−jβL}} 与公式数值积分相差 {d:.2e} < 1e-9")

# βL=nπ 处零陷
for n in (1, 2, 3):
    L = n * 0.5 * LAM0
    ex = taper_exact(L, 4.0 * Z0, BETA)
    print(f"  βL={n}π（L={n}·λ/2）：|Γ| = {abs(ex):.2e}")
    ok(abs(ex) < 1e-12, f"βL={n}π：|Γ|={abs(ex):.2e} < 1e-12（零陷位置正确）")

# 峰值随长度下降（在同一频带上取最大）
for Llam in (0.25, 0.5, 1.0):
    L = Llam * LAM0
    ff = np.linspace(1.0, 2.0, 2001)
    peaks = [abs(taper_exact(L, 4.0 * Z0, BETA * (math.pi / 2) * f)) for f in ff]
    print(f"  L={Llam}λ：f/f0∈[1,2] 内最大 |Γ| = {max(peaks):.4f}")
ok(abs(taper_exact(0.25 * LAM0, 4.0 * Z0, BETA * math.pi / 2)) -
   (math.log(4.0) / 2.0) * (2.0 / math.pi) < 1e-12,
   "L=λ/4、r=4：f0 处 |Γ|=(ln4/2)·(2/π)=0.4413，非零（单节锥在 f0 并不匹配，与 λ/4 变换器不同）")
print()

# =====================================================================
# 配图（SVG 文本 + PNG；仅供注释，不参与断言计数）
# =====================================================================
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['svg.hashsalt'] = 'em-pozar-ch05'
TAG = 'EM R28 / Pozar ch5'
FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')

# ---- 图1：L 型匹配 —— 底本闭式 X 偏大，导致 f0 处仍失配 ----
rr = np.linspace(1.02, 6.0, 400)
Q_r = np.sqrt(rr - 1.0)
X_base_n = rr / Q_r          # 底本 X/Z0 = (R/Q)/Z0，R>Z0 分支
X_fix_n = Q_r                # 正解 X/Z0 = Q Z0/Z0
vswr_b = []
for r_ in rr:
    ZL_ = complex(r_ * Z0, 0.0)
    zb = apply_lsection(ZL_, 'shunt_first', math.sqrt(r_ - 1.0) / (r_ * Z0), r_ * Z0 / math.sqrt(r_ - 1.0))
    vswr_b.append(vswr(s11_from_zin(zb)))
vswr_b = np.array(vswr_b)

fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
ax = axes[0]
ax.plot(rr, X_base_n, lw=1.8, color='tab:red', label='底本 $X/Z_0=(R_L/Q)/Z_0=r/Q$')
ax.plot(rr, X_fix_n, lw=1.8, color='tab:blue', label='正解 $X/Z_0=Q=\\sqrt{r-1}$')
ax.plot([2.0, 4.0], [2.0, 4.0 / math.sqrt(3.0)], 'o', ms=5, color='tab:red')
ax.plot([2.0, 4.0], [1.0, math.sqrt(3.0)], 'o', ms=5, color='tab:blue')
ax.annotate('r=2：底本 2.0 vs 正解 1.0\n（差 1+1/Q²=2 倍）', xy=(2.0, 2.0), xytext=(2.6, 2.55), fontsize=8,
            arrowprops=dict(arrowstyle='->', color='0.3', lw=0.8))
ax.set_xlabel('$r=R_L/Z_0$（R$_L$>Z$_0$ 分支）')
ax.set_ylabel('串联电抗归一值 $X/Z_0$')
ax.set_xlim(1.0, 6.2)
ax.legend(fontsize=7, loc='upper left')
ax.set_title('底本 X 恒偏大 $(1+1/Q^2)$ 倍', fontsize=9)

ax = axes[1]
ax.plot(rr, vswr_b, lw=1.8, color='tab:red', label='按底本 X 装出的网络，f$_0$ 处 VSWR')
ax.axhline(1.5, color='0.6', ls='--', lw=0.9)
ax.axhline(1.0, color='tab:blue', ls=':', lw=1.0)
ax.annotate('r=2 → VSWR=2.618', xy=(2.0, 2.618), xytext=(2.6, 2.75), fontsize=8,
            arrowprops=dict(arrowstyle='->', color='0.3', lw=0.8))
ax.annotate('r=4 → 1.768', xy=(4.0, 1.768), xytext=(4.3, 1.95), fontsize=8,
            arrowprops=dict(arrowstyle='->', color='0.3', lw=0.8))
ax.set_xlabel('$r=R_L/Z_0$')
ax.set_ylabel('VSWR @ $f_0$')
ax.set_xlim(1.0, 6.2)
ax.set_ylim(0.98, 3.0)
ax.legend(fontsize=7, loc='upper right')
ax.set_title('底本解不匹配（正解 VSWR≡1）', fontsize=9)
fig.suptitle(f'{TAG}｜L 型匹配：闭式解的 X 与实测 VSWR', fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_lsection.svg'), metadata={'Date': None})
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_lsection.png'), dpi=130)
plt.close(fig)

# ---- 图2：双枝节禁区随间距变化（Γ 平面，λ/8 / λ/4 / 3λ/8）----
nG = 321
gx = np.linspace(-1.0, 1.0, nG)
GX, GY = np.meshgrid(gx, gx)
GAM = GX + 1j * GY
inside = np.abs(GAM) <= 0.95

fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.0))
for ax, dlam, tag, frac in ((axes[0], 0.125, 'λ/8', fracs['λ/8']),
                            (axes[1], 0.25, 'λ/4', fracs['λ/4']),
                            (axes[2], 0.375, '3λ/8', fracs['3λ/8'])):
    th = 2.0 * math.pi * dlam
    G1 = GAM * np.exp(-2j * th)
    Y1 = (1.0 - G1) / (1.0 + G1)
    g1 = Y1.real
    thr = 1.0 + 1.0 / math.tan(th) ** 2
    forb = (g1 > thr) & inside
    th_c = np.linspace(0, 2 * math.pi, 200)
    ax.plot(np.cos(th_c), np.sin(th_c), color='0.6', lw=0.9)
    ax.contour(GX, GY, np.where(inside, g1, np.nan), levels=[thr], colors=['tab:red'], linewidths=1.4)
    im = ax.imshow(np.where(forb, 1.0, np.nan), extent=(-1, 1, -1, 1), origin='lower',
                   cmap='Reds', vmin=0, vmax=1, alpha=0.45)
    ax.plot(1.0, 0.0, 'o', ms=4, color='tab:blue')
    ax.annotate('$Z_L=Z_0$', xy=(1.0, 0.0), xytext=(0.55, -0.38), fontsize=7,
                arrowprops=dict(arrowstyle='->', color='tab:blue', lw=0.7))
    ax.set_xlim(-1.06, 1.06)
    ax.set_ylim(-1.06, 1.06)
    ax.set_aspect('equal')
    ax.set_xlabel('$\\mathrm{Re}\\,\\Gamma_L$')
    ax.set_ylabel('$\\mathrm{Im}\\,\\Gamma_L$')
    ax.set_title(f'd={tag}：禁区（红）门槛 g≤{thr:.2f}｜可匹配 {frac*100:.1f}%', fontsize=9)
fig.suptitle(f'{TAG}｜双枝节禁区：λ/4 间距禁区最大（与底本「更大间距缩小禁区」相反）', fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_double_stub.svg'), metadata={'Date': None})
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_double_stub.png'), dpi=130)
plt.close(fig)

# ---- 图3：λ/4 变换器带宽 + 指数渐变线零陷 ----
fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.0))
ax = axes[0]
ff = np.linspace(0.2, 2.8, 1200)
for r_, c_, lab in ((2.0, 'tab:green', 'r=2：200%（封顶）'), (4.0, 'tab:orange', 'r=4：62.5%'),
                    (10.0, 'tab:red', 'r=10：32.0%')):
    ax.plot(ff, [gamma_qw(r_, (math.pi / 2) * f) for f in ff], lw=1.7, color=c_, label=lab)
ax.axhline(1.0 / 3.0, color='0.4', ls='--', lw=1.0)
ax.text(2.55, 0.355, 'VSWR=2 门限 |Γ|=1/3', fontsize=7, color='0.35', ha='right')
ax.set_xlabel('f / f$_0$')
ax.set_ylabel('|Γ|')
ax.set_ylim(0, 0.85)
ax.legend(fontsize=7, loc='center right', framealpha=0.9)
ax.set_title('λ/4 变换器：r 越大带宽越窄', fontsize=9)

ax = axes[1]
ff2 = np.linspace(0.4, 2.6, 1200)
aL = math.log(4.0)
for Llam, c_, lab in ((0.25, 'tab:purple', 'L=λ/4'), (0.5, 'tab:blue', 'L=λ/2'), (1.0, 'tab:green', 'L=λ')):
    x = math.pi * Llam * 2.0 * ff2  # βL = (2π/λ0)L · f/f0
    ax.plot(ff2, np.abs((aL / 2.0) * np.array([math.sin(v) / v if v else 1.0 for v in x])),
            lw=1.7, color=c_, label=lab)
    for k in range(1, 8):
        f0n = k / (2.0 * Llam)
        if 0.4 <= f0n <= 2.6:
            ax.plot([f0n], [0.0], 'v', ms=4, color=c_)
ax.set_xlabel('f / f$_0$')
ax.set_ylabel('|Γ|（指数锥，r=4）')
ax.set_ylim(0, 0.5)
ax.legend(fontsize=7, loc='upper right')
ax.set_title('指数锥：βL=nπ 零陷，越长峰值越低', fontsize=9)
fig.suptitle(f'{TAG}｜λ/4 变换器带宽 vs 指数渐变线零陷', fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_transformer.svg'), metadata={'Date': None})
fig.savefig(os.path.join(FIGDIR, 'em_pozar_ch05_transformer.png'), dpi=130)
plt.close(fig)
print('[figures] 3 张已写出到 figures/')

# ---------------- 汇总 ----------------
print("=" * 70)
npass = sum(1 for c, _ in ASSERTS if c)
print(f"断言总数 = {len(ASSERTS)}；通过 {npass}；失败 {len(ASSERTS) - npass}")
print(f"判决 {len(VERDICTS)} 组；勘误 {len(ERRATA)} 处（累计 79 + {len(ERRATA)} = {79 + len(ERRATA)}）")
for k, t in enumerate(VERDICTS):
    print(f"  分段 {t.split('  ')[0]}：{SEC[k]} 条断言")
for i, e in enumerate(ERRATA, 1):
    print(f"  {e}")
if npass != len(ASSERTS):
    raise SystemExit(1)

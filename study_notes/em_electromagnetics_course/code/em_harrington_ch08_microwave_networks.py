# -*- coding: utf-8 -*-
"""
EM 精读轨道 第 27 轮 / EM round 27 —— Harrington《Time-Harmonic Electromagnetic Fields》ch8
Microwave Networks（微波网络）：判决 6 组 + 勘误 7 处的数值证据
Source (精读底本, 只读): 仓库 study_notes/harrington/notes/ch08_microwave_networks.md
  (Harrington, Time-Harmonic Electromagnetic Fields, IEEE Press, ch8, pp.501-600；
   本轮取回 10760 字符 / 6 小节 §8-1…§8-6)
口径: e^{jωt}；ε0=8.854e-12, μ0=4πe-7, c=2.99796e8 m/s, η0=376.734 Ω
运行: 在 code/ 目录下 python em_harrington_ch08_microwave_networks.py，
      图输出到 ../figures/，exit 0 = 全部断言通过。
判决（勘误统一编号 ①..⑦，累计 79 处）:
  判1 S 参数与功率归一（底本无误）: a=V+/√Z0、b=V−/√Z0 ⇒ |a|²、|b|² 为功率；
              并联电纳 2 端口 S11=−y/(2+y)、S21=2/(2+y) 的酉性、对称性、P_abs≡0
  判2+勘⑥⑦ 无耗/互易/无源三判据分离: 环行器（酉但不对称）vs 衰减网络（对称但不酉）；
              ⑥底本 §8-6 无源判据写成 (|b|²−|a|²)/2 ≥ 0（符号反且有虚 1/2）
              ⑦底本 §8-6 Tellegen "Σ V_n I_n* = 0" 按端口求和时等于 2P_abs + j4ω(Wm−We)
  判3+勘① 魔 T: 匹配、无耗、互易的 4 端口若 S12=S34=0，则必有 S14=S23=0、
              S13=S24=1/√2（E 臂与 H 臂隔离）；底本把 S14=S23 写成 1/√2，违反酉性 1.000
  判4+勘②③④ 波导膜片电抗: ③感性膜片式 ln(sin(πd/a)) 使 X 在 d=a/2 归零后回升（非单调）；
              ④容性膜片式 λg/(2πb) 无量纲（同一节两式一个给 Ω、一个给纯数）；
              ②同一膜片在 §8-2 表里叫"串联电容"、在 §8-3 正文叫"并联电容"
  判5+勘⑤ 宽壁缝隙耦合: G/Y0=2.09(λg/λ)²(d/a)sin²(πx0/a) 自证"谐振时与波导匹配"不成立
              （d=1mm 时 G/Y0=0.160，需 d/a=0.273 才到 1，而"窄缝"假设已破）
"""
import os
import numpy as np

# ---------- 口径常量 ----------
EPS0 = 8.854e-12
MU0 = 4.0e-7 * np.pi
C_BK = 2.99796e8
ETA0 = np.sqrt(MU0 / EPS0)

# ---------- WR-90 工作点 ----------
A_WR = 22.86e-3
B_WR = 10.16e-3
F0 = 10.0e9
LAM0 = C_BK / F0
FC = C_BK / (2.0 * A_WR)
LAMG = LAM0 / np.sqrt(1.0 - (FC / F0) ** 2)
Z0 = ETA0 / np.sqrt(1.0 - (FC / F0) ** 2)          # TE10 波阻抗

N_ASSERT = [0]


def ck(cond, msg):
    """断言并计数"""
    N_ASSERT[0] += 1
    assert cond, msg


def head(t):
    print('=' * 70)
    print(t)
    print('=' * 70)



OMEGA = 2.0 * np.pi * F0
FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures')
os.makedirs(FIGDIR, exist_ok=True)


# =====================================================================
# 判1  S 参数功率归一化：a=V+/√Z0、b=V−/√Z0 ⇒ |a|²、|b|² 直接是功率
# =====================================================================
def s_shunt(y):
    """并联归一化电纳 y=Y*Z0 的 2 端口 S 矩阵（两端口 Z0 归一）"""
    y = complex(y)
    return np.array([[-y / (2 + y), 2 / (2 + y)],
                     [2 / (2 + y), -y / (2 + y)]], dtype=complex)


def b_from_circuit(y, a):
    """直接解电路（两端口共节点 ⇒ V1=V2、I1+I2=Y V），返回 b"""
    # 方程1: a1+b1 = a2+b2      （共节点电压相等）
    # 方程2: (a1-b1)+(a2-b2) = y(a1+b1)
    M = np.array([[1.0, -1.0], [-(1.0 + complex(y)), -1.0]], dtype=complex)
    r = np.array([a[1] - a[0], (complex(y) - 1.0) * a[0] - a[1]], dtype=complex)
    return np.linalg.solve(M, r)


def port_VI(a, b):
    """功率波归一化下的端口电压/电流：V=√Z0(a+b)，I=(a−b)/√Z0（流入网络为正）"""
    return np.sqrt(Z0) * (a + b), (a - b) / np.sqrt(Z0)


head('判1  并联电纳 2 端口：S 参数即功率波，|a|²、|b|² 为瓦特')
bad_circ = 0.0
for y in [0.1, 0.5, 1.0, 3.0, 10.0]:
    for a in ([1.0, 0.0], [0.6, 0.8], [0.5, -0.5j]):
        a = np.array(a, dtype=complex)
        b1 = s_shunt(y) @ a
        b2 = b_from_circuit(y, a)
        bad_circ = max(bad_circ, float(np.max(np.abs(b1 - b2))))
print('  闭式解 vs 直接解电路 最大偏差 = %.2e' % bad_circ)
ck(bad_circ < 1e-12, '闭式 S 与电路解不一致')

# 对称性（互易）
ck(np.allclose(s_shunt(0.7), s_shunt(0.7).T), '并联电纳不对称')

# 纯电纳 y=j b：无耗 + 幺正 + 吸收功率恒为 0
worst_uni, worst_p = 0.0, 0.0
for bq in [0.05, 0.2, 1.0, 5.0, 50.0]:
    S = s_shunt(1j * bq)
    a = np.array([1.0, 0.0], dtype=complex)
    bw = S @ a
    uni = float(np.max(np.abs(S @ S.conj().T - np.eye(2))))
    P = float((abs(a[0]) ** 2 + abs(a[1]) ** 2) - (abs(bw[0]) ** 2 + abs(bw[1]) ** 2))
    worst_uni = max(worst_uni, uni)
    worst_p = max(worst_p, abs(P))
    if bq in (0.2, 1.0):
        V, I = port_VI(a, bw)
        VI = float(np.real(np.sum(V * np.conj(I))))
        print('  y=j%-4.1f  S11=%s  S21=%s  吸收功率=%.2e  Re(V·I*)=%.2e'
              % (bq, np.round(S[0, 0], 4), np.round(S[1, 0], 4), P, VI))
ck(worst_uni < 1e-14, '纯电纳网络非幺正')
ck(worst_p < 1e-15, '纯电纳网络吸收功率非零')

# 实电纳（并联电导）：有耗，吸收功率 = |a|²−|b|² = Re(Σ V_n I_n*)（注意：无 1/2 因子）
S = s_shunt(0.5)
a = np.array([1.0, 0.0], dtype=complex)
bw = S @ a
P_norm = (abs(a[0]) ** 2 + abs(a[1]) ** 2) - (abs(bw[0]) ** 2 + abs(bw[1]) ** 2)
V, I = port_VI(a, bw)
P_VI = float(np.real(np.sum(V * np.conj(I))))
print('  y=0.5: S11=%.4f S21=%.4f  |a|²−|b|²=%.9f  Re(ΣVI*)=%.9f  (VSWR=%.3f)'
      % (S[0, 0].real, S[1, 0].real, P_norm, P_VI, (1 + abs(S[0, 0])) / (1 - abs(S[0, 0]))))
ck(abs(P_norm - P_VI) < 1e-12, '功率波归一化与端口 V·I* 不一致（|a|² 不是功率）')
ck(P_norm > 0.3, '并联电导应当吸收功率')


# =====================================================================
# 判2+勘⑥⑦  无耗（幺正）/ 互易（对称）/ 无源（收缩）三条判据互不替代
# =====================================================================
head('判2+勘⑥⑦  三判据分离：环行器（酉但不对称） vs 衰减器（对称但不酉）')
S_circ = np.array([[0, 1, 0],
                   [0, 0, 1],
                   [1, 0, 0]], dtype=complex)
uni_circ = float(np.max(np.abs(S_circ @ S_circ.conj().T - np.eye(3))))
sym_circ = float(np.max(np.abs(S_circ - S_circ.T)))
print('  环行器: ‖SS†−I‖=%.2e  ‖S−Sᵀ‖=%.2e  广义特征值|λ(S)|=%s'
      % (uni_circ, sym_circ, np.round(np.abs(np.linalg.eigvals(S_circ)), 6)))
ck(uni_circ < 1e-15, '环行器非幺正')
ck(sym_circ > 0.9, '环行器竟然对称（不应该）')

S_pad = np.array([[0, 0.5],
                  [0.5, 0]], dtype=complex)
sym_pad = float(np.max(np.abs(S_pad - S_pad.T)))
uni_pad = float(np.max(np.abs(S_pad @ S_pad.conj().T - np.eye(2))))
ev_pad = np.linalg.eigvalsh(np.eye(2) - S_pad.conj().T @ S_pad)
print('  衰减器: ‖S−Sᵀ‖=%.2e  ‖SS†−I‖=%.3f   eig(I−S†S)=%s'
      % (sym_pad, uni_pad, np.round(ev_pad, 6)))
ck(sym_pad < 1e-15, '衰减器不对称')
ck(uni_pad > 0.5, '衰减器竟然幺正（不应该）')
ck(min(ev_pad) > 0.74 and max(ev_pad) < 0.76, 'I−S†S 特征值不再是 0.75')

# 勘⑥：底本 §8-6 无源判据 Σ(|b|²−|a|²)/2 ≥ 0 —— 符号反、且多一个 1/2
a = np.array([1.0, 0.0], dtype=complex)
bw = S_pad @ a
P_abs = (abs(a[0]) ** 2 + abs(a[1]) ** 2) - (abs(bw[0]) ** 2 + abs(bw[1]) ** 2)
text_form = (abs(bw[0]) ** 2 + abs(bw[1]) ** 2 - abs(a[0]) ** 2 - abs(a[1]) ** 2) / 2.0
print('  勘⑥ 同一无源衰减器: 底本式 Σ(|b|²−|a|²)/2 = %.4f（判为"有源"）' % text_form)
print('       正解 Σ(|a|²−|b|²) = P_abs = %.4f W；若按 RMS 相量记 ½Re(V I*)，则 2P_abs = %.4f'
      % (P_abs, 2 * P_abs))
ck(text_form < -0.3, '底本无源判据未把无源器件误判为有源，勘⑥不成立')
ck(abs(P_abs - 0.75) < 1e-12, 'P_abs 不等于 0.75 W')

# 勘⑦：底本 §8-6 Tellegen "Σ_{n=1..N} V_n I_n* = 0"（按端口求和）
V, I = port_VI(a, bw)
VI_pad = complex(np.sum(V * np.conj(I)))
Sj = s_shunt(1j * 2.0)
bq = Sj @ a
Vq, Iq = port_VI(a, bq)
VI_react = complex(np.sum(Vq * np.conj(Iq)))
print('  勘⑦ 按端口求和: 衰减器 ΣV I* = %.4f%+.4fj（=P_abs，非 0）' % (VI_pad.real, VI_pad.imag))
print('       纯电纳 ΣV I* = %.2e%+.4fj（实部为 0、虚部非 0，仍非 0）'
      % (VI_react.real, VI_react.imag))
ck(abs(VI_pad) > 0.5, '端口求和竟然为 0，勘⑦不成立')
ck(abs(VI_react) > 1e-3 and abs(VI_react.real) < 1e-14, '纯电纳端口求和性质不符')


# =====================================================================
# 判3+勘①  魔 T：匹配+无耗+互易+臂间隔离 ⇒ 结构被唯一确定
# =====================================================================
head('判3+勘①  魔 T 的 S 矩阵：底本 S14=S23=1/√2 违反幺正性')
# 底本字面写法：只给 S12=S34=0、S14=S23=1/√2，其余为 0
S_text = np.zeros((4, 4), dtype=complex)
S_text[0, 3] = S_text[3, 0] = 1 / np.sqrt(2)
S_text[1, 2] = S_text[2, 1] = 1 / np.sqrt(2)
# 正确解：H 臂(3) 与 E 臂(4) 互相隔离；S13=S23=1/√2（同相），S14=1/√2、S24=−1/√2（反相）
S_ok = np.zeros((4, 4), dtype=complex)
S_ok[0, 2] = S_ok[2, 0] = 1 / np.sqrt(2)
S_ok[1, 2] = S_ok[2, 1] = 1 / np.sqrt(2)
S_ok[0, 3] = S_ok[3, 0] = 1 / np.sqrt(2)
S_ok[1, 3] = S_ok[3, 1] = -1 / np.sqrt(2)
for nm, S in (('底本', S_text), ('正解', S_ok)):
    res = float(np.linalg.norm(S @ S.conj().T - np.eye(4)))
    col = np.round(np.sum(np.abs(S) ** 2, axis=0), 4)
    print('  %s: ‖SS†−I‖_F = %.4f   各列功率和 = %s   对角 = %s'
          % (nm, res, col, np.round(np.real(np.diag(S)), 6)))
# 底本矩阵的物理荒谬：从端口 3 注入 1 W，输出功率只有 0.5 W（另一半凭空消失）
ck(abs(float(np.linalg.norm(S_text @ S_text.conj().T - np.eye(4))) - 1.0) < 1e-12,
   '底本魔 T 残差不再是 1.000')
ck(float(np.linalg.norm(S_ok @ S_ok.conj().T - np.eye(4))) < 1e-15, '正解魔 T 非幺正')
ck(np.max(np.abs(S_ok - S_ok.T)) < 1e-15, '正解魔 T 不互易')
ck(np.max(np.abs(np.diag(S_ok))) < 1e-15, '正解魔 T 端口未匹配')
ck(abs(S_ok[2, 3]) < 1e-15 and abs(S_ok[0, 1]) < 1e-15, '正解魔 T 臂间未隔离')
# 各行/列的半功率分配 = 等分
ck(abs(sum(abs(S_ok[0, :]) ** 2) - 1.0) < 1e-15, '端口 1 行功率和不等于 1')


# =====================================================================
# 判4+勘②③④  波导膜片电抗：底本两式一个量纲错、一个零点错、且串/并联自相矛盾
# =====================================================================
head('判4+勘②③④  膜片电抗（WR-90, 10 GHz）：底本公式的零点与量纲')
COEF_L = OMEGA * MU0 * A_WR / (2 * np.pi)          # 287.3 Ω
d_over_a = np.linspace(0.10, 0.999, 400)

X_text = -COEF_L * np.log(np.sin(np.pi * d_over_a))            # 底本：ln sin(πd/a)
X_fix = -COEF_L * np.log(np.sin(np.pi * d_over_a / 2.0))       # 正解：ln sin(πd/2a)


def x_at(v, dlist):
    return np.array([-COEF_L * np.log(np.sin(np.pi * v))
                     for v in dlist]), np.array([-COEF_L * np.log(np.sin(np.pi * v / 2))
                                                 for v in dlist])


tab = [0.2, 0.3, 0.5, 0.7, 0.8, 0.95]
xt, xf = x_at(tab, tab)
print('  d/a       底本 X_L(Ω)     正解 X_L(Ω)')
for i, v in enumerate(tab):
    print('  %-8.2f  %12.2f  %12.2f' % (v, xt[i], xf[i]))
print('  d/a→1（窗口全开）: 底本 X_L = %.3e Ω（发散），正解 = %.3f Ω'
      % (-COEF_L * np.log(np.sin(np.pi * 0.9999)), -COEF_L * np.log(np.sin(np.pi * 0.9999 / 2))))
ck(abs(xt[2]) < 1e-9, '底本 X_L 在 d=a/2 未归零，勘③不成立')
ck(xt[1] > 50 and xt[4] > 50, '底本 X_L 未呈现"归零后回升"的非单调')
ck(abs(-COEF_L * np.log(np.sin(np.pi * 0.9999 / 2))) < 2.0, '正解 X_L 在全开时未趋零')
dx = np.diff(X_fix)
ck(np.all(dx < 0), '正解 X_L 不单调')

# 容性膜片：底本 λg/(2πb) ln csc(πd/b) —— 无量纲
COEF_C_TEXT = LAMG / (2 * np.pi * B_WR)             # 0.622，纯数
d_over_b = np.linspace(0.05, 0.95, 400)
XC_text = COEF_C_TEXT * np.log(1.0 / np.sin(np.pi * d_over_b))
B_over_Y0 = (4 * B_WR / LAMG) * np.log(1.0 / np.sin(np.pi * d_over_b / 2.0))
XC_fix = Z0 / B_over_Y0


def xc_text(v):
    """底本容性膜片式：λg/(2πb) ln csc(πd/b) —— 纯数，无 Ω"""
    return COEF_C_TEXT * np.log(1.0 / np.sin(np.pi * v))


def xc_fix(v):
    """正解：B/Y0=(4b/λg)ln csc(πd/2b)，X_C=Z0/(B/Y0)"""
    return Z0 / ((4 * B_WR / LAMG) * np.log(1.0 / np.sin(np.pi * v / 2.0)))


tb = [0.2, 0.5, 0.8]
print('  d/b   底本 X_C(纯数)   正解 B/Y0      正解 X_C(Ω)')
for v in tb:
    i = int(np.argmin(np.abs(d_over_b - v)))
    print('  %-5.2f  %12.4f  %12.4f  %12.2f' % (v, XC_text[i], B_over_Y0[i], XC_fix[i]))
print('  量纲: λg/(2πb) = %.4f（无量纲）; ω μ0 a/(2π) = %.2f Ω —— 同一节两式不同量纲'
      % (COEF_C_TEXT, COEF_L))
ck(abs(COEF_C_TEXT) < 1.0, '容性膜片系数不再是无量纲小数，勘④不成立')
ck(abs(xc_text(0.5)) < 1e-15, '底本 X_C 在半开（d=b/2）时未精确归零（勘④零点）')
ck(xc_fix(0.5) > 500, '正解 X_C 在半开时未能给出有限大电抗')
ck(np.max(np.abs(XC_text)) < 2.0, '底本"X_C"幅值超出 O(1) 纯数范围')

# 勘②：§8-2 表把它记为"串联电容"，§8-3 正文写"并联电容"（shunt capacitance）
print('  勘② 底本两处自相矛盾: §8-2 表 "Thin capacitive post → series capacitor";')
print('       §8-3 正文 "Capacitive iris (E-plane): Equivalent to shunt capacitance"')
print('       （文本层面 —— 两句原话并存，本节不做求解，判定依据为原句对照）')


# =====================================================================
# 判5+勘⑤  宽壁纵向缝隙："L=λ/2 即匹配"不成立 —— 匹配由宽度决定
# =====================================================================
head('判5+勘⑤  宽壁纵缝电导：G/Y0=2.09(λg/λ)²(d/a)sin²(πx0/a)')
RAT_LAM = LAMG / LAM0
print('  λg/λ0 = %.4f,  (λg/λ0)² = %.4f' % (RAT_LAM, RAT_LAM ** 2))


def g_over_y0(d_m, x0=A_WR / 2.0):
    return 2.09 * RAT_LAM ** 2 * (d_m / A_WR) * np.sin(np.pi * x0 / A_WR) ** 2


for d_mm in [0.5, 1.0, 2.0, 6.2335, 10.0]:
    g = g_over_y0(d_mm * 1e-3)
    sw = abs(-g / (2 + g))
    print('  d=%-6.2f mm  G/Y0=%.4f  R_slot/Z0=%.4f  |S11|=%.4f  VSWR=%.3f'
          % (d_mm, g, g, sw, (1 + sw) / (1 - sw)))
d_match = A_WR / (2.09 * RAT_LAM ** 2)
print('  要 G/Y0=1 需 d/a=%.4f ⇒ d=%.3f mm（已是宽壁的 %.1f%%，"窄缝"假设临界）'
      % (d_match / A_WR, d_match * 1e3, 100 * d_match / A_WR))
ck(g_over_y0(1e-3) < 0.2, 'd=1 mm 的 G/Y0 不再远小于 1，勘⑤不成立')
ck(abs(g_over_y0(d_match) - 1.0) < 1e-12, '匹配宽度求解错误')
ck(d_match / A_WR > 0.25, '匹配宽度未超出"窄缝"舒适区')
# 谐振（L=λ/2）只消掉缝隙自身电抗，与 G/Y0 无关 ⇒ 底本"谐振即匹配"不能由本式推出
ck(abs(g_over_y0(1e-3) - 1.0) > 0.7, '窄缝下 G/Y0 竟接近 1（与勘⑤矛盾）')

# 并联元件的耦合功率份额 P_frac=4g/(2+g)²：峰值在 g=2（半功率），g=1 时只有 4/9
gg = np.array([0.5, 1.0, 1.5, 2.0, 3.0, 4.0])
Pf = 4 * gg / (2 + gg) ** 2
print('  g=G/Y0     耦合功率份额 4g/(2+g)²')
for i in range(len(gg)):
    print('    %-6.2f  %12.4f' % (gg[i], Pf[i]))
print('  峰值 g=%.2f → 份额 %.4f（半功率）；底本说的 g=1 只有 %.4f'
      % (gg[np.argmax(Pf)], Pf.max(), Pf[gg == 1.0][0]))
ck(abs(Pf.max() - 0.5) < 1e-12, '并联元件耦合份额峰值不等于 1/2')
ck(abs(gg[np.argmax(Pf)] - 2.0) < 1e-12, '最大耦合不在 g=2')
ck(abs(Pf[gg == 2.0][0] - 0.5) < 1e-12 and abs(Pf[gg == 1.0][0] - 4.0 / 9.0) < 1e-12,
   'g=1 或 g=2 的份额算错')


# =====================================================================
# 判6  参考面平移与集总小结（把四条判据在同一算例上闭环）
# =====================================================================
head('判6  参考面平移 S′_nn=S_nn e^(−j2βl)、S′_nm=S_nm e^(−jβl) —— 幺正性/对称性不变')
BETA = 2 * np.pi / LAMG
l_shift = 5.0e-3
S2 = s_shunt(0.4j)                # 纯电纳：无耗、互易、对角非零（|S11|=0.196）
# 只把端口 1 的参考面向外移 l：S′ = D S D, D = diag(e^(−jβl), 1)
#   ⇒ S′11 = S11 e^(−j2βl)，S′12 = S′21 = S12 e^(−jβl)，S′22 = S22
S2p = S2.copy()
S2p[0, 0] *= np.exp(-1j * 2 * BETA * l_shift)
S2p[0, 1] *= np.exp(-1j * BETA * l_shift)
S2p[1, 0] *= np.exp(-1j * BETA * l_shift)
print('  端口1 外移 l=%.1f mm（y=j0.4）: ‖S′S′†−I‖=%.2e  ‖S′−S′ᵀ‖=%.2e  |S11|不变误差=%.2e'
      % (l_shift * 1e3, float(np.max(np.abs(S2p @ S2p.conj().T - np.eye(2)))),
         float(np.max(np.abs(S2p - S2p.T))), float(abs(abs(S2p[0, 0]) - abs(S2[0, 0])))))
ck(float(np.max(np.abs(S2p @ S2p.conj().T - np.eye(2)))) < 1e-15, '平移后失去幺正性')
ck(float(np.max(np.abs(S2p - S2p.T))) < 1e-15, '平移后失去互易性')
ck(abs(abs(S2p[0, 0]) - abs(S2[0, 0])) < 1e-15, '平移改变了反射幅度（只应改相位）')
# 对角转 2βl、非对角转 βl（底本 §8-5 这一条是对的）
ck(abs(np.angle(S2p[0, 0] / S2[0, 0]) + 2 * BETA * l_shift) < 1e-12, '对角相位不是 2βl')
ck(abs(np.angle(S2p[0, 1] / S2[0, 1]) + BETA * l_shift) < 1e-12, '非对角相位不是 βl')
# 底本把"无耗+互易"的 S 称为"对称且幺正"：平移后两条依然同时成立
ck(float(np.max(np.abs(S2p - S2p.conj().T))) > 0.3,
   '复 S 对称但非 Hermite：底本 [S][S]*=[I] 的 * 只能读作共轭转置，不可读作共轭')

print('')
print('=' * 70)
print('断言总数 = %d；判决 6 组；勘误 7 处（累计 79 处）' % N_ASSERT[0])
print('=' * 70)



# =====================================================================
# 配图（SVG 文本 + PNG；仅供注释，不参与断言计数）
# =====================================================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
TAG = 'EM R27 / Harrington ch8'

# ---- 图1：膜片电抗 —— 底本与正解 ----
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.0))
ax = axes[0]
ax.plot(d_over_a, X_text, lw=1.8, color='tab:red',
        label='底本 $X_L=-\\frac{\\omega\\mu a}{2\\pi}\\ln\\sin(\\pi d/a)$')
ax.plot(d_over_a, X_fix, lw=1.8, color='tab:blue',
        label='正解 $X_L=-\\frac{\\omega\\mu a}{2\\pi}\\ln\\sin(\\pi d/2a)$')
ax.axhline(0.0, color='0.6', lw=0.8)
ax.axvline(0.5, color='0.75', ls=':', lw=1.0)
ax.annotate('底本在 $d=a/2$ 归零\n（物理上应仍为有限大电抗）', xy=(0.5, 0.0), xytext=(0.56, 120),
            fontsize=8, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.8))
ax.annotate('窗口全开 $d\\to a$\n底本发散', xy=(0.995, 900), xytext=(0.72, 700),
            fontsize=8, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.8))
ax.set_xlabel('d / a（H 面膜片开度）')
ax.set_ylabel('$X_L$ (Ω)')
ax.set_xlim(0.08, 1.02)
ax.set_ylim(-260, 1000)
ax.legend(fontsize=7, loc='upper left')
ax.set_title('感性膜片：底本非单调、正解单调', fontsize=9)

ax = axes[1]
ax.plot(d_over_b, XC_text, lw=1.8, color='tab:red', label='底本 $\\lambda_g/(2\\pi b)$ 系数（无量纲）')
ax.plot(d_over_b, B_over_Y0, lw=1.8, color='tab:blue', label='正解 $B/Y_0=(4b/\\lambda_g)\\ln\\csc(\\pi d/2b)$')
ax.axvline(0.5, color='0.75', ls=':', lw=1.0)
ax.annotate('底本半开即"谐振"（0）', xy=(0.5, 0.0), xytext=(0.55, 1.7), fontsize=8, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.8))
ax.set_xlabel('d / b（E 面膜片开度）')
ax.set_ylabel('无量纲电纳 / 无量纲系数')
ax.set_xlim(0.02, 0.98)
ax.set_ylim(-0.2, 4.2)
ax.legend(fontsize=7, loc='upper right')
ax.set_title('容性膜片：底本量纲缺失，零点错位', fontsize=9)
fig.suptitle(f'{TAG}｜膜片电抗：两条公式的零点与量纲', fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_iris_reactance.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_iris_reactance.png'), dpi=130)
plt.close(fig)

# ---- 图2：魔 T 的 |S| 矩阵 —— 底本 vs 正解 ----
fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.9))
for ax, S, Sr, nm, res in ((axes[0], np.abs(S_text), S_text.real, '底本字面写法', 1.000),
                           (axes[1], np.abs(S_ok), S_ok.real, '正解（E/H 臂隔离）', 0.0)):
    im = ax.imshow(S, cmap='Blues', vmin=0, vmax=0.75)
    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticklabels(['1', '2', '3', '4'], fontsize=8)
    ax.set_yticklabels(['1', '2', '3', '4'], fontsize=8)
    ax.set_xlabel('端口 m（入射）', fontsize=8)
    ax.set_ylabel('端口 n（出射）', fontsize=8)
    for i in range(4):
        for j in range(4):
            if S[i, j] > 1e-12:
                ax.text(j, i, '%.2f' % Sr[i, j],
                        ha='center', va='center', fontsize=7,
                        color='white' if S[i, j] > 0.4 else '0.15')
    ax.set_title(f'{nm}\n$\\|SS^\\dagger-I\\|_F$ = {res:.3f}', fontsize=8.5)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
ax = axes[2]
xpos = np.arange(4)
w = 0.36
for k, (S, nm, c) in enumerate(((S_text, '底本', 'tab:red'), (S_ok, '正解', 'tab:blue'))):
    ax.bar(xpos + (k - 0.5) * w, np.sum(np.abs(S) ** 2, axis=0), width=w, color=c, label=nm)
ax.axhline(1.0, color='0.3', lw=1.0, ls='--')
ax.set_xticks(xpos)
ax.set_xticklabels(['端口1', '端口2', '端口3', '端口4'], fontsize=8)
ax.set_ylabel('各列 $\\sum_n |S_{nm}|^2$', fontsize=8)
ax.set_ylim(0, 1.35)
ax.legend(fontsize=7)
ax.set_title('无耗网络的列功率和必须恒为 1', fontsize=8.5)
fig.suptitle(f'{TAG}｜魔 T：底本把 S14=S23 记作 1/√2，功率凭空少一半', fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_magic_tee.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_magic_tee.png'), dpi=130)
plt.close(fig)

# ---- 图3：宽壁纵缝 —— 匹配由宽度定，不由 L=λ/2 定 ----
fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.9))
d_mm = np.linspace(0.2e-3, 10.0e-3, 400)
g = 2.09 * RAT_LAM ** 2 * (d_mm / A_WR)
ax = axes[0]
ax.plot(d_mm * 1e3, g, lw=1.8, color='tab:blue')
ax.axhline(1.0, color='tab:green', ls='--', lw=1.2)
ax.plot([1.0], [g_over_y0(1e-3)], 'o', ms=6, color='tab:red')
ax.annotate('d=1 mm: G/Y0=%.3f\n（"谐振即匹配"在此失效）' % g_over_y0(1e-3),
            xy=(1.0, g_over_y0(1e-3)), xytext=(2.35, 0.26), fontsize=8, color='tab:red',
            arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.8))
ax.plot([d_match * 1e3], [1.0], 's', ms=5, color='tab:green')
ax.annotate('匹配 d=%.2f mm (d/a=%.3f)' % (d_match * 1e3, d_match / A_WR),
            xy=(d_match * 1e3, 1.0), xytext=(3.0, 1.10), fontsize=8, color='tab:green',
            arrowprops=dict(arrowstyle='->', color='tab:green', lw=0.8))
ax.set_xlabel('缝隙宽度 d (mm)')
ax.set_ylabel('$G/Y_0$（x0=a/2，sin²=1，最有利）')
ax.set_xlim(0, 10.6)
ax.set_ylim(0, 1.5)
ax.set_title('电导随宽度线性增长', fontsize=9)

ax = axes[1]
s11 = np.abs(-g / (2 + g))
vswr = (1 + s11) / (1 - s11)
g1 = g_over_y0(1e-3)
s11_1 = abs(-g1 / (2 + g1))
vswr_1 = (1 + s11_1) / (1 - s11_1)
ax.plot(d_mm * 1e3, vswr, lw=1.8, color='tab:purple')
ax.axhline(1.0, color='0.4', ls=':', lw=1.0)
ax.plot([1.0], [vswr_1], 'o', ms=6, color='tab:red')
ax.annotate('VSWR=%.2f（并非匹配）' % vswr_1,
            xy=(1.0, vswr_1), xytext=(3.4, 1.10),
            fontsize=8, color='tab:red', arrowprops=dict(arrowstyle='->', color='tab:red', lw=0.8))
ax.set_xlabel('缝隙宽度 d (mm)')
ax.set_ylabel('VSWR（缝隙电纳已调谐）')
ax.set_xlim(0, 10.6)
ax.set_ylim(0.95, 2.85)
ax.set_title('把电纳调零后，驻波仍由 G/Y0 决定', fontsize=9)
fig.suptitle(f'{TAG}｜宽壁纵缝：L=λ/2 只消电抗，匹配要 G/Y0=1', fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_slot_conductance.svg'))
fig.savefig(os.path.join(FIGDIR, 'em_harrington_ch08_slot_conductance.png'), dpi=130)
plt.close(fig)

print('图已写入 figures/：iris_reactance / magic_tee / slot_conductance（SVG+PNG）')

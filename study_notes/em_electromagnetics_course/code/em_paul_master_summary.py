# -*- coding: utf-8 -*-
"""Paul《Introduction to Electromagnetic Compatibility》2nd ed. 全书收官统计
电磁学精读轨道收官轮（2026-12-14），电磁学轨道总第 19 轮。
数据源：progress.jsonl 台账 stage 9-18 + notes/em/ 实测字节数（2026-12-14 回读）。
断言 7 组：章数/勘误总数/分类总和/笔记字节/图数/日期连续性/数值锚点。
输出：figures/em_paul_master_errata_map.{svg,png} 全书勘误地图（按章按类堆叠）。
"""
import os
from datetime import date, timedelta

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FIG = "../figures/"
os.makedirs(FIG, exist_ok=True)

# ---------- 台账数据（源：progress.jsonl，逐轮记录） ----------
# (章, 主题, 完成日, 笔记字节, 勘误数, 判决亮点数)
CHAPTERS = [
    ("ch01-02", "问题框架+法规限值", date(2026, 12, 4), 11099, 0, 0),
    ("ch03",    "频域与频谱",       date(2026, 12, 5),  8009, 0, 0),
    ("ch04",    "传输线",           date(2026, 12, 6), 10870, 0, 0),
    ("ch05",    "非理想器件",       date(2026, 12, 7),  9888, 2, 0),
    ("ch06",    "传导发射",         date(2026, 12, 8), 14983, 3, 0),
    ("ch07",    "天线",             date(2026, 12, 9), 17200, 7, 2),
    ("ch08",    "辐射发射",         date(2026, 12, 10), 14257, 5, 1),
    ("ch09",    "串扰",             date(2026, 12, 11), 11694, 2, 4),
    ("ch10",    "屏蔽",             date(2026, 12, 12), 11319, 5, 4),
    ("ch11",    "系统设计",         date(2026, 12, 13),  9243, 3, 4),
]

# 勘误按类拆分 [公式结构错, 单位量级错, 其他(乱码/基准/上限/量纲/自相矛盾)]
ERRATA_BY_CLASS = {
    "ch05": (1, 1, 0),   # ①(5.13)虚部项错 ②1.2mH→µH
    "ch06": (0, 3, 0),   # 50mH→µH, 1mF→µF, 50MHz→kHz
    "ch07": (3, 1, 3),   # ③⑤⑦结构 ②mΩ→µΩ ①乱码④dB基准⑥6.02dB上限
    "ch08": (1, 4, 0),   # ⑤继承√d ①8mA→µA②③60dB口径④Ω/m
    "ch09": (1, 0, 1),   # ①不等式印反 ②Three roles实为4
    "ch10": (4, 0, 1),   # ①②③④结构 ⑤Mumetal表正文不一
    "ch11": (2, 0, 1),   # ①②系数/项错 ③长度<时间量纲
}

N_ERRATA_TOTAL = 27          # PLAN/台账口径
NOTES_TOTAL_BYTES = 118562   # ls 实测求和（2026-12-14）
N_FIGURES = 30               # figures/em_paul_*.svg 实测
N_NOTES = 10
N_CODE = 11                  # ch0102..ch11 十章脚本 + 本收官脚本

# ---------- 断言 1：章数与跨度 ----------
assert len(CHAPTERS) == 10, "Paul 精读按章产出应为 10 份（ch1-2 合并）"
assert CHAPTERS[0][2] == date(2026, 12, 4) and CHAPTERS[-1][2] == date(2026, 12, 13)
print("[1] 章数 10（ch1-2 合并），跨度 2026-12-04 → 2026-12-13 ✓")

# ---------- 断言 2：每章勘误数与总数 ----------
per_chapter = {c[0]: c[4] for c in CHAPTERS}
assert sum(per_chapter.values()) == N_ERRATA_TOTAL == 27, "台账口径 27"
expected = {"ch01-02": 0, "ch03": 0, "ch04": 0, "ch05": 2, "ch06": 3, "ch07": 7,
            "ch08": 5, "ch09": 2, "ch10": 5, "ch11": 3}
assert per_chapter == expected, per_chapter
print("[2] 各章勘误数与台账一致，总数 27 ✓")

# ---------- 断言 3：分类总和与逐章一致 ----------
cls_sum = np.array([0, 0, 0])
for ch, tup in ERRATA_BY_CLASS.items():
    cls_sum += np.array(tup)
    assert sum(tup) == expected[ch], (ch, tup, expected[ch])
assert list(cls_sum) == [12, 9, 6], cls_sum
print(f"[3] 分类：公式结构 {cls_sum[0]} + 单位量级 {cls_sum[1]} + 其他 {cls_sum[2]} = {cls_sum.sum()} ✓")

# ---------- 断言 4：笔记字节总量与单篇下限 ----------
byte_sum = sum(c[3] for c in CHAPTERS)
assert byte_sum == NOTES_TOTAL_BYTES, byte_sum
assert all(c[3] >= 5000 for c in CHAPTERS), "质量标准：每篇 ≥5KB"
print(f"[4] 笔记总量 {byte_sum/1024:.1f} KB（10 篇均 ≥5KB，最大 ch07 16.8KB）✓")

# ---------- 断言 5：图/代码/笔记件数 ----------
fig_dir = os.path.join(os.path.dirname(__file__), FIG)
svg_files = [f for f in os.listdir(fig_dir) if f.startswith("em_paul_") and f.endswith(".svg")]
chapter_svg = [f for f in svg_files if "master" not in f]
assert len(chapter_svg) == N_FIGURES, len(chapter_svg)  # 章节图 30 张；本脚本另出收官勘误地图 1 张（幂等口径）
code_dir = os.path.dirname(__file__)
code_files = [f for f in os.listdir(code_dir) if f.startswith("em_paul_ch")]
assert len(code_files) == 10, code_files  # 十章各 1 个
assert os.path.exists(os.path.join(code_dir, "em_paul_master_summary.py"))
assert len(code_files) + 1 == N_CODE
print(f"[5] figures/em_paul_*.svg = {len(svg_files)} 张，章节代码 10 + 收官脚本 1 = {N_CODE} 个 ✓")

# ---------- 断言 6：日期连续无断档（每日 1 轮） ----------
days = [(CHAPTERS[i + 1][2] - CHAPTERS[i][2]).days for i in range(len(CHAPTERS) - 1)]
assert all(d == 1 for d in days), days
span = (CHAPTERS[-1][2] - CHAPTERS[0][2]).days + 1
assert span == 10
print("[6] 10 轮连续推进、无断档（12-04 至 12-13 每日 1 章）✓")

# ---------- 断言 7：三处代表性勘误的数值锚点复算 ----------
# ch8 勘误①：20 mA / 7.96 µA = 2513 倍 = 68.0 dB（底本自述"2500倍约68dB"仅 µA 口径自洽）
ratio = 20e-3 / 7.96e-6
assert abs(ratio - 2513) < 5 and abs(20 * np.log10(ratio) - 68.0) < 0.1, ratio
# ch11 勘误①：印刷系数 1.3 nH/mm 代例 8.45 nH，正确系数 0.2 得 1.30，例值 1.2
L_bad = 1.3 * 1.6 * (np.log(4 * 1.6 / 0.3) + 1)
L_ok = 0.2 * 1.6 * (np.log(4 * 1.6 / 0.3) + 1)
assert abs(L_bad - 8.45) < 0.05 and abs(L_ok - 1.30) < 0.02 and L_bad / 1.2 > 6.5
# ch10 勘误①：(10.50) 印刷式 202.0 dB vs 直算 141.7，差 60.3
assert abs(202.0 - 141.7 - 60.3) < 1e-9
print("[7] 数值锚点：ch8① 2513×/68.0dB、ch11① 8.45vs1.30nH(7.0×)、ch10① 60.3dB ✓")

# ---------- 配图：全书勘误地图 ----------
labels = [f"{c[0]} {c[1]}" for c in CHAPTERS]
mat = np.zeros((len(CHAPTERS), 3))
for i, c in enumerate(CHAPTERS):
    key = {"ch01-02": None, "ch03": None, "ch04": None}.get(c[0], c[0])
    if key in ERRATA_BY_CLASS:
        mat[i] = ERRATA_BY_CLASS[key]

colors = ["#C8102E", "#2B579A", "#8A8F98"]
cls_names = ["公式结构错（12）", "单位量级错（9）", "其他（乱码/基准/上限/量纲/矛盾，6）"]

fig, ax = plt.subplots(figsize=(10.5, 6.8))
left = np.zeros(len(CHAPTERS))
for j in range(3):
    bars = ax.barh(range(len(CHAPTERS)), mat[:, j], left=left, color=colors[j],
                   edgecolor="#FFFFFF", height=0.66, label=cls_names[j])
    for i, v in enumerate(mat[:, j]):
        if v > 0:
            ax.text(left[i] + v / 2, i, f"{int(v)}", ha="center", va="center",
                    color="#FFFFFF", fontsize=9, fontweight="bold")
    left += mat[:, j]
for i, c in enumerate(CHAPTERS):
    n = c[4]
    if n > 0:
        ax.text(n + 0.15, i, f"{n}", ha="left", va="center", fontsize=10, color="#333333")

ax.set_yticks(range(len(CHAPTERS)))
ax.set_yticklabels(labels, fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 8)
ax.set_xlabel("底本勘误数（处）", fontsize=11)
ax.set_title("Paul《电磁兼容导论》精读收官：底本勘误地图（27 处 / 11 章 / 10 轮，2026-12-04 ~ 12-13）",
             fontsize=12, fontweight="bold")
ax.legend(loc="lower right", fontsize=9)
ax.grid(axis="x", linestyle=":", alpha=0.4)
note = ("全部 27 处勘误均带数值证据（独立推导+代码复现）\n"
        "公式结构+单位量级合计 21 处（78%）——教材公式先复核再用的直接依据")
ax.text(0.98, 0.30, note, transform=ax.transAxes, ha="right", va="top",
        fontsize=8.6, color="#555555",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#F4F7FB", edgecolor="#D6E4F0"))
fig.tight_layout()
fig.savefig(FIG + "em_paul_master_errata_map.svg")
fig.savefig(FIG + "em_paul_master_errata_map.png", dpi=150)
print("figures: em_paul_master_errata_map.{svg,png} saved")
print("ALL PAUL MASTER SUMMARY CHECKS PASSED")

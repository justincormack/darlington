from results25 import *
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update(
    {
        "svg.fonttype": "none",
        "svg.hashsalt": "darlington25",
        "font.size": 10,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.labelcolor": "#42556c",
        "text.color": "#132942",
        "xtick.color": "#42556c",
        "ytick.color": "#42556c",
    }
)
f, (ax, bx) = plt.subplots(1, 2, figsize=(11.2, 4.25))
f.subplots_adjust(left=0.06, bottom=0.17, right=0.97, wspace=0.23, top=0.78)
for a in [ax, bx]:
    a.tick_params(length=0, pad=6)
    a.grid(axis="y", color="#d7e2eb")
    a.set_axisbelow(True)
rows = list(evaluate())
for arm, color, desc in [
    ("A", "#086a66", "Unrestricted"),
    ("C", "#a84419", "All three dense workflows"),
]:
    vals = [[r["total"] for r in rows if r["arm"] == arm and r["request"] == j] for j in range(1, 8)]
    x = range(1, 8)
    ax.fill_between(x, list(map(min, vals)), list(map(max, vals)), alpha=0.14, color=color)
    ax.plot(x, list(map(st.mean, vals)), marker="o", lw=2.3, color=color, label=desc)
ax.set(
    title="Competitive deliveries per campaign",
    xlabel="Request",
    xticks=list(range(1, 8)),
    yticks=list(range(8)),
    ylim=(0, 7.35),
)
ax.legend(frameon=False, loc="upper left", fontsize=9)
series = records(DATA / "curves.csv")
for p, color in zip(
    ["systematic", "greedy", "random", "stratified"], ["#7c637f", "#a84419", "#3576b0", "#086a66"]
):
    ks = [1, 5, 10, 20, 50, 100]
    ys = [
        st.geometric_mean(
            float(r["reserve"]) for r in series if r["policy"] == p and int(r["count"]) == k
        )
        for k in ks
    ]
    bx.plot(ks, ys, lw=2, marker="o", ms=4, color=color, label=p.capitalize())
bx.set(
    title="Reserve time relative to the best eligible worker in U",
    xlabel="Distinct workers measured",
    xscale="log",
    ylim=(0.98, 1.54),
)
bx.set_xticks(ks, list(map(str, ks)))
bx.legend(frameon=False, ncols=2, loc="upper right", fontsize=9)
f.text(
    0.045, 0.93, "Verified delivery and the value of additional measurements", fontsize=16, weight="bold"
)
f.text(
    0.045,
    0.03,
    "Left shows means and ranges over three campaigns. Right shows policy replay over seven requests and three training streams. Lower time is better.",
    fontsize=9,
)
f.savefig(ROOT / "delivery.svg", metadata={"Date": None})
svg = ROOT / "delivery.svg"
svg.write_text("".join(line.rstrip() + "\n" for line in svg.read_text().splitlines()))

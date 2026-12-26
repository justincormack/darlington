"""Publication figures use stored measurements only."""

from analysis import *
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

mpl.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "axes.titleweight": "bold",
        "legend.frameon": False,
        "axes.prop_cycle": mpl.cycler(
            color=[
                "#1b657d",
                "#af481e",
                "#427b46",
                "#7b4d9a",
                "#555555",
                "#cd8810",
                "#c4487f",
            ]
        ),
    }
)


def plot(name, ylabel, fn):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9), layout="constrained")
    for t, ax in zip(TASKS, axes):
        ax.set_title(
            "Batched lookup" if t == "lookup" else "Billing report", loc="left"
        )
        ax.grid(axis="y", alpha=0.2)
        fn(ax, t)
        ax.set_ylabel(ylabel)
    fig.savefig(ROOT / (name + ".png"), dpi=145)
    plt.close(fig)


def fidelity_figure(ax, t):
    for group, label in [("auto", "Generator"), ("agent", "Local agent")]:
        pts = [
            r
            for r in fidelity0
            if r["task"] == t
            and r["group"] == group
            and r["subset"] == "all"
            and r["regime"] == "mix"
            and r["size"] == 1
            and "long" not in r["method"]
        ]
        ax.plot(
            [r["method"].split("-")[0] for r in pts],
            [r["loss"] for r in pts],
            marker="o",
            label=label,
            alpha=0.82,
        )
    ax.axhline(1.05, color="#555", ls=":", lw=1)
    ax.set_xlabel("Select one family with one timing sample")
    ax.legend()


def campaigns_figure(ax, t):
    for arm in ["C", "D", "A", "X", "H", "open", "local"]:
        pts = [r for r in campaigns0 if r["task"] == t and r["arm"] == arm]
        ys = [
            st.median(
                float(r["ratio"])
                for r in pts
                if int(r["horizon"]) == h and int(r["valid"])
            )
            for h in DEADLINES
        ]
        ax.plot(DEADLINES, ys, marker="o", label=arm, alpha=0.88)
    ax.set_xticks(DEADLINES)
    ax.set_xlabel("Allowed wall seconds")
    ax.set_yscale("log")
    ax.set_yticks(
        [0.25, 0.5, 1, 2, 4] if t == "lookup" else [0.5, 0.6, 0.7, 0.8, 0.9, 1]
    )
    ax.yaxis.set_major_formatter(mpl.ticker.StrMethodFormatter("{x:g}"))
    ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.legend(ncol=4, fontsize=8)


def saturation_figure(ax, t):
    for f in FAMILIES[t]:
        rows = [
            r
            for r in sweeps0
            if r["task"] == t and r["family"] == f and r["author"] == "0"
        ]
        ax.plot(
            range(1, len(rows) + 1),
            [
                relative(
                    min(rows[:i], key=lambda r: float(r["public"]))["id"], rows[0]["id"]
                )
                for i in range(1, len(rows) + 1)
            ],
            marker=".",
            label=f,
        )
    ax.set_xlabel("Generator evaluations including seed")
    ax.legend(ncol=3, fontsize=8)


def ancestry_figure(ax, t):
    ps = read(DATA / "portfolios.json.gz")
    for b in range(1, 4):
        starts = ps[personal(t, b)]
        ax.step(
            [p["end"] for p in starts] + [90],
            list(range(1, len(starts) + 1)) + [len(starts)],
            where="post",
            label=f"Block {b}",
        )
    ax.set_xlabel("Discovery seconds")
    ax.set_yticks(range(1, 6))
    ax.legend(loc="lower right")


if __name__ == "__main__":
    fidelity0 = read(DATA / "fidelity.json.gz")
    campaigns0 = records(DATA / "delivery.csv")
    sweeps0 = records(DATA / "sweeps.csv")
    plot("fidelity", "Reserve time / best attainable", fidelity_figure)
    plot("campaigns", "Median time / fixed reference", campaigns_figure)
    plot("saturation", "Public choice on reserve / seed", saturation_figure)
    plot("discovery", "Distinct strategies including starter", ancestry_figure)

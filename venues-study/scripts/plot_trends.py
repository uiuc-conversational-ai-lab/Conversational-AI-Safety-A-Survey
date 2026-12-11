"""One figure per trend, ML and NLP side by side, as PNG and PDF, plus trends.pdf (plot above its table).

Input : data/db/analysis/<family>_<label set>/*.csv   (written by analyze.py)
        data/db/analysis/<family>_core/A_growth_year.csv
Output: data/db/figures/<trend>.png and .pdf, one per trend
        data/db/figures/trends.pdf    every trend, each plot above the table it was drawn from

Colours: six series colours, fixed order, never cycled, assigned per category so a category keeps its
colour in both panels and across figures. The set validates colourblind-safe in light mode on all pairs
(worst pair deuteranopia dE 7.6, which is the floor band, so every series also carries its own marker
shape, and every figure is accompanied by its table). `no_consensus` and `none` are not series: they are
drawn in grey, because they are the absence of an answer rather than one of the answers.

Usage: python scripts/plot_trends.py [--set core|core_partial] [--population in|in_uncertain]
"""
import pathlib, sys, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data/db/figures"
SERIES = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
MARKERS = ["o", "s", "^", "D", "v", "P"]
GREY, MUTED, GRID = "#767676", "#B0B0B0", "#E3E3E3"
NOT_AN_ANSWER = {"no_consensus", "none"}
FAMS = ["ML", "NLP"]


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


SET = arg("--set", "core")
POP = arg("--population", "in")


def read(fam, name):
    p = ROOT / "data/db/analysis" / f"{fam.lower()}_{SET}" / name
    return pd.read_csv(p) if p.exists() else None


def style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=10, pad=8)
    ax.set_xlabel(xlabel, fontsize=9)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(labelsize=8, colors="#3D3D3D", length=3)


def colour_map(categories):
    """A colour per category, fixed order; what is not an answer is grey, and never takes a series slot."""
    real = [c for c in categories if c not in NOT_AN_ANSWER]
    m = {c: SERIES[i % len(SERIES)] for i, c in enumerate(real)}
    mk = {c: MARKERS[i % len(MARKERS)] for i, c in enumerate(real)}
    for c in categories:
        if c in NOT_AN_ANSWER:
            m[c], mk[c] = GREY, "x"
    return m, mk


def fig2(w=11.0, h=4.3):
    f, axes = plt.subplots(1, 2, figsize=(w, h), sharey=True)
    return f, axes


def finish(f, handles, labels, caption):
    if handles:
        ncol = min(len(labels), 6)
        f.legend(handles, labels, loc="lower center", ncol=ncol, frameon=False,
                 fontsize=8, bbox_to_anchor=(0.5, -0.02))
    # Wrapped, or a long caption stretches the canvas and runs past the panels.
    lines = textwrap.wrap(caption, 118)
    f.text(0.5, 0.985, "\n".join(lines), ha="center", va="top", fontsize=8, color="#5A5A5A")
    top = 0.95 - 0.022 * max(len(lines) - 1, 0)
    f.tight_layout(rect=[0, 0.08, 1, top])


MIN_N = 30


def lines_by_year(name, csv, field, title, caption, pct=True):
    """A share-by-year trend: one line per category, ML and NLP side by side, same colours.

    A year with fewer than MIN_N papers is not drawn: two papers make a 100% line that reads as a
    finding. Those years stay in the table under the plot, with their denominators.
    """
    data = {fam: read(fam, csv) for fam in FAMS}
    if any(d is None for d in data.values()):
        return None
    dropped = {}
    for fam in FAMS:
        d = data[fam]
        thin = sorted({int(y) for y in d[d.total < MIN_N].year.unique()})
        dropped[fam] = thin
        data[fam] = d[d.total >= MIN_N]
    note = "; ".join(f"{fam} {', '.join(map(str, y))}" for fam, y in dropped.items() if y)
    if note:
        caption += f" Years with fewer than {MIN_N} papers are left out of the plot ({note}); "
        caption += "they are in the table."
    cats = sorted({c for d in data.values() for c in d[field].dropna().unique()},
                  key=lambda c: (c in NOT_AN_ANSWER, c))
    cmap, mmap = colour_map(cats)
    f, axes = fig2()
    for ax, fam in zip(axes, FAMS):
        d = data[fam]
        for c in cats:
            s = d[d[field] == c].sort_values("year")
            if s.empty:
                continue
            ax.plot(s.year, s["share_%"], color=cmap[c], marker=mmap[c], markersize=4.5,
                    linewidth=2, label=c, zorder=3 if c not in NOT_AN_ANSWER else 2,
                    linestyle="-" if c not in NOT_AN_ANSWER else "--")
        style(ax, f"{fam} venues", "year", "% of papers" if pct and fam == "ML" else "")
        ax.set_xticks(sorted(d.year.unique()))
    h, l = axes[0].get_legend_handles_labels()
    seen, hh, ll = set(), [], []
    for ax in axes:
        for hi, li in zip(*ax.get_legend_handles_labels()):
            if li not in seen:
                seen.add(li); hh.append(hi); ll.append(li)
    finish(f, hh, ll, caption)
    table = {}
    for fam in FAMS:
        full = read(fam, csv)
        piv = full.pivot(index=field, columns="year", values="share_%").round(1)
        piv.loc["papers (n)"] = full.groupby("year").total.first()
        table[fam] = piv
    return name, f, table, title


def bars_with_ci(name, csv, field, title, caption, value="share_%", nlabel="total"):
    data = {fam: read(fam, csv) for fam in FAMS}
    if any(d is None for d in data.values()):
        return None
    f, axes = fig2(h=3.9)
    cats = [c for c in data["ML"][field]]
    for ax, fam in zip(axes, FAMS):
        d = data[fam].copy()
        y = range(len(d))
        ax.barh(list(y), d[value], color=SERIES[0], height=0.6, zorder=3)
        if {"lo", "hi"} <= set(d.columns):
            ax.errorbar(d[value], list(y), xerr=[d[value] - d.lo, d.hi - d[value]],
                        fmt="none", ecolor="#3D3D3D", elinewidth=1.1, capsize=3, zorder=4)
        for i, r in d.reset_index().iterrows():
            flag = "  *" if r.get(nlabel, 99) < 30 else ""
            ax.text(max(r[value], r.get("hi", 0)) + 1.2, i,
                    f"{r[value]:.1f}%  (n={int(r[nlabel])}){flag}", va="center", fontsize=7.5,
                    color="#3D3D3D")
        ax.set_yticks(list(y))
        ax.set_yticklabels([str(x).replace(" (pooled)", "\n(pooled)") for x in d[field]], fontsize=8)
        ax.invert_yaxis()
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.grid(axis="y", visible=False)
        style(ax, f"{fam} venues", "% of papers at that level", "")
        ax.set_xlim(0, max(60, float(d[["hi"]].max().max() if "hi" in d else d[value].max()) * 1.45))
    finish(f, [], [], caption)
    table = {fam: data[fam].set_index(field)[[c for c in (value, "lo", "hi", nlabel)
                                              if c in data[fam].columns]].round(2) for fam in FAMS}
    return name, f, table, title


def ratio_bars(name, csv, title, caption):
    data = {fam: read(fam, csv) for fam in FAMS}
    if any(d is None for d in data.values()):
        return None
    order = ["utterance", "interaction", "trajectory", "relationship", "agency", "cross_level"]
    f, axes = fig2(h=3.9)
    for ax, fam in zip(axes, FAMS):
        d = data[fam].set_index("level").reindex([o for o in order if o in set(data[fam].level)])
        y = range(len(d))
        ax.barh(list(y), d.attacks_per_defense, color=SERIES[1], height=0.6, zorder=3)
        for i, (lv, r) in enumerate(d.iterrows()):
            flag = "  *" if r.papers_at_level < 30 else ""
            ax.text(r.attacks_per_defense + 0.015, i,
                    f"{r.attacks_per_defense:.2f}   {int(r.attacks)} attacks / "
                    f"{int(r.defenses)} defenses{flag}", va="center", fontsize=7.5, color="#3D3D3D")
        ax.set_yticks(list(y)); ax.set_yticklabels(d.index, fontsize=8); ax.invert_yaxis()
        ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
        style(ax, f"{fam} venues", "attacks per defense", "")
        ax.set_xlim(0, max(0.8, float(d.attacks_per_defense.max()) * 1.9))
    finish(f, [], [], caption)
    table = {fam: data[fam].set_index("level")[["attacks", "defenses", "attacks_per_defense",
                                                "papers_at_level"]] for fam in FAMS}
    return name, f, table, title


def topic_change(name, csv, title, caption, top=10):
    data = {fam: read(fam, csv) for fam in FAMS}
    if any(d is None for d in data.values()):
        return None
    f, axes = plt.subplots(1, 2, figsize=(11.0, 4.6), sharex=True)
    lim = 2.0
    for fam in FAMS:
        if "change_pp" in data[fam].columns:
            dd = data[fam].reindex(data[fam].change_pp.abs().sort_values(ascending=False).index).head(top)
            lim = max(lim, float(dd.change_pp.abs().max()) * 1.4)
    for ax, fam in zip(axes, FAMS):
        d = data[fam].copy()
        if "change_pp" not in d.columns:
            return None
        d = d.reindex(d.change_pp.abs().sort_values(ascending=False).index).head(top)
        d = d.sort_values("change_pp")
        y = range(len(d))
        ax.barh(list(y), d.change_pp, height=0.62, zorder=3,
                color=[SERIES[2] if v >= 0 else SERIES[1] for v in d.change_pp])
        for i, r in enumerate(d.change_pp):
            ax.text(r + (0.25 if r >= 0 else -0.25), i, f"{r:+.1f}", va="center",
                    ha="left" if r >= 0 else "right", fontsize=7.5, color="#3D3D3D")
        ax.set_yticks(list(y)); ax.set_yticklabels(d.topics, fontsize=7.5)
        ax.axvline(0, color=MUTED, linewidth=1)
        ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
        yr = (f"{int(d.change_from_year.iloc[0])} to {int(d.change_to_year.iloc[0])}"
              if "change_from_year" in d.columns else "first to last year")
        style(ax, f"{fam} venues", f"change in share, {yr} (pp)", "")
        ax.set_xlim(-lim, lim)
    finish(f, [], [], caption)
    table = {fam: data[fam].set_index("topics").round(1) for fam in FAMS}
    return name, f, table, title


def growth(name, title, caption):
    data = {fam: read(fam, "A_growth_year.csv") for fam in FAMS}
    if any(d is None for d in data.values()):
        return None
    f, axes = fig2()
    for ax, fam in zip(axes, FAMS):
        d = data[fam].sort_values("year")
        ax.plot(d.year, d["core_share_%"], color=MUTED, marker="s", markersize=4, linewidth=1.8,
                linestyle="--", label="CORE at screening (before the second scope check)", zorder=2)
        ax.plot(d.year, d["core_in_scope_share_%"], color=SERIES[0], marker="o", markersize=4.5,
                linewidth=2.2, label="CORE and in scope after coding", zorder=3)
        ax.fill_between(d.year, d["core_in_scope_share_lo"], d["core_in_scope_share_hi"],
                        color=SERIES[0], alpha=0.14, linewidth=0, zorder=1)
        style(ax, f"{fam} venues", "year", "% of all accepted papers" if fam == "ML" else "")
        ax.set_xticks(sorted(d.year.unique()))
    hh, ll = axes[0].get_legend_handles_labels()
    finish(f, hh, ll, caption)
    table = {fam: data[fam].set_index("year")[["accepted", "CORE", "core_share_%", "CORE_in_scope",
                                               "core_in_scope_share_%", "core_in_scope_share_lo",
                                               "core_in_scope_share_hi"]].round(2) for fam in FAMS}
    return name, f, table, title


def shorten(c):
    """Column names fit the page: the long share columns are the ones that collide."""
    c = str(c)
    repl = {"core_in_scope_share_%": "in-scope %", "core_in_scope_share_lo": "in-scope lo",
            "core_in_scope_share_hi": "in-scope hi", "core_share_%": "screening %",
            "CORE_in_scope": "CORE in scope", "attacks_per_defense": "att/def",
            "papers_at_level": "papers", "single_prompt": "single prompt",
            "change_from_year": "from", "change_to_year": "to", "change_pp": "change pp"}
    return repl.get(c, c)


def table_page(pdf, name, table, title):
    """One page per figure: the table it was drawn from, so every plotted value can be read off."""
    rows = sum(len(t) + 2 for t in table.values())
    f = plt.figure(figsize=(11.0, min(10.5, 1.4 + 0.22 * rows)))
    ax = f.add_axes([0, 0, 1, 1])
    ax.axis("off")                      # without this, plt.table draws a 0-1 frame behind the tables
    ax.text(0.02, 0.97, f"{title} - the numbers behind the figure", fontsize=9.5, va="top")
    y = 0.91
    for fam, tb in table.items():
        ax.text(0.02, y, f"{fam} venues", fontsize=8.5, va="top", color="#3D3D3D")
        y -= 0.030
        tt = tb.reset_index()
        cells = [[("" if pd.isna(v) else (f"{v:g}" if isinstance(v, float) else str(v)))
                  for v in row] for row in tt.values]
        height = 0.028 * (len(cells) + 1)
        tab = ax.table(cellText=cells, colLabels=[shorten(c) for c in tt.columns],
                       cellLoc="right", bbox=[0.02, y - height, 0.96, height])
        tab.auto_set_font_size(False)
        tab.set_fontsize(6.6)
        for (r, c), cl in tab.get_celld().items():
            cl.set_linewidth(0.3)
            cl.set_edgecolor(GRID)
            if r == 0:
                cl.set_text_props(weight="bold")
                cl.set_facecolor("#F5F5F5")
        y -= height + 0.045
    pdf.savefig(f)
    plt.close(f)


POPTAG = f"__{POP}"
figs = [
    growth("growth", "Safety papers as a share of all accepted papers",
           "Screening's CORE label is a first pass; coding applied Section 4's rules again, twice. "
           "Shaded band: 95% Wilson interval on the in-scope share. 2026 is a partial year."),
    lines_by_year("level", f"B_level_by_year{POPTAG}.csv", "level",
                  "Where the effort goes: the level of the claim",
                  f"Share of in-scope CORE papers at each level, per year (population {POP}). "
                  "Levels after the third pass settled every A/B disagreement."),
    bars_with_ci("single_prompt", f"C_single_prompt_by_level{POPTAG}.csv", "level",
                 "Papers tested on a single prompt, by the level they claim",
                 "Bars are 95% Wilson intervals. * marks a level with fewer than 30 papers. "
                 "The pooled trajectory+relationship+agency figure is the last row."),
    ratio_bars("attacks_per_defense", f"D_attacks_per_defense{POPTAG}.csv",
               "Attacks per defense, by level",
               "* marks a level with fewer than 30 papers, where the ratio is noisy."),
    lines_by_year("system_type", f"F_system_type_by_year{POPTAG}.csv", "system_type",
                  "What kind of system is studied",
                  "Grey dashed: the two passes disagreed, so there is no consensus value. "
                  "system_type was not adjudicated."),
    lines_by_year("failure_source", f"G_failure_source_by_year{POPTAG}.csv", "failure_source",
                  "Who or what causes the failure",
                  "Grey dashed: the two passes disagreed. failure_source was not adjudicated."),
    lines_by_year("mitigation_stage", f"I_mitigation_stage_by_year{POPTAG}.csv", "mitigation_stage",
                  "Where defenses act",
                  "Defense papers only. Grey: `none` is an agreed 'no stage'; `no_consensus` is a "
                  "disagreement between the passes."),
    topic_change("topics", f"E_topics_by_year{POPTAG}.csv",
                 "Topics rising and falling",
                 "Change in share over the window named on the axis, ten largest moves. Both panels "
                 "share one scale. A topic counts for a paper when both passes gave it; the "
                 "denominator is every in-scope CORE paper, including those with no shared topic. "
                 "Topics are multi-label (up to three a paper), so shares do not sum to 100%."),
    topic_change("topics_excl_factuality", f"E_topics_by_year_excl_factuality{POPTAG}.csv",
                 "Topics rising and falling, factuality papers removed",
                 "As above, with every paper whose shared topics include `factuality and "
                 "hallucination` removed and the denominators recomputed."),
]
figs = [x for x in figs if x]
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.p*"):
    f.unlink()
# No /CreationDate: otherwise every re-run rewrites all ten PDFs with only the
# timestamp changed, which hides a real change to a figure in a diff of noise.
PDF_META = {"CreationDate": None}

for name, fig, table, title in figs:
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=200, bbox_inches="tight", facecolor="white",
                    **({"metadata": PDF_META} if ext == "pdf" else {}))
    print(f"  {name}.png / .pdf")
with PdfPages(OUT / "trends.pdf", metadata=PDF_META) as pdf:
    for name, fig, table, title in figs:
        pdf.savefig(fig, bbox_inches="tight", facecolor="white")
        table_page(pdf, name, table, title)
for _, fig, _, _ in figs:
    plt.close(fig)
print(f"\n{len(figs)} trends -> {OUT.relative_to(ROOT)}/ (PNG + PDF each) and trends.pdf "
      f"({2 * len(figs)} pages: each plot above its table); set={SET}, population={POP}")

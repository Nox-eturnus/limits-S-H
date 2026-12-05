"""Remote pulse drivers, the designs of Figures 4c and 5b, and the share of time spent retuning.

A. Pulse drivers outside the region of the qubits, with each hold cell under its electrode. The pulse line crosses the
   same fan-in as the connections of a separate hold array, 2.3 to 4.4 pF (results/separate_array_size.json), and sits
   on the driver side of C_pulse, so a resistive driver dissipates at least (C_line + C_s) (v0/k)^2 per pulse, with
   C_s (v0/k)^2 = C_node (1 - k) v0^2 / k (Supplementary Section S14). Its smallest value over k, at k -> 1, is
   C_line v0^2. Barriers, round time, slopes and stages as studies/pulse_drivers_one_array.py and
   studies/separate_array_size.py; the separate-array rows of results/separate_array_size.json are reproduced first
   as a check.
B. Designs of Figures 4c and 5b: counts per architecture in results/design_space.json, the designs plotted (finite
   power at 99.9 % and 10 dec/V, the same set as n_tree > 0), and the Pareto front over all designs and over the
   plotted ones (figures/make_figures.py, fig4).
C. Share of time spent retuning, 1.7 s to 2.9 h per full retune, over intervals of a day and of a few hours.

Run:  python studies/remote_drivers_and_design_counts.py     (seconds; writes
      results/remote_drivers_and_design_counts.{json,md})
"""
import collections
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parents[1] / "results"
SLOPES = (3.87, 10, 16.6, 33.69)
STAGES = (("20 mK", 19e-6), ("140 mK", 200e-6), ("1.2 K", 40e-3), ("4.2 K", 1.5))
N_BAR = 1e6 * 2 / 3.5
ROUND = 10e-6
STATIC_1PF = (0.5e-6, 2.9e-6)          # static array at the lowest droop, 1 pF nodes (Supplementary Table S27)
STATIC_70FF = (3.8e-6, 22e-6)


def coldest(p, static):
    for name, cap in STAGES:
        if p + static <= cap:
            return name
    return "above 4.2 K"


def part_a():
    f = json.loads((ROOT / "results" / "separate_array_size.json").read_text(encoding="utf-8"))
    co = [c * 1e-12 for c in f["C_o_pF"]]
    # check: the separate-array rows of results/separate_array_size.json
    for row in f["drivers"]:
        c, s = row["C_o_pF"] * 1e-12, row["s"]
        k = 1e-12 / (1e-12 + c)
        p = c * (2.6 / s) ** 2 / k * N_BAR / ROUND
        assert abs(p * 1e3 - row["P_mW_10us"]) < 1e-9 * max(1, row["P_mW_10us"]), row
    rows = []
    for node, static in ((1e-12, STATIC_1PF), (70e-15, STATIC_70FF)):
        for s in SLOPES:
            v0 = 2.6 / s
            for k in (0.5, 0.9, 1.0):
                p = [(c * (v0 / k) ** 2 + node * (1 - k) * v0 ** 2 / k) * N_BAR / ROUND for c in co]
                rows.append({"node_fF": node * 1e15, "s": s, "k": k, "swing_V": v0 / k,
                             "P_mW_10us": [x * 1e3 for x in p],
                             "stage": [coldest(p[0], static[0]), coldest(p[1], static[1])]})
    return {"C_line_pF": f["C_o_pF"], "remote": rows}


def part_b():
    spec = importlib.util.spec_from_file_location("design_space_report", ROOT / "studies" / "design_space_report.py")
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    res = json.loads((ROOT / "results" / "design_space.json").read_text(encoding="utf-8"))
    grid = R.ok(res["grid"])
    ota = [r["energy"]["p_static"] for r in grid if r["config"]["arch"] == "TSWO" and abs(r["config"]["i_buf"] - 1e-9) < 1e-12]
    R.BUF_POWER["value"] = float(np.median(ota))           # as figures/make_figures.py, fig4
    arch = lambda r: r["config"]["arch"]
    fin = lambda r: bool(np.isfinite(R.power(r)) and R.power(r) > 0)
    shown = ("NSW", "TG", "TGD", "BOOTT", "TSW", "TSWO")
    plotted = [r for r in grid if arch(r) in shown and fin(r)]
    tree = [r for r in grid if arch(r) in shown and r["metrics"][R.REF]["n_tree"] > 0]
    same = {id(r) for r in plotted} == {id(r) for r in tree}

    def front(pts):
        fr = R.pareto(pts, lambda r: r["area"]["total"], R.power, True)
        return [{"arch": arch(r), "area_um2": r["area"]["total"], "P_W": R.power(r)} for r in fr]

    allf = [r for r in grid if fin(r)]
    return {"designs": len(res["grid"]), "per_arch": dict(collections.Counter(arch(r) for r in grid)),
            "finite_per_arch": dict(collections.Counter(arch(r) for r in allf)), "finite": len(allf),
            "plotted": len(plotted), "fig5b_same_set": same,
            "front_all": front(allf), "front_plotted": front(plotted)}


def part_c():
    lo, hi = 1.7, 2.9 * 3600
    return {iv: {"interval_h": h, "share": [lo / (h * 3600), hi / (h * 3600)]}
            for iv, h in (("daily", 24), ("every 6 h", 6), ("every 3 h", 3), ("every 2 h", 2))}


def main():
    res = {"A": part_a(), "B": part_b(), "C": part_c()}
    (OUT / "remote_drivers_and_design_counts.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    A, B, C = res["A"], res["B"], res["C"]
    T = ["# Remote pulse drivers, design counts, retuning share", "",
         f"## A. Drivers outside the qubit region, cells under their electrodes (pulse line {A['C_line_pF'][0]:.2f} to "
         f"{A['C_line_pF'][1]:.2f} pF, 10 us rounds)", "",
         "| node (fF) | s (dec/V) | k | swing (V) | bound (mW) | coldest stage |", "|---|---|---|---|---|---|"]
    for r in A["remote"]:
        T.append(f"| {r['node_fF']:g} | {r['s']:g} | {r['k']:g} | {r['swing_V']:.3g} | "
                 f"{r['P_mW_10us'][0]:.3g} to {r['P_mW_10us'][1]:.3g} | {r['stage'][0]} / {r['stage'][1]} |")
    T += ["", "## B. Designs of Figs 4c and 5b", "",
          f"Grid {B['designs']} designs, per architecture {B['per_arch']}.",
          f"Finite power at 99.9 % and 10 dec/V: {B['finite']} ({B['finite_per_arch']}).",
          f"Plotted (six architectures, finite power): {B['plotted']}; Fig. 5b plots the same set: {B['fig5b_same_set']}.",
          "Front over all finite designs: " + ", ".join(f"{x['arch']} {x['area_um2']:.1f} um2 {x['P_W']:.3g} W" for x in B["front_all"]) + ".",
          "Front over the plotted designs: " + ", ".join(f"{x['arch']} {x['area_um2']:.1f} um2 {x['P_W']:.3g} W" for x in B["front_plotted"]) + ".",
          "", "## C. Share of time spent retuning (1.7 s to 2.9 h per full retune)", "",
          "| interval | share |", "|---|---|"]
    for k, v in C.items():
        T.append(f"| {k} | {v['share'][0]:.2g} to {v['share'][1]:.2g} |")
    (OUT / "remote_drivers_and_design_counts.md").write_text("\n".join(T) + "\n", encoding="utf-8")
    print("\n".join(T))


if __name__ == "__main__":
    main()

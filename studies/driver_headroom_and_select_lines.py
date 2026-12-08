"""Static power left per pulse driver at 140 mK, select-line coupling limits, the charge-locked cell, device noise.

A. Select-line coupling limits, C_c = b C_node / 2.1 V. The limits with the frame-tracked operational budget
   (operational_budget.budgets and results/rate_error_and_devices.json) are reproduced first; then those with the
   untracked budget for equal signs (results/zeeman_device_scale.json, 100 MHz), since one edge of a select line moves
   every node it crosses the same way.
B. Static power left per pulse driver where Supplementary Table S27 gives 140 mK: the 200 uW of the stage minus the
   pulse bound and the static array (results/system_operating_points.json, whose stage column is reproduced here),
   over the 5.7e5 drivers, with the largest static load over the designs and with the range over them, at 99.9 %
   and 99.99 %.
C. Designs that keep no droop budget, per node, slope and target.
D. The charge-locked TG of the cell-level benches carries a pulse capacitor equal to its hold capacitor, 2 pF in
   total: its margins and hold times against the TG of Supplementary Table S3, and that TG with its node doubled
   by the 1/C scaling of pedestal and droop (pedestal ratio of results/cells.json as a check of the scaling).
E. Share of the 99.99 % target used by device 1/f noise of 9 and 49 uV/sqrt(Hz) at 33.69 dec/V when retuned every
   100 s, 1 h, 3 h, 6 h and 1 day (flow.budget.max_one_over_f, as studies/qubit_bounds.py), plus the kT/C share.

Run:  python studies/driver_headroom_and_select_lines.py     (seconds; writes
      results/driver_headroom_and_select_lines.{json,md})
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parents[1] / "results"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studies"))
import operational_budget as common  # noqa: E402
from flow import budget as FB  # noqa: E402

N_BAR = 1e6 * 2 / 3.5
STAGES = (("20 mK", 19e-6), ("140 mK", 200e-6), ("1.2 K", 40e-3), ("4.2 K", 1.5))
SWING = 2.1

BUD = common.budgets()
RATE = json.loads((ROOT / "results" / "rate_error_and_devices.json").read_text(encoding="utf-8"))
OPS = json.loads((ROOT / "results" / "system_operating_points.json").read_text(encoding="utf-8"))
Z20 = json.loads((ROOT / "results" / "zeeman_device_scale.json").read_text(encoding="utf-8"))
# Supplementary Table S3 as printed: margin with a per-channel / shared calibration line, hold time as designed /
# with mitigation (s)
TABLE_S3 = {"TG": (1.1, 0.914, 9.3e-6, 3.8e-3), "Charge-locked TG": (2.08, 1.72, 17e-6, 7.6e-3)}


def coldest(p, static):
    for name, cap in STAGES:
        if p + static <= cap:
            return name
    return "above 4.2 K"


def part_a():
    pts = {"33.69|0.0001": ("s33.69_t0.0001", "100|33.69|0.0001"), "33.69|0.001": ("s33.69_t0.001", "100|33.69|0.001"),
           "10|0.001": ("s10_t0.001", "100|10|0.001")}
    printed = {"33.69|0.0001": (0.06e-15, 4.2e-18), "33.69|0.001": (0.19e-15, 13e-18), "10|0.001": (0.65e-15, 45e-18)}
    out = {}
    for lab, (bk, zk) in pts.items():
        op = BUD[bk]["operational"]
        beq = Z20["A"][zk]["b_eq"]
        row = {"b_operational_V": op, "b_eq_V": beq, "printed_1pF_F": printed[lab][0], "printed_70fF_F": printed[lab][1]}
        for c in (1e-12, 70e-15):
            row[f"op_{c * 1e15:g}fF_F"] = op * c / SWING
            row[f"eq_{c * 1e15:g}fF_F"] = beq * c / SWING
        row["tighter_by"] = op / beq
        out[lab] = row
    return out


def part_b():
    out = {}
    for c in (1e-12, 70e-15):
        cl = f"{c * 1e15:g}"
        for s in ("3.87", "10", "16.6", "33.69"):
            st = OPS["B"]["stage"][f"{cl}|{s}"]
            for tgt, skey in (("0.001", "stage"), ("0.0001", "stage_9999")):
                loads = [v for v in OPS["B"]["static"][f"{cl}|{s}|{tgt}"].values() if v is not None]
                smax = max(loads)
                ref = st["static_max_W"] if tgt == "0.001" else st["static_max_9999_W"]
                assert abs(smax - ref) < 1e-15
                v0 = 2.6 / float(s)
                for k in (0.5, 0.9):
                    e = c * (1 - k) * v0 ** 2 / k
                    for rt in (1e-6, 10e-6):
                        p = e * N_BAR / rt
                        rec = st[f"k{k}_{rt * 1e6:g}us"]
                        assert abs(p - rec["P_W"]) < 1e-12 * max(1, p) and coldest(p, smax) == rec[skey]
                        if rec[skey] != "140 mK":
                            continue
                        out[f"{cl}|{s}|{tgt}|k{k}|{rt * 1e6:g}us"] = {
                            "P_W": p, "static_max_W": smax, "static_min_W": min(loads),
                            "left_max_static_W_per_driver": (200e-6 - p - smax) / N_BAR,
                            "left_range_W_per_driver": [(200e-6 - p - smax) / N_BAR, (200e-6 - p - min(loads)) / N_BAR]}
    return out


def part_c():
    out = {}
    for key, loads in OPS["B"]["static"].items():
        none = [d for d, v in loads.items() if v is None]
        if none:
            out[key] = none
    return out


def part_d():
    tg, cl = TABLE_S3["TG"], TABLE_S3["Charge-locked TG"]
    keys = ("per_channel", "shared", "hold_designed", "hold_mitigated")
    ratios = {k: c / t for k, t, c in zip(keys, tg, cl)}
    tg2 = {"per_channel": 2 * tg[0], "shared": 2 * tg[1], "hold_designed_s": 2 * tg[2], "hold_mitigated_s": 2 * tg[3]}
    res = json.loads((ROOT / "results" / "cells.json").read_text(encoding="utf-8"))["archs"]
    pt = np.array(res["TG"]["nominal"]["pedestal_mv"])
    pc = np.array(res["CLK"]["nominal"]["pedestal_mv"])
    return {"table": TABLE_S3, "ratios": ratios, "TG_scaled_to_2pF": tg2, "pedestal_ratio_fig3a": (pt / pc).tolist()}


def part_e():
    lay = FB.layer(s_dec_per_v=33.69)
    ktc = RATE["B"]["100|0.0001"]["share"]["9"] - (9e-6 / RATE["B"]["100|0.0001"]["one_over_f_day"]) ** 2
    out = {"kTC_share": ktc}
    for lab, f_lo in (("100 s", 1e-2), ("1 h", 1 / 3600), ("3 h", 1 / 10800), ("6 h", 1 / 21600), ("1 day", 1 / 86400)):
        a = FB.max_one_over_f(lay, 1e-4, f_lo)
        out[lab] = {"budget_V": a, "share_9": (9e-6 / a) ** 2 + ktc, "share_49": (49e-6 / a) ** 2 + ktc}
    assert abs(out["1 day"]["share_49"] - RATE["B"]["100|0.0001"]["share"]["49"]) < 1e-3
    return out


def main():
    res = {"A": part_a(), "B": part_b(), "C": part_c(), "D": part_d(), "E": part_e()}
    (OUT / "driver_headroom_and_select_lines.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    L = ["# Driver headroom at 140 mK, select-line limits, charge-locked cell, device noise", "", "## A. Select-line coupling limits (C_c = b C_node / 2.1 V)", "",
         "| Point | printed 1 pF / 70 fF | operational 1 pF / 70 fF | equal signs 1 pF / 70 fF | ratio |", "|---|---|---|---|---|"]
    for k, r in res["A"].items():
        L.append(f"| {k} | {r['printed_1pF_F'] * 1e15:.2f} fF / {r['printed_70fF_F'] * 1e18:.1f} aF | "
                 f"{r['op_1000fF_F'] * 1e15:.3f} fF / {r['op_70fF_F'] * 1e18:.1f} aF | "
                 f"{r['eq_1000fF_F'] * 1e15:.3f} fF / {r['eq_70fF_F'] * 1e18:.1f} aF | {r['tighter_by']:.2f} |")
    L += ["", "## B. Static power left per driver where Table S27 gives 140 mK", "",
          "| node pF / s / target / k / round | pulse (uW) | static max (uW) | left per driver, max static (pW) | range over designs (pW) |",
          "|---|---|---|---|---|"]
    for k, r in res["B"].items():
        lo, hi = r["left_range_W_per_driver"]
        L.append(f"| {k} | {r['P_W'] * 1e6:.1f} | {r['static_max_W'] * 1e6:.2f} | "
                 f"{r['left_max_static_W_per_driver'] * 1e12:.0f} | {lo * 1e12:.0f} to {hi * 1e12:.0f} |")
    L += ["", "## C. Designs without a droop budget (static load None)", ""]
    L += [f"- {k}: {', '.join(v)}" for k, v in res["C"].items()]
    d = res["D"]
    L += ["", "## D. Charge-locked TG (2 pF node) against the TG (1 pF) of Table S3", "",
          f"- ratios: {json.dumps({k: round(v, 2) for k, v in d['ratios'].items()})}",
          f"- TG scaled to 2 pF by 1/C: {json.dumps({k: f'{v:.3g}' for k, v in d['TG_scaled_to_2pF'].items()})}",
          f"- pedestal ratio TG / CLK, Fig. 3a data: {[round(x, 2) for x in d['pedestal_ratio_fig3a']]}",
          "", "## E. Share of the 99.99 % target used by device 1/f noise at 33.69 dec/V", "",
          "| retuning interval | 1/f budget (uV/sqrt Hz) | share, 9 uV | share, 49 uV |", "|---|---|---|---|"]
    for k, r in res["E"].items():
        if k == "kTC_share":
            continue
        L.append(f"| {k} | {r['budget_V'] * 1e6:.1f} | {r['share_9']:.3f} | {r['share_49']:.2f} |")
    (OUT / "driver_headroom_and_select_lines.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()

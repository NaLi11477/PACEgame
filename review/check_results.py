"""Check the central published counts in a bundled or regenerated results directory."""
import csv
import sys
from collections import Counter
from pathlib import Path


def check(folder):
    def read(name):
        path = folder / (name + ".csv")
        if name == "PACEgame_results" and not path.exists():
            path = folder.parent / path.name
        with path.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    merged = read("PACEgame_results")
    assert len(merged) == 2742
    for method, hits, near in [("original", 11, 11), ("revision", 21, 18)]:
        runs = [r for r in merged if r["method"] == method]
        peaks = [r for r in runs if r["series"] == "double" and r["grid"] == "81"]
        close = [r for r in runs if r["series"] == "logistic"]
        assert len(peaks) == 21 and sum(abs(float(r["focal_net"]) - 1.1) < 1e-8 for r in peaks) == hits
        assert len(close) == 18 and sum(abs(float(r["entry"]) - float(r["ref_entry"])) < 1e-6 for r in close) == near

    for solver, n, total, calls, fresh in [
        ("release", 81, 11, 224, [499, 142, 0]),
        ("release", 221, 21, 364, [1000, 442, 100]),
        ("revision", 81, 21, 364, [1000, 506, 170]),
    ]:
        rows = [r for r in read("peak_" + solver) if int(r["intervals"]) == n]
        sample = [r for r in rows if r["series"] == "original21"]
        assert len(sample) == 21 and sum(int(r["hit"]) for r in sample) == total
        assert all(int(r["calls"]) == calls for r in sample)
        for c, count in zip([10000, 100000, 1000000], fresh):
            sub = [r for r in rows if r["series"] == "fresh" and int(r["curvature"]) == c]
            assert len(sub) == 1000 and sum(int(r["hit"]) for r in sub) == count
            if solver == "revision":
                assert all(r["hit"] == r["visible"] for r in sub)
    print("Peak recovery and near-threshold tests verified.")

    phase = read("phase")
    assert len({(r["beta"], r["kappa_t"]) for r in phase}) == 17141
    assert Counter(r["regime"] for r in phase) == dict(early=6210, interior=9309, terminal=1622)
    for col in ("e81", "e320"):
        assert max(abs(float(r[col]) - float(r["reference_e"])) for r in phase) < 1.9e-8
    spot = read("spot")
    assert len(spot) == 12 and all(r["rankable"] == "True" for r in spot)
    for col in ("e", "focal", "follower"):
        assert max(abs(float(r[col]) - float(r["ref_" + col])) for r in spot) < 1e-12
    grid = read("grid")
    counts = Counter(r[f"C{i}"] for r in grid for i in range(1, 7))
    assert counts == dict(P=3468, F=2312, S=1156)
    print("Entry map, full DF checks and pointwise claim counts verified.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable the checks.")
    check(Path(sys.argv[1]))

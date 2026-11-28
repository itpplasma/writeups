"""Self-convergence of MILCA VMEC-mode surfaces near the wall.

Usage: python edge_convergence.py REFERENCE_DIR RUN_DIR...

Each directory is a MILCA_NESTED_EXPORT directory with surface_sX.XX.txt
(columns phi, reference angle, R, Z, |B|; 64 planes of one period). For each
run and surface: RMS and max distance (m) of its points to the reference
curve of the same plane, and the RMS relative |B| difference at the closest
reference point.
"""
import pathlib
import sys

import numpy as np

LEVELS = ("0.25", "0.50", "0.75", "0.90", "0.97")


def planes(rows):
    return {p: rows[np.isclose(rows[:, 0], p, rtol=0, atol=1e-7)]
            for p in np.unique(np.round(rows[:, 0], 7))}


def curve_distance(ref, pts, nsub=16):
    """Distance of pts to the closed curve through ref (trigonometric
    interpolant in the reference angle) and |B| there."""
    n = len(ref)
    c = np.fft.fft(ref, axis=0) / n
    k = np.fft.fftfreq(n, 1.0 / n)
    if n % 2 == 0:
        c[n // 2] *= 0.5
        c, k = np.vstack([c, c[n // 2:n // 2 + 1]]), np.append(k, n // 2)

    def ev(t, d=0):
        return np.real((np.exp(1j * np.outer(t, k)) * (1j * k) ** d) @ c)

    td = np.linspace(0, 2 * np.pi, n * nsub, endpoint=False)
    dense = ev(td)
    d = np.hypot(pts[:, None, 0] - dense[None, :, 0], pts[:, None, 1] - dense[None, :, 1])
    t = td[np.argmin(d, axis=1)]
    for _ in range(8):
        x, x1, x2 = ev(t), ev(t, 1), ev(t, 2)
        r = x[:, :2] - pts[:, :2]
        g = np.sum(r * x1[:, :2], axis=1)
        h = np.sum(x1[:, :2] ** 2 + r * x2[:, :2], axis=1)
        t = t - g / np.where(h > 0, h, np.inf)
    x = ev(t)
    return np.hypot(*(x[:, :2] - pts[:, :2]).T), x[:, 2]


def compare(ref_dir, run_dir, level):
    ref = planes(np.loadtxt(ref_dir / f"surface_s{level}.txt"))
    run = planes(np.loadtxt(run_dir / f"surface_s{level}.txt"))
    dist, db = [], []
    for phi, rows in run.items():
        key = min(ref, key=lambda q: abs(q - phi))
        r = ref[key][np.argsort(ref[key][:, 1])]
        d, b = curve_distance(r[:, 2:5], rows[:, 2:5])
        dist.append(d)
        db.append((rows[:, 4] - b) / b)
    dist, db = np.concatenate(dist), np.concatenate(db)
    return np.sqrt(np.mean(dist ** 2)), dist.max(), np.sqrt(np.mean(db ** 2))


def main():
    ref_dir = pathlib.Path(sys.argv[1])
    print("run level rms_distance_m max_distance_m rms_rel_dB")
    for run in map(pathlib.Path, sys.argv[2:]):
        for level in LEVELS:
            if not (run / f"surface_s{level}.txt").exists():
                continue
            rms, mx, db = compare(ref_dir, run, level)
            print(f"{run.parent.name} {level} {rms:.3e} {mx:.3e} {db:.3e}")


if __name__ == "__main__":
    main()

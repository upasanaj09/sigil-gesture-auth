import csv
import getpass
import sys
import numpy as np

sys.path.insert(0, ".")
import config
from security.template_store import TemplateStore

profile = TemplateStore(getpass.getpass("SIGIL passphrase: ")).load()
raw = np.array(profile["raw"])
names = profile["features"]
mean = raw.mean(axis=0)
std = np.maximum(raw.std(axis=0, ddof=1), config.MIN_STD_RATIO * np.abs(mean))

rows = list(csv.DictReader(open(config.SCORE_LOG)))
data = {}
for r in rows:
    data.setdefault(r["label"], []).append([float(r["raw_" + n]) for n in names])
data = {k: np.array(v) for k, v in data.items()}

cov = np.cov(raw.T) + 1e-3 * np.eye(len(names)) * np.diag(np.cov(raw.T)).mean()
cov_inv = np.linalg.inv(cov)


def z_score(X, w):
    z = np.minimum(np.abs(X - mean) / std, config.Z_CAP)
    return (z * w).sum(axis=1) / w.sum()


def mahalanobis(X):
    d = X - mean
    return np.sqrt(np.einsum("ij,jk,ik->i", d, cov_inv, d))


def auc(genuine, impostor):
    return float(np.mean([g < i for g in genuine for i in impostor]))


idx = lambda keep: np.array([1.0 if n in keep else 0.0 for n in names])
methods = {
    "current weights": lambda X: z_score(X, np.array([config.FEATURE_WEIGHTS[n] for n in names])),
    "equal weights": lambda X: z_score(X, np.ones(len(names))),
    "no palm_proportion": lambda X: z_score(X, idx(set(names) - {"palm_proportion"})),
    "3 best (post-hoc, biased)": lambda X: z_score(X, idx({"speed_variation", "hold_victory", "peak_speed"})),
    "Mahalanobis (all 7)": mahalanobis,
}

print(f"{'method':28}" + "".join(f"{k:>14}" for k in data if k != "genuine"))
for title, f in methods.items():
    g = f(data["genuine"])
    print(f"{title:28}" + "".join(f"{auc(g, f(v)):14.2f}" for k, v in data.items() if k != "genuine"))
print("\nAUC: 0.50 = no better than chance, 1.00 = perfect separation")
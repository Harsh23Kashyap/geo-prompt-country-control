import os
import pickle
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
import geoprobe as g  # noqa: E402


def test_plain_pickle_roundtrip(tmp_path):
    obj = {"Kenya": {"stoves": ["a photo of a stove which is made of clay", "x"]}, "Peru": {"beds": []}}
    p = tmp_path / "d.pkl"
    p.write_bytes(pickle.dumps(obj, protocol=4))
    assert g.read_plain_pickle(str(p)) == obj


def test_plain_pickle_refuses_code(tmp_path):
    p = tmp_path / "bad.pkl"
    p.write_bytes(pickle.dumps(np.zeros(2)))
    with pytest.raises(ValueError):
        g.read_plain_pickle(str(p))


def test_balanced_accuracy_is_mean_class_recall():
    label = [0, 0, 0, 1]
    pred = [0, 0, 1, 0]
    assert g.balanced_accuracy(pred, label) == pytest.approx((2 / 3 + 0) / 2)


def test_class_scores_average_descriptor_logits():
    img = np.array([[1.0, 0.0]])
    feats = [np.array([[1.0, 0.0], [0.0, 1.0]]), np.array([[0.6, 0.8]])]
    s = g.class_scores(img, feats, 1.0)
    assert s[0, 0] == pytest.approx(0.5) and s[0, 1] == pytest.approx(0.6)


def test_derangement_has_no_fixed_point():
    cs = [f"c{i}" for i in range(63)]
    m = g.derangement(cs, seed=0)
    assert sorted(m) == sorted(cs) and sorted(m.values()) == sorted(cs)
    assert all(k != v for k, v in m.items())
    assert m == g.derangement(cs, seed=0)


def test_cohort_split_is_disjoint_and_complete():
    dev, ev, all_ = g.images("dev"), g.images("eval"), g.images("all")
    assert len(all_) == 2748 and len(dev) + len(ev) == len(all_)
    assert not {r["id"] for r in dev} & {r["id"] for r in ev}
    cohort = {r["id"] for r in g.images("cohort")}
    assert cohort <= {r["id"] for r in ev} and not cohort & {r["id"] for r in dev}


def test_paired_bootstrap_zero_for_identical():
    label = np.repeat(np.arange(5), 4)
    out = g.paired_bootstrap(label, label, label, n_boot=50)
    assert out["diff"] == 0 and out["ci95"] == [0.0, 0.0]


def test_eval_runner_refuses_without_valid_seal(tmp_path):
    runner = os.path.join(os.path.dirname(HERE), "scripts", "run_eval.py")
    r = subprocess.run([sys.executable, runner, "--check-only", "--package", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "seal" in (r.stdout + r.stderr).lower()

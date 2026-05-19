import numpy as np

from unimib_missing_fall.audit_missingness import audit_missingness


def _row(rows, kind, rate):
    return next(row for row in rows if row["kind"] == kind and row["rate"] == rate)


def test_audit_missingness_reports_point_rate_close_to_nominal():
    x = np.ones((512, 151, 3), dtype=np.float32)

    rows, by_seed = audit_missingness(x, kinds=("point",), rates=(0.3,), seeds=(1, 2, 3))

    point = _row(rows, "point", 0.3)
    assert point["abs_error_mean"] < 0.03
    assert point["exceeds_tolerance"] is False
    assert len(by_seed) == 3


def test_audit_missingness_flags_legacy_channel_bias():
    x = np.ones((2048, 151, 3), dtype=np.float32)

    rows, _ = audit_missingness(x, kinds=("channel",), rates=(0.6,), seeds=(1, 2, 3))

    channel = _row(rows, "channel", 0.6)
    assert channel["missing_mean"] < 0.57
    assert channel["abs_error_mean"] > 0.03
    assert channel["exceeds_tolerance"] is True


def test_audit_missingness_accepts_calibrated_protocol():
    x = np.ones((2048, 151, 3), dtype=np.float32)

    rows, _ = audit_missingness(x, kinds=("channel", "mixed"), rates=(0.6,), seeds=(1, 2, 3), protocol="calibrated")

    assert _row(rows, "channel", 0.6)["abs_error_mean"] < 0.03
    assert _row(rows, "mixed", 0.6)["abs_error_mean"] < 0.03

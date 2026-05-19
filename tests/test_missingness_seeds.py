from unimib_missing_fall.missingness_seeds import missingness_eval_seed


def test_missingness_eval_seed_is_stable_for_same_kind_and_rate():
    assert missingness_eval_seed(42, "mixed", 0.6) == missingness_eval_seed(42, "mixed", 0.6)


def test_missingness_eval_seed_separates_kind_and_rate():
    mixed_06 = missingness_eval_seed(42, "mixed", 0.6)

    assert missingness_eval_seed(42, "block", 0.6) != mixed_06
    assert missingness_eval_seed(42, "mixed", 0.3) != mixed_06


def test_missingness_eval_seed_rejects_unknown_kind():
    try:
        missingness_eval_seed(42, "unknown", 0.6)
    except ValueError:
        return
    raise AssertionError("unknown missingness kind should raise ValueError")

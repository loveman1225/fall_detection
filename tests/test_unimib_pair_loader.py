import numpy as np
from scipy.io import savemat

from unimib_missing_fall.data import load_unimib_mat


def test_unimib_directory_pair_loader_maps_labels_and_subjects(tmp_path):
    adl_x = np.zeros((2, 453), dtype=np.float32)
    fall_x = np.ones((2, 453), dtype=np.float32)
    adl_labels = np.array([[1, 3, 1], [9, 4, 1]], dtype=np.uint8)
    fall_labels = np.array([[1, 3, 1], [8, 4, 1]], dtype=np.uint8)
    savemat(tmp_path / "adl_extractedUniMiB.mat", {"adl_data": adl_x, "adl_labels": adl_labels})
    savemat(tmp_path / "fall_extractedUniMiB.mat", {"fall_data": fall_x, "fall_labels": fall_labels})

    data = load_unimib_mat(tmp_path)

    assert data.x.shape == (4, 151, 3)
    assert data.y.tolist() == [0, 8, 9, 16]
    assert data.subjects.tolist() == [3, 4, 3, 4]

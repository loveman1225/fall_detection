import torch

from unimib_missing_fall.models import (
    ConfidenceGuidedTCNClassifier,
    MaskedTCNAutoencoderClassifier,
    build_model,
    confidence_loss,
    reconstruction_loss,
)


def test_model_forward_and_loss():
    model = MaskedTCNAutoencoderClassifier(hidden_channels=8, levels=2)
    x = torch.randn(5, 151, 3)
    mask = torch.ones_like(x)
    mask[:, 10:20, :] = 0
    outputs = model(x * mask, mask)
    assert outputs["logits"].shape == (5, 17)
    assert outputs["reconstruction"].shape == x.shape
    loss = reconstruction_loss(outputs["reconstruction"], x, mask)
    assert loss.ndim == 0


def test_build_model_defaults_to_masked_tcn():
    model = build_model({"channels": 3, "num_classes": 17, "model": {"hidden_channels": 8, "levels": 1}})
    assert isinstance(model, MaskedTCNAutoencoderClassifier)


def test_confidence_model_forward_and_loss():
    model = ConfidenceGuidedTCNClassifier(hidden_channels=8, levels=2, confidence_prior_kernel=9)
    x = torch.randn(5, 151, 3)
    mask = torch.ones_like(x)
    mask[:, 30:50, :] = 0
    outputs = model(x * mask, mask)
    assert outputs["logits"].shape == (5, 17)
    assert outputs["reconstruction"].shape == x.shape
    assert outputs["confidence_map"].shape == x.shape
    assert outputs["prior_confidence"].shape == x.shape
    assert torch.all(outputs["confidence_map"] >= 0)
    assert torch.all(outputs["confidence_map"] <= 1)
    loss = confidence_loss(outputs["confidence_map"], outputs["prior_confidence"], mask)
    assert loss.ndim == 0


def test_build_model_confidence_tcn_no_summary():
    model = build_model(
        {
            "channels": 3,
            "num_classes": 17,
            "model": {
                "name": "confidence_tcn",
                "hidden_channels": 8,
                "levels": 1,
                "use_confidence_summary": False,
            },
        }
    )
    assert isinstance(model, ConfidenceGuidedTCNClassifier)
    assert model.use_confidence_summary is False

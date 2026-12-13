import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from portal_filter import EMAFilter, FILTERS, FilterEngine


@pytest.mark.parametrize("filter_name", FILTERS)
def test_filter_engine_preserves_shape_and_dtype(filter_name):
    rng = np.random.default_rng(42)
    frame = rng.integers(0, 256, size=(120, 160, 3), dtype=np.uint8)

    result = FilterEngine.apply(frame, filter_name)

    assert result.shape == (120, 160, 3)
    assert result.dtype == np.uint8


def test_ema_filter_initial_update_returns_input():
    ema = EMAFilter(alpha=0.5)
    points = np.array([[10, 20], [30, 40], [50, 60], [70, 80]], dtype=np.float32)

    out = ema.update(points)

    assert np.allclose(out, points)
    assert out.dtype == np.float32


def test_ema_filter_smooths_across_updates():
    ema = EMAFilter(alpha=0.5)
    p1 = np.array([[0, 0], [100, 0], [100, 100], [0, 100]], dtype=np.float32)
    p2 = np.array([[100, 100], [200, 100], [200, 200], [100, 200]], dtype=np.float32)

    ema.update(p1)
    out = ema.update(p2)

    expected = 0.5 * p2 + 0.5 * p1
    assert np.allclose(out, expected)


def test_ema_filter_reset_clears_state():
    ema = EMAFilter(alpha=0.5)
    p1 = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], dtype=np.float32)
    p2 = np.array([[50, 50], [60, 50], [60, 60], [50, 60]], dtype=np.float32)

    ema.update(p1)
    ema.reset()
    out = ema.update(p2)

    assert np.allclose(out, p2)
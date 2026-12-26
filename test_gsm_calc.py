import pytest
from gsm_calc import erlang_b, erlang_capacity, channels_needed, tch_per_sector

def test_erlang_b_simple():
    assert erlang_b(1, 1) == pytest.approx(0.5)

def test_erlang_table_14_canaux():
    assert erlang_capacity(14, 0.02) == pytest.approx(8.20, abs=0.05)

def test_channels_needed():
    assert channels_needed(8.2, 0.02) == 14

def test_tch():
    assert tch_per_sector(2, 1) == 14
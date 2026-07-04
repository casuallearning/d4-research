"""Clear-time proxy + re-ranker (loop 2 #16 slices 4-6, design §c/§d).

PURE unit tests — synthetic profiles, no d4data/catalog, CI-runnable everywhere.
Covers the factor tables (each a documented tunable), the effective_dps scalar, and
the ordinal re-ranker. The end-to-end ladder validation (the §d cases against the
committed ground truth) lives in test_meta_build_validation.py's clear-time layer.
"""

from __future__ import annotations

import pytest

from kb.graph.cleartime import Profile, UptimeProfile
from kb.graph.cleartime_proxy import (
    DEFAULT_CONFIG,
    ProxyConfig,
    RankedChain,
    ScoredChain,
    aoe_multiplier,
    effective_dps,
    movement_factor,
    rank_of,
    rerank,
    uptime_factor,
)


def _up(profile, aoe="single", mr=1.0, eng="none", affix=None):
    return UptimeProfile(
        profile=profile,
        aoe_shape=aoe,
        movement_resilience=mr,
        engine_requirement=eng,
        engine_affix=affix,
        provenance=("t",),
    )


# ---- uptime_factor: one arm per profile kind ----------------------------------


def test_uptime_factor_sustained_is_unity():
    assert uptime_factor(Profile("sustained")) == 1.0


def test_uptime_factor_ramp_time_averages_and_clamps():
    # 1 - t_ramp/(2·t_clear): t_ramp=4, t_clear=120 -> 1 - 4/240 = 0.98333
    assert uptime_factor(Profile("ramp", t_ramp=4.0)) == pytest.approx(1 - 4 / 240)
    # a very long ramp clamps at ramp_floor (never below)
    assert uptime_factor(Profile("ramp", t_ramp=10_000.0)) == DEFAULT_CONFIG.ramp_floor
    # a zero ramp is full uptime
    assert uptime_factor(Profile("ramp", t_ramp=0.0)) == 1.0


def test_uptime_factor_burst_is_duty_cycle():
    # window/(window+cooldown)
    assert uptime_factor(Profile("burst", window=3.0, cooldown=9.0)) == pytest.approx(0.25)
    # zero cooldown = spammable proc = full uptime
    assert uptime_factor(Profile("burst", window=5.0, cooldown=0.0)) == 1.0


def test_uptime_factor_conditional_is_the_input_uptime():
    assert uptime_factor(Profile("conditional", trigger="Healthy", uptime=0.9)) == 0.9


# ---- aoe_multiplier: the peak-vs-clear crux -----------------------------------


def test_aoe_multiplier_table():
    assert aoe_multiplier("single") == 1.0
    assert aoe_multiplier("cleave") == DEFAULT_CONFIG.k_cleave
    assert aoe_multiplier("screen") == DEFAULT_CONFIG.k_screen
    # screen >> cleave >> single (the ordering that drives the inversion)
    assert aoe_multiplier("screen") > aoe_multiplier("cleave") > aoe_multiplier("single")


def test_aoe_multiplier_ranges_are_honoured_by_config():
    """The documented ranges (k_cleave 2-4, k_screen 6-15) are tunable via config."""
    lo = ProxyConfig(k_cleave=2.0, k_screen=6.0)
    hi = ProxyConfig(k_cleave=4.0, k_screen=15.0)
    assert aoe_multiplier("cleave", config=lo) == 2.0
    assert aoe_multiplier("screen", config=hi) == 15.0


# ---- movement_factor: floor + (1-floor)·resilience ----------------------------


def test_movement_factor_endpoints_and_floor():
    assert movement_factor(1.0) == 1.0  # resilient
    assert movement_factor(0.0) == DEFAULT_CONFIG.movement_cliff_floor  # cliff
    # a partial-decay chain lands between the floor and 1.0
    assert movement_factor(0.5) == pytest.approx(0.4 + 0.6 * 0.5)


def test_movement_factor_clamps_out_of_range_input():
    assert movement_factor(-1.0) == DEFAULT_CONFIG.movement_cliff_floor
    assert movement_factor(2.0) == 1.0


# ---- effective_dps: product + breakdown ---------------------------------------


def test_effective_dps_multiplies_and_reports_peak():
    prof = _up(Profile("sustained"), aoe="screen", mr=1.0)
    e = effective_dps(9.0, prof)
    assert e.chain_product == 9.0  # peak never lost
    assert e.effective_dps == pytest.approx(9.0 * 1.0 * DEFAULT_CONFIG.k_screen * 1.0)
    assert e.uptime_factor == 1.0
    assert e.aoe_multiplier == DEFAULT_CONFIG.k_screen
    assert e.movement_factor == 1.0


def test_effective_dps_burst_cleave_cliff_degrades_a_big_peak():
    # a huge peak on a burst/cleave/cliff profile is heavily degraded
    prof = _up(Profile("burst", window=2.0, cooldown=18.0), aoe="cleave", mr=0.0)
    e = effective_dps(50.0, prof)
    # 50 × 0.1 × 3 × 0.4 = 6.0
    assert e.effective_dps == pytest.approx(50.0 * 0.1 * 3.0 * 0.4)


# ---- rerank: ordinal output + inversion tracking ------------------------------


def test_rerank_orders_by_effective_dps_and_tracks_peak_rank():
    chains = [
        ScoredChain("BigPeakSingleBurst", 100.0, _up(Profile("burst", window=1.0, cooldown=19.0), aoe="single", mr=0.0)),
        ScoredChain("ModestScreenSustained", 5.0, _up(Profile("sustained"), aoe="screen", mr=1.0)),
    ]
    ranked = rerank(chains)
    assert [r.name for r in ranked] == ["ModestScreenSustained", "BigPeakSingleBurst"]
    # the big-peak build was peak #1 but clear-time #2 -> an inversion
    big = next(r for r in ranked if r.name == "BigPeakSingleBurst")
    assert big.peak_rank == 1 and big.rank == 2 and big.inverted
    screen = next(r for r in ranked if r.name == "ModestScreenSustained")
    assert screen.peak_rank == 2 and screen.rank == 1 and screen.inverted


def test_rerank_no_inversion_when_peak_and_profile_agree():
    """The negative-control shape in miniature: a build that wins on both peak AND
    profile is not moved by the re-rank."""
    chains = [
        ScoredChain("Top", 20.0, _up(Profile("sustained"), aoe="screen", mr=1.0)),
        ScoredChain("Low", 2.0, _up(Profile("conditional", trigger="x", uptime=0.4), aoe="single", mr=0.5)),
    ]
    ranked = rerank(chains)
    assert ranked[0].name == "Top" and ranked[0].rank == 1 and ranked[0].peak_rank == 1
    assert not ranked[0].inverted


def test_rerank_is_deterministic_on_ties():
    a = ScoredChain("Alpha", 4.0, _up(Profile("sustained"), aoe="single"))
    b = ScoredChain("Beta", 4.0, _up(Profile("sustained"), aoe="single"))
    ranked = rerank([b, a])
    assert [r.name for r in ranked] == ["Alpha", "Beta"]  # name tiebreak


def test_rank_of_raises_on_unknown():
    ranked = rerank([ScoredChain("X", 1.0, _up(Profile("sustained")))])
    assert rank_of(ranked, "X") == 1
    with pytest.raises(KeyError):
        rank_of(ranked, "nope")


def test_proxy_config_validates_its_fields():
    with pytest.raises(ValueError):
        ProxyConfig(t_clear=0)
    with pytest.raises(ValueError):
        ProxyConfig(ramp_floor=1.5)
    with pytest.raises(ValueError):
        ProxyConfig(movement_cliff_floor=-0.1)
    with pytest.raises(ValueError):
        ProxyConfig(k_screen=0)


def test_rankedchain_is_frozen_shape():
    r = RankedChain(rank=1, peak_rank=1, name="X", scored=effective_dps(1.0, _up(Profile("sustained"))))
    assert r.rank == 1 and r.name == "X"

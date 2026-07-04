"""Per-factor stack-owner resolution (chain extractor slice 1; roadmap #2 clear-time arm).

The build-wide chain (kb/graph/chain.py, the #19 schema stub) needs each factor to
carry its OWN stack owner's temporal metadata — `stack_duration` /
`infinite_duration` / `engine_binding` / `cap` — not the nucleus family's single
owner. The affix->power join already exists at family granularity
(`graph.affix_to_power`, `scorer.Family.owner_power`, and chassis's live
`stack_system(cand.family.owner_power)` / `banished_shape_profile(affix)` calls,
chassis.py:86/245). This module GENERALIZES that crossing to per-FACTOR: given one
factor's affix (and, for a nucleus factor, its family's owner power), resolve the
stack owner and attach the temporal fields by composing the EXISTING joins
(`engine.stack_system`, `engine.banished_shape_profile`, `stackpair.detect_affix_pair`).
No new mult math — the design's "generalize the existing join, don't add a fourth"
thesis (docs/effect-graph/chain-extractor-design.md §a hole 2, §e slice 1).

WHAT THIS SLICE DOES (§e slice 1, the keystone that blocks the producer + consumers):

  - owner resolution per factor: an explicit `stack_owner` (the nucleus family's
    `owner_power`, OR a caller-resolved non-granting owner) wins; otherwise the
    factor's OWN granted passive power (`affix.passive_power` == `affix_to_power[name]`).
  - a FOUR-way honest classification of the outcome (never a guessed owner — the
    never-guess contract of banished_shape_profile / payload_eval):

      resolved         the owner power owns a stack with a usable temporal window
                       (a finite `stack_duration`, or a bInfinite no-decay buff).
                       engine_binding: 'named' iff a calibrated spend EngineProfile
                       drives it (Banished-Lord), else 'none' (bInfinite holds
                       without a fill) or 'generic_spend' (a finite decaying stack
                       with no named engine).
      cap-data-no-buff the cap is known via an AffixStackPair (the ceiling lives in a
                       static value read as the buff's tMaxStackCount) but
                       stack_system finds NO evaluable stacking buff, so the decay
                       WINDOW is not derivable (the Duelist shape — PR #88 finding).
                       engine_binding 'generic_spend'; cap carried, stack_duration None.
      none             the factor owns NO stack at all: no engine, no pair, no
                       stacking buff (a static gear / aspect / seal [x] that holds).
                       engine_binding 'none', no stack_duration, no cap.
      not-resolvable   an owner WAS named but its stack window can't be derived (the
                       owner power file is missing, or a stacking buff was found whose
                       tDuration is not locally evaluable and is not bInfinite). We
                       surface a NAMED reason and never guess a window or an owner;
                       the binding degrades conservatively to 'generic_spend' with
                       requires_refresh True (movement treats it as decaying, not
                       falsely resilient).

WHAT THIS SLICE DELIBERATELY DOES NOT DO:

  - It does NOT build a `BuildChainFactor` or a `BuildChain` (that is §e slice 2,
    the `decompose` producer). It returns a standalone `FactorStackResolution`
    carrying exactly the seven stack fields slice 2 copies onto a factor
    (`stack_fields()`), plus the classification / owner / reason / provenance. The
    resolution is EXPOSED, not yet CONSUMED (no producer/consumer wiring — the #86
    design-first discipline).
  - It does NOT automatically resolve a NON-GRANTING owner (a stack owned by a power
    the affix neither grants nor is the nucleus family's). A census over the current
    catalog (tests/test_chain_resolve.py::test_resolution_census) shows this
    population is non-trivial but conflated with the broad "a power reads this affix's
    value" signal, so a correct reverse-resolver is its own slice. The seam is the
    explicit `stack_owner` argument: a caller that HAS resolved a non-granting owner
    passes it and the resolver classifies against it (proven CI-runnably by resolving
    a non-Overpower affix against `stack_owner='Overpower_Power'`). The automatic
    reverse-resolution is DEFERRED — see KNOWN_GAPS.md "roadmap #2 (per-factor
    non-granting owner)".

The pure classification core (`classify_factor_stack`) operates on already-extracted
`StackSystem` / `EngineProfile` / `AffixStackPair` instances handed in by the caller
(the cleartime-producer pattern), so the derivation logic runs everywhere in CI on
synthetic inputs; the affix-driven `resolve_factor_stack` reads d4data and is
exercised against the fixture subset / full corpus.
"""

from __future__ import annotations

from dataclasses import dataclass

from .engine import (
    EngineProfile,
    StackSystem,
    banished_shape_profile,
    stack_system,
)
from .stackpair import AffixStackPair, detect_affix_pair

# The four honest outcomes of resolving one factor's stack owner (above).
CLASSIFICATIONS: frozenset[str] = frozenset(
    ("resolved", "cap-data-no-buff", "none", "not-resolvable")
)
# reuse the binding vocabulary the chain factor / UptimeProfile already speak.
_ENGINE_BINDINGS: frozenset[str] = frozenset(("none", "generic_spend", "named"))
# how the owner power was arrived at — recorded so a resolution names its join path.
_OWNER_SOURCES: frozenset[str] = frozenset(("explicit", "granted", "none"))


@dataclass(frozen=True)
class FactorStackResolution:
    """One factor's resolved stack ownership + temporal metadata — the per-factor
    generalization of the family-granularity affix->power join.

    `classification` is the honest outcome (one of `CLASSIFICATIONS`). The seven
    `stack_fields()` (per_stack / cap / stack_duration / infinite_duration /
    requires_refresh / engine_binding / engine_affix) are exactly the
    `chain.BuildChainFactor` stack fields slice 2 will copy on; the extras
    (`owner_power`, `owner_source`, `enforced_max`, `reason`, `provenance`) name the
    join path + the honesty boundary. `reason` is set iff the classification is
    not-resolvable (a named reason, never a guessed owner)."""

    classification: str
    owner_power: str | None
    owner_source: str
    # --- the seven fields that project onto chain.BuildChainFactor ---
    per_stack: bool
    cap: float | None
    stack_duration: float | None
    infinite_duration: bool
    requires_refresh: bool
    engine_binding: str
    engine_affix: str | None
    # --- extras: the raw ceiling + the honesty boundary ---
    enforced_max: float | None = None
    reason: str | None = None
    provenance: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.classification not in CLASSIFICATIONS:
            raise ValueError(
                f"unknown classification {self.classification!r}; "
                f"expected one of {sorted(CLASSIFICATIONS)}"
            )
        if self.owner_source not in _OWNER_SOURCES:
            raise ValueError(
                f"unknown owner_source {self.owner_source!r}; "
                f"expected one of {sorted(_OWNER_SOURCES)}"
            )
        # owner_source and owner_power must agree: 'none' means no owner was found,
        # 'granted'/'explicit' means one was — an impossible pairing is a producer bug.
        if self.owner_source == "none" and self.owner_power is not None:
            raise ValueError(
                f"owner_source 'none' with owner_power {self.owner_power!r} — a source "
                "of 'none' means no owner was resolved"
            )
        if self.owner_source != "none" and self.owner_power is None:
            raise ValueError(
                f"owner_source {self.owner_source!r} with no owner_power — a resolved "
                "source must name the owner it resolved"
            )
        if self.engine_binding not in _ENGINE_BINDINGS:
            raise ValueError(
                f"unknown engine_binding {self.engine_binding!r}; "
                f"expected one of {sorted(_ENGINE_BINDINGS)}"
            )
        # mirror the chain.BuildChainFactor / UptimeProfile invariant: a named
        # engine names its affix; a non-named binding must not carry one.
        if self.engine_binding == "named" and not self.engine_affix:
            raise ValueError("engine_binding 'named' requires engine_affix")
        if self.engine_binding != "named" and self.engine_affix is not None:
            raise ValueError(
                f"engine_affix {self.engine_affix!r} set while engine_binding is "
                f"{self.engine_binding!r}; an affix is only meaningful for 'named'"
            )
        # a bInfinite stack does not time-decay, so it cannot ALSO carry a finite
        # window (the engine.py model, mirrored on BuildChainFactor).
        if self.infinite_duration and self.stack_duration is not None:
            raise ValueError(
                f"infinite_duration AND a finite stack_duration={self.stack_duration}"
                " — a buff either decays or does not"
            )
        if self.cap is not None and self.cap < 0:
            raise ValueError(f"cap {self.cap} must be >= 0")
        if self.stack_duration is not None and self.stack_duration < 0:
            raise ValueError(f"stack_duration {self.stack_duration} must be >= 0")
        # the honesty boundary: a reason is the not-resolvable marker and only that.
        if self.classification == "not-resolvable" and not self.reason:
            raise ValueError("a not-resolvable resolution must carry a named reason")
        if self.classification != "not-resolvable" and self.reason is not None:
            raise ValueError(
                f"reason {self.reason!r} set on a {self.classification!r} resolution "
                "— the reason field is the not-resolvable marker"
            )

    def stack_fields(self) -> dict[str, object]:
        """The seven `chain.BuildChainFactor` stack fields this resolution supplies —
        the slice-2 seam (a producer does `BuildChainFactor(..., **res.stack_fields())`).
        EXPOSED here, not yet consumed (no producer is wired this slice)."""
        return {
            "per_stack": self.per_stack,
            "cap": self.cap,
            "stack_duration": self.stack_duration,
            "infinite_duration": self.infinite_duration,
            "requires_refresh": self.requires_refresh,
            "engine_binding": self.engine_binding,
            "engine_affix": self.engine_affix,
        }


def resolve_owner(
    passive_power: str | None, *, stack_owner: str | None = None
) -> tuple[str | None, str]:
    """Per-factor owner resolution (§e slice 1), the PURE string half.

    An explicit `stack_owner` (the nucleus family's `owner_power`, or a
    caller-resolved non-granting owner) wins; otherwise the factor's OWN granted
    passive power. Returns (owner, owner_source). `owner_source` names which join
    path produced it, so a resolution is auditable."""
    if stack_owner:
        return stack_owner, "explicit"
    if passive_power:
        return passive_power, "granted"
    return None, "none"


def classify_factor_stack(
    *,
    system: StackSystem | None,
    engine: EngineProfile | None,
    pair: AffixStackPair | None,
    owner_power: str | None,
    owner_source: str = "none",
    engine_affix: str | None = None,
) -> FactorStackResolution:
    """Classify one factor from already-extracted structures (PURE — no d4data).

    `system` = engine.stack_system(owner_power) (None when no owner); `engine` = the
    calibrated spend EngineProfile if this affix drives one (else None); `pair` = the
    AffixStackPair if the affix's cap lives in a static value (Duelist). `engine_affix`
    is the affix SNO recorded when `engine` is present (the 'named' binding's affix).

    This is the decision tree the module docstring tabulates; it hands back a
    `FactorStackResolution`. Synthetic inputs make every branch CI-runnable."""
    # what does stack_system actually give us about the owner?
    has_stack_buff = system is not None and (
        system.infinite_duration
        or system.stack_duration is not None
        or system.enforced_max is not None
    )
    owner_file_missing = system is not None and any(
        "owner power file missing" in issue for issue in system.issues
    )
    # a real stacking buff whose window we could NOT read (not bInfinite, no tDuration):
    # the ceiling is known (enforced_max) but the decay clock is not.
    buff_without_window = (
        system is not None
        and system.enforced_max is not None
        and system.stack_duration is None
        and not system.infinite_duration
    )

    # 1. RESOLVED — a usable temporal window (bInfinite, or a finite decay clock).
    if has_stack_buff and not buff_without_window:
        assert system is not None
        if system.infinite_duration:
            binding, eng_affix, refresh = "none", None, False
            window_note = "bInfinite (no time decay)"
        elif engine is not None:
            binding, eng_affix, refresh = "named", engine_affix, True
            window_note = f"finite {system.stack_duration:g}s window, spend engine"
        else:
            binding, eng_affix, refresh = "generic_spend", None, True
            window_note = f"finite {system.stack_duration:g}s window, no named engine"
        prov = (
            f"[data] stack_system({owner_power}): {window_note}; "
            f"enforced_max={system.enforced_max}",
            f"[derived] engine_binding={binding}"
            + (f":{eng_affix}" if eng_affix else "")
            + f"; owner via {owner_source}",
        )
        return FactorStackResolution(
            classification="resolved",
            owner_power=owner_power,
            owner_source=owner_source,
            per_stack=True,
            cap=system.enforced_max,
            stack_duration=None if system.infinite_duration else system.stack_duration,
            infinite_duration=system.infinite_duration,
            requires_refresh=refresh,
            engine_binding=binding,
            engine_affix=eng_affix,
            enforced_max=system.enforced_max,
            provenance=prov,
        )

    # 2. NOT-RESOLVABLE — an owner WAS named but reading it FAILED (file missing) or
    #    gave a buff with no derivable window. This outranks cap-data-no-buff: when we
    #    couldn't read the owner/buff we cannot honestly assert "no stack buff" (the
    #    cap-data-no-buff claim). Surface a named reason; never guess a window or owner.
    if owner_file_missing or buff_without_window:
        reason = (
            f"owner power {owner_power!r} file missing"
            if owner_file_missing
            else f"stacking buff on {owner_power!r} has no evaluable tDuration "
            "(not bInfinite) — window underivable"
        )
        return FactorStackResolution(
            classification="not-resolvable",
            owner_power=owner_power,
            owner_source=owner_source,
            per_stack=True,
            cap=system.enforced_max if system is not None else None,
            stack_duration=None,
            infinite_duration=False,
            requires_refresh=True,
            engine_binding="generic_spend",
            engine_affix=None,
            enforced_max=system.enforced_max if system is not None else None,
            reason=reason,
            provenance=(
                f"[derived] not-resolvable: {reason}; owner named via {owner_source} "
                "but stack window not derived — never guessed",
            ),
        )

    # 3. CAP-DATA-NO-BUFF — the Duelist shape: cap in a static value, no timed buff,
    #    and the owner WAS readable (no missing file / underivable buff above).
    if pair is not None:
        prov = (
            f"[data] AffixStackPair cap={pair.cap_value:g} on {pair.affix_name} "
            f"(consumed by {pair.passive_power} as tMaxStackCount)",
            "[derived] no evaluable tMaxStackCount stacking buff on the owner — the "
            "decay window is an input, not derivable; engine_binding=generic_spend",
        )
        return FactorStackResolution(
            classification="cap-data-no-buff",
            owner_power=owner_power,
            owner_source=owner_source,
            per_stack=True,
            cap=pair.cap_value,
            stack_duration=None,
            infinite_duration=False,
            requires_refresh=True,
            engine_binding="generic_spend",
            engine_affix=None,
            enforced_max=None,
            provenance=prov,
        )

    # 4. NONE — the factor owns no stack (no engine, no pair, no stacking buff): a
    #    static gear / aspect / seal [x] that holds without a fill.
    owner_note = (
        f"granted power {owner_power} owns no stacking buff"
        if owner_power
        else "no owner power (no grant, no family owner)"
    )
    return FactorStackResolution(
        classification="none",
        owner_power=owner_power,
        owner_source=owner_source,
        per_stack=False,
        cap=None,
        stack_duration=None,
        infinite_duration=False,
        requires_refresh=False,
        engine_binding="none",
        engine_affix=None,
        enforced_max=None,
        provenance=(
            f"[derived] {owner_note}; owns no stack — engine none, static hold",
        ),
    )


def resolve_factor_stack(
    affix, *, stack_owner: str | None = None
) -> FactorStackResolution:
    """Resolve one factor's stack ownership from its affix (reads d4data).

    `affix` is an `affixes.AffixNode` (needs `.name`, `.passive_power`,
    `.static_values`). `stack_owner` is the explicit owner override — pass the
    nucleus family's `owner_power` for a nucleus factor, or a caller-resolved
    NON-granting owner for a worn mult whose stack lives on a power it doesn't grant;
    when absent the factor's OWN granted passive power is used.

    Composes the existing joins — `banished_shape_profile(affix)` (the calibrated
    spend engine), `detect_affix_pair(affix)` (the static-value cap), and
    `stack_system(owner)` (the buff window) — then delegates the honest
    classification to `classify_factor_stack`. This is the fixture-/corpus-gated
    end-to-end join; the pure classification core runs everywhere in CI."""
    owner, owner_source = resolve_owner(affix.passive_power, stack_owner=stack_owner)
    engine = banished_shape_profile(affix)
    # the AffixStackPair describes the affix's OWN stack mechanic (its coefficient
    # capped by ITS granted power's buff tMaxStackCount). It only applies when the
    # resolved owner IS that granting power — an explicit override to a DIFFERENT
    # (non-granting) owner is resolving a different stack, so the affix's own pair must
    # not attach its cap to that owner (would misclassify the override as
    # cap-data-no-buff with the wrong cap).
    pair = (
        detect_affix_pair(affix)
        if stack_owner is None or stack_owner == affix.passive_power
        else None
    )
    system = stack_system(owner) if owner else None
    return classify_factor_stack(
        system=system,
        engine=engine,
        pair=pair,
        owner_power=owner,
        owner_source=owner_source,
        engine_affix=affix.name if engine is not None else None,
    )

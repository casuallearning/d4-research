# Damage pipeline spec

The single source of truth for **how buckets interact**. Bucket *membership* is
derived from primary data (`kb/graph/buckets.py`, `eAttributeOperator`); the
pipeline *order* below is NOT shipped in data (it lives in engine code) and is
hand-written here, anchored to calibration evidence. Change it only with evidence,
and tag the evidence.

**Provenance legend**: `[data]` = derived from d4data operators/attributes;
`[calibrated]` = consistent with the 177,000×→3.3× calibration journey and Phil's
1.4T in-game anchor (KNOWN_GAPS Phases 7.5–7.18); `[reframe]` = the LoH 3.0 patch
reframe (guide-cited + Phil-tested); `[engine-unknown]` = order/behavior we cannot
see and have not measured.

## The pipeline

```
hit = weapon_damage                                   [calibrated]
    × skill_scalar(rank, tables)                      [data: Power formulas]
    × main_stat_multiplier                            [calibrated]
    × (1 + Σ additive_bucket)                  [data: op-0 ∩ damage-relevant]
    × Π (1 + m_i)  over mult chain entries     [data: op-7 ∩ damage-relevant]
    × crit_path     (chance gate → ×(1 + crit_damage))      [calibrated]
    × overpower_path (gate → OP mechanics + per-stack adds)  [calibrated]
    × vulnerable    (now a mult-chain member, see below)     [reframe]
```

## Rules

0. **Two axes, never conflated.** `eAttributeOperator` is a COMBINE RULE
   (op 0: contributions sum; op 7: contributions multiply) `[data]` — it says
   nothing about damage-chain membership. Op 7 contains poison-duration and
   cooldown attrs; op 0 is ~70% non-damage (Plus_All_Stats, Resistance,
   movement). Damage relevance is a separate classification
   (`kb/graph/buckets.py:_damage_relevant`, name patterns `[inferred]` + a
   calibrated override map). A damage bucket requires BOTH.
1. **One attribute = one chain entry.** Contributions feeding the SAME attribute
   combine by that attribute's operator; damage-relevant op-7 attributes
   multiply with each other as separate ×(1+x) terms. `[data]` for combine
   rules; chain-of-products `[calibrated]` — this is what closed the
   additive-vs-mult double-counts.
2. **The reframe is twin attributes, not a rules change.** LoH moved gear damage
   affixes, gems, and Vulnerable additive→multiplicative by re-pointing them at
   `Multiplicative_*` / op-7 twins (`Vulnerable_Health_Damage_Bonus` op 0 vs
   `Multiplicative_Vulnerable_Health_Damage_Bonus` op 7; `Gem_Attributes_Multiplier`
   op 7). An affix's bucket is decided by which attribute it feeds. `[data]`
3. **Template slots bypass the operator system.** `Affix_Value_N` and
   `Affix_Flat_Value_N` attributes (op 1 in attributes.json) are formula slots
   consumed by the attached power's description (`[Affix_Value_1|%x|]` =
   multiplicative in the power text). Unique/charm mechanics route through
   POWER semantics, not attribute operators — 649 of the 2,314 Barb-pass
   attributes are template slots and must be resolved per-power. `[data]` for
   the mechanism, per-unique values `[data]` via affix formulas.
4. **Additive bucket has diminishing returns by construction** — Σ then one
   multiply — while each new op-7 attribute is a fresh ×(1+x). This asymmetry is
   the structural reason mispriced-multiplier edges exist. `[reframe]+[calibrated]`
5. **Reduction-percent family (op 6) is not a damage bucket** — cost/cooldown
   reductions; stacking rule unverified. Caveat: op 6 also contains damage-OUTPUT
   reducers (`Damage_Done_Percent_Reduction`, `Power_Damage_Percent_Penalty`) —
   unique drawback penalties. No Barb affix feeds them today, but a scorer that
   ignores op 6 entirely will over-score drawback uniques when one appears.
   `[data]` for membership, semantics `[engine-unknown]`
6. **Crit and Overpower are gated paths, not chain entries.** Their *damage*
   attributes live in the buckets (e.g. `Crit_Damage_Percent` op 0,
   `Multiplicative_Crit_Damage_Percent` op 7) but the gates (does this hit crit /
   OP) and OP's flat-add mechanics are engine behavior. `[calibrated]` via the
   1.4T anchor; exact gate order `[engine-unknown]`

## Open questions

| # | Question | Why it matters |
|---|---|---|
| 1 | Exact engine ORDER of crit/OP/vuln application | only affects mixed conditional stacking, not steady-state magnitude |
| 2 | op-6 stacking rule (sum-then-cap vs Π(1−x)) | resource/cooldown modeling, not damage |
| 3 | 70 distinct unknown attribute names in the Barb pass — these DO include damage attrs (`Generic_Chance_For_Double_Damage_Per_SkillTag`, `Generic_Damage_FireOrCold`, the Ahavarion combined uber-unique attr); `Overpower_Damage_Bonus_Per_Stack` is handled via the calibrated override map (KNOWN_GAPS 7.8), the rest await ground-truthing | unmodeled damage sources under-score the builds that use them |
| 4 | Whether `Damage_Percent_Bonus_Vs_Unstoppable`-style op-7 conditionals share the chain or apply situationally | conditional-edge scoring |

## Relationship to the old sim

`kb/sim/buckets.py` encodes the same model learned the hard way from Maxroll panel
semantics + calibration. This spec supersedes it as the source of truth; the sim
re-points at the derived map when the graph aggregation layer lands. Known
agreement: the Phase 7.18 `Bucketed_Multiplicative_Crit_Damage` resolution (Phil's
in-game `x50%` tooltip line) matches the game's own `Bucketed_Multiplicative_*`
naming → mult bucket `[data]+[Phil-tested]`.

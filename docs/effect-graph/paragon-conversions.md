# Paragon legendary-node conversions (issue #42 / census gap #5)

Dated 2026-06-12. The "defense IS offense" family Phil flagged by name.
Module: kb/graph/paragon_conversions.py.

## Castle — decoded, and the ~100× myth retired

`Paragon_Paladin_Legendary_001` ("Castle") power
`Paragon_Paladin_Legendary_001`:

    MIN(1.5, ComputeArmorDamageReduction() × 1.25)

"You deal increased damage equal to 125% of your Damage Reduction from
Armor, **capped at +150%**." [data: node-power script formulas]

- At the ~85% armor-DR ceiling: 0.85 × 1.25 = **+106% → ×2.06**.
- The +150% cap is barely reachable (needs DR×1.25 > 1.5, i.e. DR > 1.2).
- It is **believed to be a separate multiplicative bucket** [game-knowledge,
  NOT data-derived — the desc's [x%] mark is the only signal; PR #52
  review flagged the over-claim], which would be why a ×2 here outperforms
  a ×2 in the additive pile.

**The ~100× memory is real but STALE**: Castle was uncapped seasons ago
[Phil-confirmed history]; the `MIN(1.5, …)` cap landed since. Live data
catches the nerf that stale knowledge (player's and model's) missed — the
project thesis in one node. Today Castle is a good ×2, not a build-defining
×100.

## The family — Castle is NOT alone (PR #52 review)

Eight legendary nodes carry a capped stat→damage conversion. Castle is the
only one we FULLY MODEL (clean `MIN(cap, Compute()×factor)`); the rest are
detected with their cap + raw source, value unmodeled (shapes vary: cap as
either MIN arg, additive interiors, Compute-with-math, attribute sources).

| node | cap | source | modeled? |
|---|---|---|---|
| Paladin Castle | +150% | armor DR ×1.25 | YES (×2.06 @85% DR) |
| Paladin Legendary_002 | +100% | Block Chance ×1.1 | cap-only — 2nd Paladin defense→offense |
| Sorc Legendary_002 | +70% | crit-damage scalar | cap-only (Compute-with-math) |
| Barb Legendary_002 | +75% | Vulnerable damage | cap-only |
| Druid Legendary_006 | +70% | damage-vs-CC | cap-only |
| Rogue Legendary_011 | +60% | ultimate-tag damage | cap-only |
| Rogue Legendary_012 | +100% | combo points | cap-only |
| Sorc Legendary_017 | +40% | non-physical damage | cap-only |

The first draft of this module claimed Castle was the only conversion
game-wide — false, off a regex shaped to Castle. Corrected: the family is
8, the caps are extracted [data], the non-Compute values are unmodeled.

## Consequence for the OP-Paladin pitch

Armor stacking is still worth a ×2 offensive bucket on top of its defense —
genuinely good, "defense is offense" holds directionally — but it does NOT
make armor the Paladin's dominant multiplier. The OP-Paladin case rests on
Dauntless 5pc (×3.0 Zealot) + Griswold + the OP temper layer; Castle is a
×2 rider, not the headline.

## Probe manifest

- Castle power: vendor/d4data/.../Power/Paragon_Paladin_Legendary_001.pow
  (SF_2 = MIN(SF_3=1.5, SF_0=ComputeArmorDamageReduction() × SF_1=1.25))
- Sweep: Paragon_*_Legendary_*.pow files for the MIN(cap, Compute*()×f) shape
- ComputeArmorDamageReduction() is a runtime fn — bonus computed from a
  SUPPLIED armor-DR value, never guessed; cap reported as ceiling otherwise

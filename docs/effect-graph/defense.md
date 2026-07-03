# Defense axis v1 — EHP packages (issue #42)

Dated 2026-06-12, REVISED same day after PR #43 adversarial review killed
the first draft's base-DR reading and only-converter claim. Hand-pinned;
re-run probes before trusting. Module: `kb/graph/defense.py`.

## The Resolve defense system, decoded [data + web, review-corrected]

- **Base buff = +25% ARMOR while ≥1 stack** [data: the buff tooltip in our
  own pinned catalog — "Armor increased by ... while active. Direct damage
  consumes a stack" — matching owner SF_0's ternary term-for-term]. The
  first draft read this as flat DR; it is not. Armor's EHP contribution
  rides a diminishing-returns curve and is UNMODELED pending the armor
  pass. Boosters: `legendary_paladin_032` +5%;
  `Talisman_SealAffix_Legendary_Protection_02` doubles it to 50% **but
  caps Resolve at 3 stacks** [data] — an anti-synergy that guts converter
  DR and the buffer; not a free defensive upgrade.
- **Stacks are a consumable hit-buffer** [data: same tooltip]. bInfinite =
  no time decay; refresh is an engine question.
- **Stack→DR converters** (read CURRENT stacks): the broadened scan finds
  a FAMILY, not a single item — Glynn's Anvil (4.0%/Resolve at max rank
  16 [data formula; web bracket 2.5-4.0]), `Paladin_Talent_Valor_07`,
  `Spiritborn_Talent_Forest_3`, `Talisman_SetPower_Pala01_02` (per
  MINIMUM Resolve — a floor, not current stacks), plus parallel families:
  Prowess (Spirit03_02, 5%), Soul Shard demons (Warlock05_02, 8.5%),
  Grenades (Rogue03_02, 5%), Nearby-Bleeding (barb_005). First-draft
  claim "Glynn's is the only converter" REFUTED in review.
- **DR past 100% is live game behavior**: Glynn's-immortality builds are
  the post-3.0.2 meta (Glynn's DR was broken before 3.0.2 — pin: this
  whole package is post-3.0.2 only) [web: icy-veins, kami-labs, blizzard
  forums]. Phil's "almost unkillable" is not approximately the meta; it
  IS the meta.

## The honest Glynn's numbers [sim-says]

Glynn's alone at FULL 16-stack buffer: EHP ×2.78 — **a ceiling, not
sustained**: converters read current stacks and hits strip stacks, so the
EHP decays under fire (×2.78 → ×1.47 at 8 → ×1.0 at 0). The defensive
power is the COUPLING: deep buffer + converter + a generation engine that
refills faster than hits land. Same lesson as Banished Lord, defensive
edition. Stacking Valor_07 + bigger caps (web reports stack-cap inflation
to 58-72 via a masterworking interaction) is how the immortality builds
cross 100%.

Calibration path: one DR% sheet read on Phil's Paladin at known stacks.

## What defense costs the OP nucleus (corrected — the collisions are real)

| defensive piece | collides with |
|---|---|
| Glynn's Anvil | armor-slot aspect only — genuinely cheap |
| Resolve cap raisers (MaximumResolve seal, Pala01_02 set) | **the talisman seal slot (vs max-OP seal) and charm sockets (vs Banished + OP set charms)** |
| Protection_02 seal | the seal slot AND caps Resolve at 3 (self-defeating for converter builds) |
| Valor_07 / Forest_3 | skill/talent points — unmodeled |
| stack generation engine | rotation + paragon — unmodeled, the real currency |

First-draft "nearly free for an OP Paladin" was WRONG: the committed
Paladin OP scenarios spend the seal slot on the max-OP seal and the charm
sockets on the OP set — the Resolve defensive package wants both. The
trade report (iteration 2) prices exactly this.

## Archetypes recorded, unmodeled v1 (KNOWN_GAPS)

1. **Selig resource-shield**: Melted Heart + minimized life + endurant
   gloves [Phil-reported meta; his Selig-without-the-pieces test was "too
   squishy" — engine-starved]. Collisions: Melted Heart vs Banished
   amulet; gloves vs Gladiator (Rogue).
2. **Armor scaling + armor→damage conversion**: paragon territory (census
   gap #5) [Phil-tested: Castle ~100×]. Now ALSO load-bearing for the
   Resolve base buff (+25-50% armor). Iteration 3.
3. Conditional flat-DR affixes (17 attrs): census-only.

## Probe manifest

- Buff tooltip: `maxroll skills()['Spiritborn_Gorilla_Passive'].buffs[1]`
  (the tMaxStackCount=SF_1 stack buff) — armor text + stack consumption
- Converter scan: stripped descs, BOTH regexes (bracketed-formula AND
  literal-percent), phrasings per/for each/for every/per stack of, over
  affixes AND skills → 7 + 3 hits
- Glynn's roll: `2.5 + (CurrentLegendaryRank()-1) * 0.1`, maximumRank[2]=16

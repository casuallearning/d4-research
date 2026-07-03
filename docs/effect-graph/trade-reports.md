# Offense × defense trade report v1 (issue #42)

Anchor case: **Phil's own Banished→Selig drift**, both eras decomposed on
identical units. Dated 2026-06-12; all numbers [sim-says] with flags inline.

## The two builds

| | Banished era (archived spec) | Live Selig era (planner-refreshed) |
|---|---|---|
| nucleus @12 | ×25.9 | ×10.6 |
| unconditional estimate | ×69.8 | ×28.6 |
| per-Fury sword at FULL pool | ×1.9 (pool 179) | ×2.7 (pool 340 — Selig doubles) |
| full-conditions estimate | **×172** | **×92.7** |
| × Sescheron Colossal scenario | ×1204 | ×649 |
| defense | baseline | Selig shield: 75% less life, damage hits a 340 pool first at an UNRESOLVED reduction ratio + MythicUnique_01 seal |

## The honest reading

1. **At full-everything ceilings the Banished-era build models HIGHER**
   (×172 vs ×92.7): the per-Fury layer existed in both eras (same sword),
   and the old build also kept Banished's per-stack ×2.4. A transient
   mid-iteration claim that the live build was "damage-neutral-or-better"
   compared live-at-full-pool vs old-at-old-conditions — CORRECTED here.
2. **What the live build actually buys**: (a) the Selig shield — a 340-
   point absorb layer in front of a quarter-life pool (EHP value hinges
   on the unresolved 'drastically reduced' ratio: at r=75% each pool
   point eats 4 raw damage); (b) GATE HEADROOM — the doubled pool (340 vs
   179) sits far above the ≥100-Colossal and ≥50-Fury gates, so they stay
   satisfied through deeper Fury troughs, and the %ResourceGain lines
   (Selig 0.20 + ring 0.15) refill faster in percentage terms. [Honest
   correction, PR #51 review: flat Fury-on-hit is the SAME 3pc tier in
   both eras, and the old build's flat regen is actually HIGHER (16/s vs
   8/s) — the asymmetry is pool headroom + %-gain, NOT regen.] The old
   build's ×172 assumes full 179 Fury while WW drains it — a higher
   ceiling reached less often.
3. **The real trade is therefore ceilings-vs-uptime, not damage-vs-
   defense**: the live build is a lower-ceiling, higher-floor machine
   whose floor is also unkillable-adjacent. Which side wins DEPENDS ON
   the uptime distributions — playtest territory (Phil's quadrillion
   hits on the live build suggest its realized damage is fine).
4. **Slot currency table** (what each era spends): Banished-era spent the
   unique-charm socket on Banished + amulet on Starless-class; live
   spends the amulet on Melted Heart (a fire-scoped Cremator's rides
   there too — ~dead for physical WW [flagged]), the unique socket on the
   sword charm, and the SEAL on MythicUnique_01 (2-unique-charm option;
   '≤5 sockets' text vs his 6 socketed charms is an open tooltip check).

## Socket model correction [Phil-reported 2026-06-12]

The talisman has **6 TYPED sockets: 5 set + 1 unique** (the 5-vs-6 ledger
dispute resolves as 'both half right'). Consequences: a class 5pc set +
one unique charm coexist freely (the Rogue's Nilfur-vs-Banished tension
from the weekend sheet DISSOLVES); set-gated seals (Bone Breaker) cost
SET sockets; MythicUnique_01 trades the seal slot for a second UNIQUE
socket. Phil's live amulet-potency read (Tidal +6 → 10 stacks) also
CONFIRMED the ×1.5 amulet rule [Phil-tested].

## Standing guidance

- **Paladin (Zealot)**: 5× Dauntless (the ×3.0 Zealot capstone) +
  Griswold's in the unique socket; skip the 2-unique mythic route
  (×3.0 > Banished ×2.2-at-10, and the mythic also eats the seal).
- **The set-capstone pattern**: ×3.0-at-5pc class-skill mults exist on
  Nilfur (Rogue) and Dauntless (Paladin) — sweep all 40 sets queued; if
  general, 'never break the class 5pc for a charm' becomes a standing
  verdict and exceptions (Selig-style engine pairs) become the craft.
- **S14 INCOMING [web]**: Selig rework + Barb nerfs circulating in patch
  notes — this whole trade re-prices at S14; the reprice pipeline will
  diff it on patch day.

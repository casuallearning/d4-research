# Warlock: filled the data hole + theorycraft — 2026-06-13

The re-score flagged Warlock as a KB data hole (graph saw "0 set-mult families, 5 Sigil refs").
Root cause: NOT data absence — vendor/d4data has full Warlock content (216 powers, 204 affixes,
2 Talisman sets, the Sigil powers). The hole was that the scanners (tuned on the original 6
classes) didn't surface it, and there was no display-name→d4data-ID bridge. Workflow
`wf_1ea4fda4-d86` (4 mappers + theorycraft) closed it: **38/38 uniques, 17/17 set powers,
15/15 Sigil/skill powers resolved to IDs with mechanics read from the script formulas.**

## The win-condition chain (now readable) — Apocalypse Sigil-Storm
A genuine **6-term multiplicative chain** above the additive base, one of the deepest in S13:
1. **Additive base** — Sigil of Calamity 1.0× Table(34) coef + crit (Grandfather +150% CSD) + Vuln + Fire gear + **Fleshwrit's 70-90% "increased" Sigil dmg** (all SUM — confirms the corrected bucket model).
2. **[x] per-skill-tag (op-7)** — Fleshwrit ×1.7-1.9 (Sigil) × Hemat Stone ×1.2-1.3 (Occult) × set Fire/Sigil seal — separate op-7 entries, multiply, no DR.
3. **[x] Hands of the Worldbreaker ×3.4-4.0** (`Gloves_Unique_Warlock_004`, Affix_Value_1 3.4-4.0, staticValues[20] kill cap, modifies `Warlock_Doombringer`) — gated on Sigil-of-Chaos stored kills. Also grants Apocalypse the **Sigil tag** (tooltip puts the tag here, not Fleshwrit).
4. **[x] Rite of the Nameless 2pc** — ritual ramp ×1.0→×2.0 as the 60s timer nears its END (counterintuitive).
5. **[x] Rite 5pc in-sigil** — ×2.0 (×4.0 while "the Power Within" is unleashed, 6s window). Multiplier-on-multiplier capstone.
6. **[x] conditional Fire/resource layer** — Cremator's (Fire while ≥4 OP) × Aspect of Peril (≤×1.5 on Wrath spend) × Volatility bucket — small, sustained-condition gated.
7. **[x] global mythic** — Heir of Perdition (Mother's Favor ×% damage dealt).

## The cliff is REAL — but it's an UPTIME cliff, not a damage cliff
The product spikes only when **four independent gated windows overlap on one Apocalypse cast**:
Sigil-of-Chaos at 20 stored kills (Worldbreaker ×4) · Rite 2pc ramped near its 60s end (×2) ·
"Power Within" active so 5pc reads ×4 not ×2 (6s window) · ≥4 Overpower (Cremator's). Independent
timers, no shared trigger → the overlap is a **~6-second knife-edge every ~60s.** Miss it and
Apocalypse fires at ~¼ ceiling. **This is exactly why Warlock has the burst to one-shot a Pit-150
boss yet sits at 2 Pit-150 clears / best ~12:09 / bottom of the time-ranked ladder** — the dead air
between alignment windows dominates the clear. Real cliff, wrong kind for a time ladder.

## The niche edge the meta can't see (the alpha)
**Dirge of Odium (`2HAxe_Unique_Warlock_001`) + Seed of Horazon (`Amulet_Unique_Warlock_001`)** —
a **Wrath-POOL** engine: ×% damage PER POINT of Wrath (SF_3 = `Resource_Cur#Wrath × Affix_Value_1`,
~0.4-0.5%/Wrath Dirge, ~0.6-0.75%/Wrath Seed). At ~300 max Wrath (Maximum-Resource charms + Fulcrum
set MaximumWrath seal) = **×1.3-1.5 with ~100% uptime** (vs the Rite windows' ~10% uptime). The
amulet carries an explicit `AffixIsEquipped(2HAxe_Unique_Warlock_001)` cross-item gate (SF_10) —
they're **designed to combo.** The meta drops it because (a) it's a Demonology/Basic scaler that
doesn't headline Apocalypse, and (b) it costs the Hemat amulet slot. But the ladder ranks **clear
time**, and trading an unsustainable ×4 burst window for an always-on ×1.3-1.5 floor is precisely
what a time ladder rewards. **Untested structural hypothesis — needs a sim/playtest — but it's the
one route the guides structurally can't surface (they optimize peak hit; the ladder optimizes time).**

## Honest verdict
A findable multiplicative edge EXISTS (6 [x] terms deep, Worldbreaker×4 / Rite×400 is one of S13's
largest stacked products) AND Warlock is genuinely undertuned vs the field — not in tension. The
edge is peak-burst; the ladder ranks time = mobility + sustain + AoE + consistency. Warlock stays
bottom-tier until either a balance change gives the windows a shared trigger, or the build pivots to
the always-on Wrath-pool sustain route. No manufactured cliff — the cliff is real, it's just the
wrong shape for this ladder.

## Model coverage closed (the hole is filled) — and code follow-ups
- `skill_coef.py` had a validated payload set ONLY for `Barbarian_Whirlwind` → returned None for
  every Warlock power. Now have the Sigil base coefficients (Calamity 1.0×, Shadows 3.5× field,
  Summons 0.6×, Flames 0.3× Table(34)). **Follow-up: add Warlock Sigil payload sets to `_VALIDATED_PAYLOAD_SETS`.**
- `descshapes.scan_set_tier_mults()` keys only on the escaped `%[x]` regex → MISSED Warlock01's
  "up to 200% more" / "2% per stack" mults and mis-scoped (per_stack=False) the one it caught.
  **Follow-up: extend the scanner to recover bare/staticValues mults.**
- Confirmed: op-7 `Multiplicative_*_Per_Skill_Tag` (eAttr 260) + `Multiplicative_Damage_Type` Fire
  seal (eAttr 255) route multiplicative; the additive op-0 Bucketed_ twins stay additive — **the
  bucket fix holds on a class it was never tuned against.** And the "per active Sigil" token is a
  DURATION extender (`Custom_Duration_Bonus_Per_Skill_Tag`), NOT a damage [x] — a trap avoided.

## Remaining gaps
- Set-seal [x] MAGNITUDES read as 0 (GameBalance set-bonus tables not decoded offline) — structure
  confirmed multiplicative, numbers unknown → blocks an exact product calc.
- `DemonformDamage` seal (custom neg-id -2147483397, absent from attributes.json) routed ADDITIVE by
  naming default, NOT Warlock-ground-truthed — if it's secretly op-7, the Demonform route is understated. **Playtest flag.**
- Rite 2pc vs 5pc same-or-separate [x] bucket unconfirmed from data (web-tooltip "doubled" language only).
- Some Sigil rings (Ring_001/004/005/006/007) have unresolved name↔id bridges + /100-vs-power magnitude paths.
- Viability is ANTICIPATION, not playtest. The Dirge+Seed sustain route especially needs a sim before it's more than a hypothesis.
- Lunatic Bleed/Eviscerate variant (a separate DoT engine) not analyzed — if it out-clears Apocalypse, revisit "strongest build."

# Search-coverage census — what the pipeline sees vs what exists

Generated 2026-06-11 (agent-probed against vendor/d4data 3.0.3.72031 +
Maxroll catalog 3.0.2.71886) after the Tidal miss: the aspect
`legendary_necro_109` raises Maximum Overpower through a Fortify-conditioned
buff whose semantics exist ONLY in description text — a shape the scorer
doesn't detect, so the claim "only two affixes raise max OP" shipped wrong.
This census enumerates every component class and mechanic shape, and whether
the current pipeline searches it. Re-run the probes when the scorer grows a
detector; this file is hand-pinned (not regeneration-pinned) and dated.

## What IS searched

The scorer iterates all 6,127 affix files (class-filtered) and recognizes
exactly three shapes:

1. **Attribute-spec cap raisers** — `eAttribute -2147483485 (MaxStacks)` with
   `nParam → Power SNO`. **18 instances game-wide, 3 owner powers** (15×
   Resolve, 2× Overpower, 1× Ferocity). This shape is exhausted: complete
   coverage, nothing more to find.
2. **Name-bucketed payoffs** — family token in an attribute name, bucketed by
   buckets.py.
3. **Keyword-tagged mechanics** — `Keyword_*` + `snoPassivePower` →
   `tagged_mechanic` annotation; magnitude semantics earned per charm
   (2 of 551 Talisman_Charm_* affixes).

Plus: talisman set tiers/seal gates (collected), Banished-shape engines
(allowlisted: 2 of 192 matching instances), temper recipe gates, paragon
parse (never scored), item-class gates.

## The headline gaps (ranked by expected value)

| # | Gap | Size | Example catches |
|---|---|---|---|
| 1 | **Desc-shape detector missing**: 1,358 of 1,380 power-granting affixes (the entire aspect/unique universe) carry only `Affix_Value_N` roll slots; their semantics live exclusively in Maxroll desc text. Tagged mechanics whose stripped desc matches `Maximum <family>` are cap raisers being misfiled as engines. | 1,358 affixes | Tidal (+2-4 Max OP, ×2 on 2H); `Amulet_Unique_Necro_100_x2` (+4 Max OP While Healthy + Blood-Orb engine, statics [4,2]); `legendary_warlock_019_x2` (Shadowform's ONLY max raiser); `legendary_paladin_036` (Max Fervor); Ferocity raisers ×3 |
| 2 | **Skill tree outside the search space entirely** | 2,853 Maxroll skill entries | Valloch (Warlock pet): `4*(1+Pet_Potency)` Maximum Overpower — a skill-tree cap raiser |
| 3 | **192 Banished-shape statics, 2 triaged** — the allowlist is honest (shape ≠ semantics, the ×144.8 lesson) but the triage backlog is real | 190 untriaged | `Amulet_Unique_Generic_102` [200, 8] — another spend-engine candidate |
| 4 | **Set-tier bonuses collected but never classified** | 142 tiers | `Talisman_SetPower_Pala01_02` = +2 Max Resolve, live cap raiser nobody scores |
| 5 | **Paragon/glyph payoffs parsed but unscored** (562 nodes, 159 glyph powers) | — | zero MaxStacks nodes exist, but damage payoffs never enter candidates |
| 6 | **Chassis has no aspect slot** — even a detected aspect cap-raise has nowhere to live in the loadout model | — | Tidal on a 2H coexists with seal raises |

Safely ignorable (probed): PowerModifier (43, targeting flags only),
CollectiblePower (169, dead seasons; zero S13 affixes exist),
GenericSkillTree (12, mercenary trees).

## Max-stack raiser census (Overpower family, complete as of this census)

| Source | Shape | Scored today? |
|---|---|---|
| Bone Breaker seal (`Set_Generic_05_MaxOverpower`) | attr | YES |
| Legacy of the Sightless seal (`Set_Rogue_05_MaxOverpowerStacks`) | attr | YES |
| **Tidal aspect** (`legendary_necro_109`), Fortify-gated, 2H-doublable | desc/buff | NO |
| `Amulet_Unique_Necro_100_x2` (+4 While Healthy; Blood Orbs grant 2) | desc+statics | NO |
| Gladiator's Triumph (+4 OVER cap) | desc+statics | charm form only |
| Valloch skill passive (Warlock) | skill tree | NO |

Pipeline scores 2 of 6 OP raiser sources. Resolve: 15 of 18 (attr-shape dense; the desc-shaped legendary_paladin_031, the
gorilla moon skill passive, and the Pala01_02 set tier are the unscored three). Shadowform and Fervor: 0% — their only raisers are desc-shaped.

Stack-system owners reading MaxStacks#: `Overpower_Power`,
`Spiritborn_Gorilla_Passive` (Resolve), `Spiritborn_Plains_Passive`
(Ferocity), and **`Warlock_Shadowform`** — a fourth system the family axis
has never surfaced as an owner.

## Probe manifest (reproduce before trusting this file)

- MaxStacks attr census: scan `ptItemAffixAttributes[].tAttribute.eAttribute
  == -2147483485` across Affix/*.aff.json
- Powers reading `MaxStacks#`: grep Power/*.pow.json → exactly 4
- Powers carry NO attribute payloads: `grep -l '"eAttribute"' Power/*` → 0
  (buff semantics are dump-invisible; desc is the only detector)
- Banished-shape: affixes with ≥2 arStaticValues whose granted power reads
  `Affix.X."Static Value 0/1"` (mind the `\"` escaping in raw text) → 192 (PR #39 review-reproduced)
- Desc census: STRIP MARKUP FIRST (`re.sub(r'\{[^}]*\}', '', desc)`) then
  match `Maximum (Overpower|Resolve|Ferocity|Vigor|Shadowform)` over Maxroll
  affixes + skills — naive regex over raw descs returns 0 and lies.

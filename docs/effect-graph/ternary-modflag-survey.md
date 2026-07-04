# Ternary / Mod-flag / cross-ref survey (pipeline loop2 #15)

The survey that drove the payload-evaluability extension. Two populations:

1. the **grammar** the payload evaluator must parse (ternaries + Mod flags across
   the whole d4data power corpus), and
2. the **44 not-evaluable powers** in the `3.0.1 → 3.1.0` reprice census, each
   classified by what actually blocks it.

Both were generated from the live vendor clone; reproduce with
`/tmp/ternary_survey.py`-style scans (kept out of tree — one-shot census code).

---

## 1. Ternary grammar in the power corpus

Scanned all 9,867 `*.pow.json` script-formula + payload strings:

| metric | count |
|---|---|
| formulas containing `?` (a ternary) | 1,074 |
| …precedence-sensitive (an arithmetic op adjacent to `?`/`:`) | 194 |
| …nested (more than one `?`) | 77 |
| formulas containing a `Mod.*` flag | 618 |
| distinct `Mod.*` flag names | 45 |

The old evaluator had a single-ternary **regex** (`^(.+?)\?(.+?):(.+)$`) that
could not honour precedence or nesting. Two facts forced a real parser:

### Precedence: `?:` binds tighter than arithmetic, looser than comparison

The engine scopes a ternary's **condition** to the immediately-preceding
*primary* (a literal / name / call / parenthesised group / comparison of those),
NOT the surrounding arithmetic span. Proof by contradiction across the corpus —
under C precedence (`?:` loosest) these are all dead code, so the engine cannot
use it:

| formula (real) | C-precedence parse | only sane parse |
|---|---|---|
| `1 + Mod.Shapeshift_Default ? SF_15 : 0` (Boulder) | `(1+flag) ? SF_15 : 0` → always `SF_15` | `1 + (flag ? SF_15 : 0)` (+5%) |
| `5 - Mod.Upgrade2 ? SF_30 : 0` (Bash) | `(5-flag) ? SF_30 : 0` → always `SF_30` | `5 - (flag ? SF_30 : 0)` |
| `1.8 * Table(34,sLevel) * Mod.UpgradeB ? (1+SF_23) : 1` (IronMaelstrom) | `(1.8·T·flag) ? … : 1` | `1.8·T·(flag ? 1+SF_23 : 1)` |

The condition MAY still be a comparison, but only of primaries — comparisons
never cross an arithmetic operator in the corpus (`(sLevel>0) ? …`,
`CurrentWorldTier()>3 ? …` (the lone Maxroll case)). So ONE grammar serves both
the Maxroll attribute-formula corpus and the d4data power SFs.

### Branch scoping: a trailing operator ESCAPES the ternary

The BRANCHES are ALSO tight — each branch is a single operand (a primary, a
parenthesised sub-expression, or a nested ternary), NOT a full add-level
expression. A trailing `+ - * /` after a branch belongs to the ENCLOSING
arithmetic, not the branch. Ground truth is d4data's compiled RPN bytecode
(`szAttributeFormula.compiled`), decoded on five cases:

| formula (real) | compiles as |
|---|---|
| `2.3 * Mod.UpgradeC ? SF_37 : 1 * SF_13` (DoubleSwing) | `(2.3·(flag?SF_37:1))·SF_13` — false branch is just `1` |
| `SF_15 ? SF_16 : SF_2 - SF_19` (TailWhip) | `(SF_15?SF_16:SF_2) - SF_19` |
| `Mod.UpgradeC ? (SF_45*SF_21) : SF_44 * SF_21` (Upheaval) | `(flag?(SF_45·SF_21):SF_44) · SF_21` |

The Upheaval row **refutes an earlier draft of this survey**, which claimed the
false branch swallowed `SF_44 * SF_21` (add-level branches). The bytecode shows
the `* SF_21` escapes and multiplies the whole ternary — so on-upgrade the
result is `SF_45·SF_21²`, a genuine (surprising) engine behaviour, not `SF_45·SF_21`.
A compound branch is parenthesised in the corpus (`? (a*b) :`), and `(…)` still
parses a full expression, so no expressivity is lost. Implemented by recursing
each branch back at the `?:` level (not add-level), which also keeps
right-associative nested ternaries (`a?b:c?d:e`) working.

**Comparison nit (doc-only, value-identical today):** the d4data bytecode binds
`?:` *tighter* than comparison too — `SF_15 > 0 ? 1 : 0` compiles `SF_15 > (0?1:0)`
= `SF_15 > 0`, numerically identical to the `(SF_15>0)?1:0` this parser produces
(the only such d4data case). The Maxroll `CurrentWorldTier()>3?1:0` REQUIRES the
looser `(cond)?1:0` reading (else wt2 → 1, not 0), and Maxroll's JS evaluator is a
distinct compiler from Blizzard's bytecode. Since every evaluated case is
value-identical under either reading, the parser keeps the comparison-as-condition
form; noted here for the record.

Precedence tower (loosest → tightest): `+ -` → `* / %` → `?:` (condition AND
branches) → comparison → unary → primary. Implemented as a recursive-descent
desugarer in `kb/sim/formula_eval.py::_preprocess` that emits a Python
conditional expression with explicit parens. Non-ternary formulas take a
byte-identical fast path.

**Desugarer robustness:** 958 / 1,074 ternary formulas desugar and re-parse as
Python. The 116 that don't ALL carry an unresolvable external — `#`-qualified
runtime stats, `AffixIsEquipped(SNO.Affix.<name>)`, `SNO.Affix.<digit-leading>`
tokens, or malformed data (`SF_18 ? : SF_19`, `Mod.Upgrade 4`) — i.e. exactly
the not-evaluable class. They fail LOUDLY (`FormulaEvalError`), never mis-parse.

### Mod-flag population (top of 45)

`Mod.UpgradeA/B/C` (~112 each), `Mod.Upgrade1..4`, `Mod.Shapeshift_Default`
(37), `Mod.Side1..4`, class-specific (`Mod.ForestRuler_B`, `Mod.DemonForm`, …).
These are mutually-exclusive-ish skill-upgrade booleans. Design: **evaluate
per-combination** — a payload naming N flags yields 2^N variants, each TAGGED
with its assignment; the all-off baseline drives the headline and a flag that
cancels in the old/new ratio collapses (keeps the report quiet). Capped at
5 flags/payload (corpus max within one payload chain is 3); beyond → not-evaluable,
never truncated. Enumerating all 2^N over-approximates mutually-exclusive
upgrades, but tagging each keeps it honest (no assignment is silently privileged).

---

## 2. The 44 not-evaluable powers (3.0.1 → 3.1.0 census), by blocker

Classified by `payload_eval` dominant-reason on each power's payloads:

| blocker class | count | this slice resolves? |
|---|---:|---|
| both-zero placeholder (no signal, no blocker) | 21 | n/a — legitimately stays (payload formula is literally `0`) |
| mod-flag + ternary | 8 | **yes** (ternary parser + flag enumeration) |
| power cross-ref (`PowerTag.X."Script Formula N"`) | 4 | no — cross-power import, out of scope |
| affix-xref + ternary | 2 | partial — Divine_Barrage keeps `Owner.Weapon_Damage_*` |
| affix-xref (`Affix_Value_N#…`) | 2 | **yes** (affix loader) |
| power-xref + ternary | 2 | no — `GetCollectiblePowerEquippedSlotIndex` seasonal perk |
| runtime `Name#Power` stat | 2 | no — Swarm/Ritualist per-power combat bonus |
| ternary only | 1 | no — Blight's condition is a seasonal-perk function |
| all four (FrozenOrb) | 1 | no — still blocked by the seasonal-perk function |
| unknown bare identifier (`Level`) | 1 | no — genuinely unresolvable |

The 21 both-zero are placeholder payloads (`"0"`) that carry no signal — they are
"not evaluable" only in the sense of "no ratio moved", and correctly stay. The
resolvable blockers are ternary/mod-flag/affix-xref; the residue is cross-power
imports, runtime combat stats, and seasonal-perk functions — all genuinely
external, all kept not-evaluable with their term named (never-guess intact).

---

## 3. Census delta + movement trace

`kb/graph/reprice.py` payload NET, `3.0.1 → 3.1.0` (docs/effect-graph/reprice/
3.1.0.72592-from-3.0.1.md):

| | evaluable | not-evaluable | no-payload |
|---|---:|---:|---:|
| before | 66 | 44 | 86 |
| after | **76** | **34** | 86 |

10 powers moved not-evaluable → evaluable, every one traced to a capability this
slice added (values at sLevel=15, max roll; Table(34,15)=2.55):

| power | blocker resolved | evaluated | hand-check |
|---|---|---|---|
| Druid_Boulder | mod-flag + affix-xref | x1.00..x1.61 [mixed] | payload10 = 0.6·SF_0, SF_0=0.6·2.55·{1,1.05} |
| Barbarian_IronMaelstrom | ternary (precedence) | x1.00 wash | 1.8·2.55·1.75 = 8.0325 (flag on) |
| Barbarian_CalloftheAncients | ternary + mod-flag | x1.00 wash | 1.32·2.55·1.75 = 5.8905 |
| Barbarian_Leap | ternary + mod-flag | x1.00 wash | 0.55·2.55·1.2 = 1.683 |
| Druid_LightningStorm | nested ternary + 2 flags | x1.00 wash | 4 tagged combos |
| Sorcerer_BallLightning | ternary + mod-flag | x0.39..x1.00 [mixed] | 1.2·2.55/4 = 0.765 (flag off) |
| Spiritborn_Jaguar_Focus | ternary + mod-flag | x1.00..x1.50 [mixed] | 0.8·2.55·1.2 |
| Spiritborn_Jaguar_Potency | ternary + mod-flag | x1.00 wash | (UpgradeA ? …·1.3 : …)/2 |
| X1_Sorcerer_Familiar | affix-xref | x1.00 wash | 0.7·(1+Affix_Value_1#x1_unique_sorc_143)·Table |
| Amulet_Unique_Necro_102 | affix-xref (own value) | x1.00 wash | Affix_Value_1#Amulet_Unique_Necro_102 = 5 |

Many land on **wash** (x1.00): the mod-flag ternary is identical old→new, so the
payload's output did not move — "not evaluable" became "no change", a strictly
more honest verdict. Boulder / BallLightning / Jaguar_Focus carry a real ratio
range because a payload gained/changed a factor across the patch.

**Boulder caveat (honest):** the power-only reprice sees only SF_43 gaining
`* SF_0` (a coefficient multiply, ~x1.53 baseline). The affix VALUE nerf that
completes the documented sign-inversion (Amulet_Unique_Druid_100 flat 3–4 →
0.5–0.6) lives in the AFFIX file, out of the power diff's cross-file scope. The
unit fixture `test_boulder_flat_to_coeff_is_a_nerf` models the COMBINED shape.

The 34 that STAY not-evaluable keep their named reasons; the delta on the
narrower `3.0.4 → 3.1.0` patch report (3.1.0.72592.md) is 50→58 / 35→27.

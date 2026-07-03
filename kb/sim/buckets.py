"""Damage-bucket classifier for D4 attributes.

Classifies attribute names (from Maxroll's data.min.json `attributes` table)
into one of:

  additive               additive damage multiplier bucket (post-patch-1.2.0
                         this includes Critical Strike Damage, Vulnerable
                         Damage, Overpower Damage, Damage to X, Damage with X)
  multiplicative_global  separate multiplier (the [x]% aspects, set bonuses
                         that multiply your final damage)
  attack_speed           hit-rate modifier (own pool)
  crit_chance            chance to crit (changes hit composition)
  lucky_hit              proc chance modifier
  resource               main-stat / fury / mana / essence / spirit / etc.
  defensive              non-damage stats (armor, life, resists, dodge, block)
  utility                CDR, fury cost, movement, AoE size, charges, etc.
  unknown                no match — flagged so the simulator refuses to lie

Source for the bucket math: Maxroll "In-Depth Damage Guide". Real attribute
names in d4data are snake_case (e.g. `Critical_Strike_Damage_Multiplier`);
we normalize by stripping underscores before matching.
"""

from __future__ import annotations

import re

# Order matters — first matching pattern wins. Patterns run against a
# normalized form of the name (underscores stripped, case-insensitive).
#
# Coverage philosophy: when in doubt between additive and utility, prefer
# utility. Falsely classifying a non-damage stat into the damage formula
# overstates DPS; falsely dropping a real damage stat into utility under-
# states it. Under-counting fails LOUD (sim < observation), over-counting
# fails SILENT (sim looks reasonable but is wrong).
#
# Class prefixes (Barb_, Druid_, Necro_, Paladin_, Rogue_, Sorc_, Spiritborn_,
# Warlock_, Werebear_, Werewolf_) are skill-mechanic modifiers UNLESS the
# name also matches an explicit damage/armor/resource pattern below.
_RULES: list[tuple[str, re.Pattern[str]]] = [
    # ============= Sentinel skips =============
    # Affix template fields — not real stat IDs, just placeholder slots in
    # affix definitions. Map to "unknown" so they don't pollute coverage stats
    # (the aggregator filters by classify result).
    # (handled by leaving them in the unknown bucket — explicit no-op rule
    # below for documentation; actual filtering is in classify())

    # ============= Crit / Vuln / OP buckets (must precede generic Multiplicative) =============
    # D4 internal naming: "Bucketed_Multiplicative_Crit_Damage" etc. routes
    # values into the named bucket as ADDITIVE within that bucket. The bucket
    # multiplies base damage as a unit (crit_x, vuln_x, op_x in the formula),
    # but values within the bucket sum additively. Calling them "Multiplicative"
    # in the catalog name is misleading — they are NOT global mult chain entries.
    # Without this carve-out, every CSD/Vuln/OP affix would inflate the global
    # mult chain by ~5× per entry (Phil flagged 2026-05-08 calibration crisis).
    # NOTE: classify() strips underscores via _normalize before matching, so
    # patterns must match the de-underscored form (BucketedMultiplicativeCritDamage).
    #
    # Genuine "x%" GLOBAL MULTIPLIER family (op-7 in attributes.json; the
    # de-underscored name STARTS with "Multiplicative" and concerns a damage
    # type, e.g. Multiplicative_Crit_Damage_Percent / _Vulnerable_Health_Damage_
    # Bonus / _Damage_Type_Percent_Bonus / _Damage_Percent_All_From_Skills — from
    # "x%" seals/aspects). Per Maxroll's current-patch guide these are the ONLY
    # crit/vuln/damage-type/all-damage forms that are separate global multipliers;
    # the additive gear forms (Crit_Damage_Percent, and the within-op-0
    # Bucketed_Multiplicative_* family — note: those START with "Bucketed", not
    # "Multiplicative") sum into their additive pools. Must precede the
    # crit/vuln/damage bucket rules. [web:maxroll loh_3.0.3, 2026-06-13]
    ("multiplicative_global", re.compile(r"(?i)^Multiplicative.*(?:Crit|Vuln|Damage)")),
    ("crit_damage", re.compile(r"(?i)BucketedMultiplicativeCritDamage")),
    ("crit_damage", re.compile(r"(?i)CritDamage|CriticalStrikeDamage")),
    ("vulnerable_damage", re.compile(r"(?i)BucketedMultiplicativeVulnerable")),
    ("vulnerable_damage", re.compile(r"(?i)VulnerableDamage|VulnDamage")),
    # Paragon node attribute name (caught 2026-05-08 calibration pass): paragon
    # CSD/Vuln nodes use Vulnerable_Health_Damage_Bonus (additive WITHIN vuln
    # bucket), NOT generic additive damage. _normalize strips underscores.
    ("vulnerable_damage", re.compile(r"(?i)VulnerableHealthDamageBonus")),
    ("overpower_damage", re.compile(r"(?i)BucketedMultiplicativeOverpower|OverpowerDamage")),
    # DoT Damage is its own multiplier bucket per canonical LoH 3.0 damage
    # formula (corrected 2026-05-09). Was wrongly classified additive — that
    # let DoT stats saturate against the additive pool. Catches both the
    # "Bucketed_Multiplicative_DoT_Damage" attribute name and "DOT_DPS"-style
    # variants in older affixes.
    ("dot_damage", re.compile(r"(?i)BucketedMultiplicativeDoTDamage")),
    ("dot_damage", re.compile(r"(?i)DOTDPS|DOT_DPS|DoTDPS")),
    # All-Damage and Damage-Type members of the within-op-0 Bucketed family are
    # Additive Damage[+] (same as the crit/vuln members above) — standard "+X%
    # All/Fire/Cold/... Damage" gear/gem/temper stats that SUM into the additive
    # pool [web:maxroll loh_3.0.3]. Without this they fall through to the
    # unanchored Multiplicative(Damage)? substring rule below and get wrongly
    # scored as a separate global multiplier — which diverges from the graph
    # (buckets.py routes them additive) and over-counts +damage/elemental stacks
    # (e.g. Phil's WW Barb X2_DamageType_Fire). The single pattern matches both
    # BucketedMultiplicativeDamage and ...DamageType (prefix). The genuine op-7
    # twins (Multiplicative_Damage_*) are caught by the ^Multiplicative rule above.
    ("additive", re.compile(r"(?i)BucketedMultiplicativeDamage")),

    # ============= Multiplicative globals =============
    ("multiplicative_global", re.compile(r"(?i)MultDmg(Percent)?")),
    ("multiplicative_global", re.compile(r"(?i)Multiplicative(Damage)?")),
    ("multiplicative_global", re.compile(r"(?i)\bxDamage\b|DamageX(\b|Percent)")),

    # ============= Crit (chance vs damage) =============
    ("crit_chance", re.compile(r"(?i)CritChance|CriticalStrikeChance")),
    ("crit_chance", re.compile(r"(?i)CritPercentBonus")),

    # ============= Lucky hit =============
    ("lucky_hit", re.compile(r"(?i)LuckyHit")),

    # ============= Attack speed (incl. class-conditional) =============
    ("attack_speed", re.compile(r"(?i)AttackSpeed")),
    ("attack_speed", re.compile(r"(?i)CastSpeed")),  # Barb_Berserking_CastSpeed etc.

    # ============= High-priority utility/defensive (override additive catch-alls) =============
    # Names that contain "damage" or "bonus" but are NOT damage scalars:
    #   *_Duration         → utility (length of a buff window, not the buff itself)
    #   *_Proc_Chance      → utility (chance to trigger a buff, not the buff)
    #   *Reduction_From_*  → defensive (incoming-damage reduction, not outgoing-damage)
    # These must come BEFORE the additive rules below, otherwise "Damage" in
    # the name pulls them into the wrong bucket and overstates DPS silently.
    ("utility", re.compile(r"(?i)Duration\b|DurationSeconds$|BonusDuration$")),
    ("utility", re.compile(r"(?i)ProcChance$|ProcChancePercent$")),
    ("utility", re.compile(r"(?i)EffectChance|HitEffectChance|CombatEffectChance")),
    ("utility", re.compile(r"(?i)AoESizeBonus|AOESizeBonus|SkillSizeBonus")),
    ("defensive", re.compile(r"(?i)DamagePercentReductionFrom|DamageReductionFrom|ReductionFromElites|ReductionFromDotted")),

    # ============= Defensive (must precede additive) =============
    # Class-conditional armor (Druid form, Werebear/Werewolf, Paladin Arbiter, etc.)
    ("defensive", re.compile(r"(?i)Armor(Bonus|Percent)?")),
    ("defensive", re.compile(r"(?i)\bThorns\b|Thorns(Flat|Percent|Bonus)")),
    ("defensive", re.compile(r"(?i)Resistance|MaxLife|HealingReceived|DamageReduction|Toughness|Barrier|Dodge")),
    ("defensive", re.compile(r"(?i)Block(Chance|Damage|Reduction)?")),
    ("defensive", re.compile(r"(?i)BonusHealing|LifeOnHit|HealthRegeneration|HealingPercent")),
    ("defensive", re.compile(r"(?i)Fortify|FortifyGenerated|FortifyAmount|Fortified")),
    ("defensive", re.compile(r"(?i)EvadeCharges|EvadeCooldown")),
    ("defensive", re.compile(r"(?i)Hitpoints(Max|Cur|Bonus|Regen|OnHit|OnKill)")),
    ("defensive", re.compile(r"(?i)FlatHitpoints")),
    ("defensive", re.compile(r"(?i)StealHealth")),  # lifesteal

    # ============= Resource (main stat + class resources) =============
    # Core stat variants: Strength, Strength_Core, Strength_Percent_Bonus, etc.
    ("resource", re.compile(r"(?i)\b(Strength|Intelligence|Willpower|Dexterity)(Core|PercentBonus|Bonus)?\b")),
    ("resource", re.compile(r"(?i)PlusAllStats")),
    ("resource", re.compile(r"(?i)\b(MaxFury|MaxMana|MaxSpirit|MaxEnergy|MaxEssence|FuryRegen|ManaRegen|EssenceRegen|SpiritRegen|EnergyRegen)\b")),
    ("resource", re.compile(r"(?i)Resource(Generation|Gain|MaxBonus|GenerationPercent|Cost(Reduction)?|Pool|OnHit|OnKill|MaxPercent|AllPrimary|RegenPerSecond)")),
    ("resource", re.compile(r"(?i)PrimaryResource|MaxResource|FuryPerSecond")),
    ("resource", re.compile(r"(?i)CoreStats")),  # Spiritborn_CoreStats_*
    ("resource", re.compile(r"(?i)EssencePerDrain|ResourceOn(Hit|Kill|Loss|Explode)")),

    # ============= ADDITIVE — explicit damage stats =============
    # Note: CritDamage / VulnerableDamage / OverpowerDamage moved to dedicated
    # buckets above (crit_damage / vulnerable_damage / overpower_damage) since
    # they each get their own (1+x) factor in the damage formula, not summed
    # into the global additive bucket.
    ("additive", re.compile(r"(?i)DamageVs|DamageTo|Damageto")),
    ("additive", re.compile(r"(?i)CoreSkillDamage|MartialSkillDamage|BasicSkillDamage|UltimateDamage|DefensiveSkillDamage|MasteryDamage|ConjurationDamage|InvocationDamage|MacabreDamage|CompanionDamage|ShoutDamage|EarthDamage")),
    ("additive", re.compile(r"(?i)CloseDamage|DistantDamage")),
    ("additive", re.compile(r"(?i)AllStatsPercentBonus|AllStatsBonus")),
    ("additive", re.compile(r"(?i)DamagePercent|DamageBonus|AllDamage|IncreasedDamage")),
    ("additive", re.compile(r"(?i)BloodOrbPickupDamage|HealthPotionDamage")),
    # DoT and damage-type variants. NOTE: DoT-specific catches are above in
    # the dot_damage bucket section — only DoTBonus (non-damage) stays additive.
    ("additive", re.compile(r"(?i)DOTBonus")),
    ("additive", re.compile(r"(?i)BleedingDamage|BurningDamage|PoisonDamage|ShadowDamage|ColdDamage|LightningDamage|FireDamage|HolyDamage|PhysicalDamage")),
    ("additive", re.compile(r"(?i)DamageTypePercentBonus|GenericDamageFireOrCold")),
    # Per-stack / per-power additive scaling
    ("additive", re.compile(r"(?i)Bonus_Per_Power|BonusPerPower|BonusPercentPerPower")),
    ("additive", re.compile(r"(?i)Bonus_Per_Skill_Tag|BonusPerSkillTag|BonusPerStack")),
    # Class-conditional damage / debuff (must catch BEFORE the class-prefix utility rule)
    ("additive", re.compile(r"(?i)DamageTakenWhile\w+")),  # Paladin_Judgement_DamageTakenWhileJudged
    ("additive", re.compile(r"(?i)DamagePerDistance|DamageAfterStealth|DamageWhenSpending\w+")),
    ("additive", re.compile(r"(?i)WingStrikeDamage|FeastNextCastDamage")),  # explicit class skill damage
    # Double-damage / hit-twice procs (fold into additive — they multiply hit damage on activation)
    ("additive", re.compile(r"(?i)ChanceForDoubleDamage|ChanceForHitTwice")),
    # Crit damage bonus on a specific skill
    ("additive", re.compile(r"(?i)EnhancedCritBonus")),
    # Per-skill named bonuses (Hammer_Of_The_Ancients_Earthquake etc.).
    # Input is _normalize'd (underscores stripped), so match without `_`.
    ("additive", re.compile(r"(?i)Earthquake$|HammerOfTheAncients")),
    # Catch-all damage word — LAST in additive group so the more specific
    # patterns above win first.
    ("additive", re.compile(r"(?i)\bDamage\b")),

    # ============= Utility — wide net for everything else "active" =============
    # Cooldown, costs, movement, durations, AoE, charges
    ("utility", re.compile(r"(?i)Cooldown(Reduction|Percent)?|CDR")),
    ("utility", re.compile(r"(?i)MovementSpeed|MovementBonus|MoveSpeed")),
    ("utility", re.compile(r"(?i)FuryCost|EssenceCost|ManaCost|SpiritCost|EnergyCost")),
    ("utility", re.compile(r"(?i)BerserkingDuration|ExperienceBonus|PotionCapacity|PotionMaxDoses|PotionBonusHeal|PotionChargeGeneration|PotionUseGranted")),
    ("utility", re.compile(r"(?i)AoESize|AOESize|SkillSize|SkillRange|EffectRange")),
    ("utility", re.compile(r"(?i)MaxSkillCharges|SkillCharges|MaxStacks")),
    ("utility", re.compile(r"(?i)Duration(Bonus|Percent|Seconds)?")),
    # Skill / talent / rune ranks (changes skill scaling — modeled separately, not via formula)
    ("utility", re.compile(r"(?i)SkillRank(s|All|Bonus|SkillTag)?|TalentRank(s|All|Bonus)?|GenericSkillRanks")),
    # Proc chances (status effects, on-hit triggers — modeled via uptime weighting, not formula)
    ("utility", re.compile(r"(?i)ProcChance|OnHit\w*ProcChance|OnCrit\w*ProcChance|OverpowerChanceBonus")),
    ("utility", re.compile(r"(?i)CombatEffectChance|HitEffectChance|ChillBonus|ChillProgressive|ChanceForCC")),
    # Item / loot quality
    ("utility", re.compile(r"(?i)ItemFind|GoldFind|GoldPickUpRadius|ItemRefinement|ItemGrantedSkillTreeReward|IgnoreDurabilityLoss|SetItemDiscount|UniqueCharmCount|GemAttributesMultiplier")),
    # Pets
    ("utility", re.compile(r"(?i)PetHealth|PetMoveSpeed|PetTypeInheritThorns|AllPetTypesInheritThorns|PetPotency")),
    # Mount / misc utility
    ("utility", re.compile(r"(?i)MountFearReduction|EvadeMaxCharges|EvadeOverride|GenericEvadeUnhindered")),
    # Runes / talismans / season modifiers
    ("utility", re.compile(r"(?i)ConditionRuneScalar|ConditionRunicPower|TalismanSealData")),
    # Season-prefixed: S12KillStreak*, S12AprilFools* (underscores stripped by _normalize)
    ("utility", re.compile(r"(?i)^S\d+(KillStreak|AprilFools|[A-Z])")),
    # Class-prefixed skill-mechanic tweaks. Underscores stripped, so check via
    # the next-char being uppercase (camelCase boundary that the prefix attaches to).
    ("utility", re.compile(r"(?i)^(Barb|Druid|Necro|Paladin|Rogue|Sorc|Spiritborn|Warlock|Werebear|Werewolf|NecroArmy)[A-Z]")),
    # Sockets / gems
    ("utility", re.compile(r"(?i)^Socketable")),
    # On-hit proc chance variants the more specific rule above missed
    ("utility", re.compile(r"(?i)OnHit\w*Chance$|OnCrit\w*Chance$")),
    ("utility", re.compile(r"(?i)Imbuement|GrantsStealth|HitAdditionalTargets|ExtraDrainsvsBoss|BloodSurge|CorpseExplosionFear|CastWhileMoving|TemperSwap|ProjectileSpeed|BonusHeads|MaxPoisonTraps|RapidFire|ShadowClone|StunGrenade|TrapsAreCore|FrenzyChance|Aura(Potency|Enhancement)|Juggernaut|Arbiter|JudgementDamageTaken|SoarDamage|SpiritBonus|SummonConversation|TrapArmTime|UNHIDERED")),
    # Generic projectile and misc
    ("utility", re.compile(r"(?i)PercentBonusProjectiles|ProcFlatElement|ProcFlatHitpoints|ProcResourceOnHit|UBERUNIQUE")),
    # Weapon-side meta (modeled at item level, not via attribute classification)
    ("utility", re.compile(r"(?i)WeaponDamageMin|WeaponOnHit\w+Bleed")),
]


# Names that are template / metadata and should NOT be classified at all —
# returning "unknown" for them is correct (the aggregator filters by bucket).
_TEMPLATE_NAMES = re.compile(r"(?i)^Affix_(Flat_)?Value_\d+$")


def _normalize(name: str) -> str:
    """Strip underscores so patterns can match snake_case AND camelCase uniformly."""
    return name.replace("_", "")


def classify(attribute_name: str) -> str:
    """Return the bucket name for a given attribute. Returns 'unknown' on no match.

    `Affix_(Flat_)Value_N` template fields return 'unknown' deliberately —
    they're placeholder slots in affix definitions, not real stat IDs.
    """
    if not attribute_name:
        return "unknown"
    if _TEMPLATE_NAMES.match(attribute_name):
        return "unknown"
    normalized = _normalize(attribute_name)
    for bucket, pat in _RULES:
        if pat.search(normalized):
            return bucket
    return "unknown"


def classify_all(names: list[str]) -> dict[str, list[str]]:
    """Group a list of attribute names by bucket."""
    out: dict[str, list[str]] = {}
    for n in names:
        out.setdefault(classify(n), []).append(n)
    return out


def coverage_stats(names: list[str]) -> dict[str, int]:
    """Return {bucket: count} over a list of names."""
    counts: dict[str, int] = {}
    for n in names:
        b = classify(n)
        counts[b] = counts.get(b, 0) + 1
    return counts

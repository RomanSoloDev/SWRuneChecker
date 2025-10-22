from rune import *
from startup import *

role_stat_weights = {
    "support": {"SPD": 1.2, "HP%": 1, "DEF%": 1, "HP": 0.7, "DEF": 0.7},
    "accuracy_support": {"SPD": 1.2, "HP%": 1, "DEF%": 1, "Accuracy": 0.9, "HP": 0.7},
    "bruiser": {"SPD": 1.2, "HP": 0.7, "HP%": 1, "DEF%": 1, "ATK%": 1, "CRI Rate": 1.2},
    "nuker": {"SPD": 1.2, "CRI Rate": 1.2, "ATK%": 1, "CRI Dmg": 0.9, "ATK": 0.7},
}

stat_weights = {
    "HP%": 1,
    "ATK%": 1,
    "DEF%": 1,
    "SPD": 1.2,
    "CRI Rate": 1.2,
    "CRI Dmg": 0.9,
    "Resistance": 0.9,
    "Accuracy": 0.9,
    "HP": 0.7,
    "ATK": 0.7,
    "DEF": 0.7,
}

gem_values = {
    "HP%": 11,
    "ATK%": 11,
    "DEF%": 11,
    "SPD": 8,
    "CRI Rate": 7,
    "CRI Dmg": 8,
    "Resistance": 9,
    "Accuracy": 9,
    "HP": 500,
    "ATK": 35,
    "DEF": 35,
}

grindable_gem_values = {
    "HP%": 7,
    "ATK%": 7,
    "DEF%": 7,
    "SPD": 4,
    "HP": 500,
    "ATK": 35,
    "DEF": 35,
}

def infer_role_from_substats(rune):
    matched_roles = []
    rune_stats = [stats[sub[0]] for sub in rune.secondary]
    for role, weights in role_stat_weights.items():
        role_stats = list(weights.keys())
        matches = sum(1 for stat in role_stats if stat in rune_stats)
        if matches >= 3:
            matched_roles.append(role)
    return matched_roles


def simulate_gem(rune, slot_invalid_substats):
    if not should_check_gem_efficiency:
        return None, 0

    candidates = []
    main_stat_type = stats[rune.primary[0]]
    innate_type = stats[rune.prefix[0]] if rune.prefix[0] != 0 else None
    existing_substats = [stats[sub[0]] for sub in rune.secondary]

    for stat in gem_values.keys():
        if stat != main_stat_type and stat != innate_type and stat not in existing_substats and stat not in slot_invalid_substats.get(rune.slot_id, []):
            candidates.append(stat)

    if not candidates:
        return None, 0

    roles = infer_role_from_substats(rune)
    gem_stat = None
    if roles:
        role_scores = {}
        for candidate in candidates:
            max_score = 0
            for role in roles:
                weight = role_stat_weights[role].get(candidate, 0)
                max_score = max(max_score, weight * gem_values[candidate])
            role_scores[candidate] = max_score
        gem_stat = max(role_scores, key=role_scores.get)
        efficiency_bonus = 1
    else:
        gem_scores = {stat: stat_weights.get(stat, 1) * gem_values[stat] for stat in candidates}
        gem_stat = max(gem_scores, key=gem_scores.get)
        efficiency_bonus = 0

    if gem_stat in grindable_gem_values:
        gem_val = max(grindable_gem_values[gem_stat], gem_values[gem_stat])
    else:
        gem_val = gem_values[gem_stat]

    return gem_stat, gem_val

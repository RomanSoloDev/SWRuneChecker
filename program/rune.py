import json

from startup import *
from id import *
from gem import simulate_gem

runes = []


class Rune:
    class SortValues:
        def __init__(self, quality, is_ancient, reverse_slot_no, reverse_set):
            self.quality = quality
            self.is_ancient = is_ancient
            self.reverse_slot_no = reverse_slot_no
            self.reverse_set = reverse_set

    def __init__(
        self,
        id,
        slot_id,
        set_id,
        level,
        extra,
        sell_value,
        primary,
        prefix,
        secondary,
        sort_values,
    ):
        self.id = id
        self.slot_id = slot_id
        self.set_id = set_id
        self.level = level
        self.extra = extra
        self.sell_value = sell_value
        self.primary = primary
        self.prefix = prefix
        self.secondary = secondary
        self.sort_values = sort_values

    def display(self):
        output = "ID          : " + str(self.id) + "\n"
        output += "Slot Number : " + str(self.slot_id) + "\n"
        output += "Set         : " + sets[self.set_id] + " (" + str(self.set_id) + ")" + "\n"
        output += "Power Level : +" + str(self.level) + "\n"
        output += "Rune Rarity : " + rarities[self.extra] + " (" + str(self.extra) + ")" + "\n"
        output += "Sell Value  : " + str(self.sell_value) + "\n"
        output += "Primary     : " + stats[self.primary[0]] + "> " + str(self.primary[1]) + "\n"
        output += (
            "Prexfix     : "
            + stats[self.prefix[0]]
            + ("" if self.prefix[0] == 0 else ("> " + str(self.prefix[1])))
            + "\n"
        )
        substat_string = ""
        count = 0
        for substat in self.secondary:
            separator = " | "
            if count == len(self.secondary) - 1:
                separator = ""
            substat_string += (
                stats[substat[0]]
                + "> "
                + str(substat[1])
                + " + "
                + str(substat[3])
                + (" (G)" if substat[2] == 1 else "")
                + separator
            )
            count += 1
        output += "Substats    : " + substat_string + "\n"
        output += "---------------------------------------------------------------------------------------------\n"
        return output


def populate_runes(rune):
    if should_ignore_fight and sets[rune["set_id"]] == "Fight":
        return

    quality = rune["extra"]
    if rune["extra"] == 13:
        quality = 3
    elif rune["extra"] == 14:
        quality = 4
    elif rune["extra"] == 15:
        quality = 5

    is_ancient = False
    if rune["extra"] == 13 or rune["extra"] == 14 or rune["extra"] == 15:
        is_ancient = True

    reverse_slot_no = 7 - rune["slot_no"]

    reverse_set = 0
    if rune["set_id"] >= 1 and rune["set_id"] <= 8:
        reverse_set = 26 - rune["set_id"]
    elif rune["set_id"] >= 10 and rune["set_id"] <= 11:
        reverse_set = 27 - rune["set_id"]
    elif rune["set_id"] >= 13 and rune["set_id"] <= 15:
        reverse_set = 28 - rune["set_id"]
    elif rune["set_id"] >= 16 and rune["set_id"] <= 17:
        reverse_set = 27 - rune["set_id"]
    elif rune["set_id"] >= 18 and rune["set_id"] <= 25:
        reverse_set = 26 - rune["set_id"]

    sort_values = Rune.SortValues(quality, is_ancient, reverse_slot_no, reverse_set)
    runes.append(
        Rune(
            rune["rune_id"],
            rune["slot_no"],
            rune["set_id"],
            rune["upgrade_curr"],
            rune["extra"],
            rune["sell_value"],
            rune["pri_eff"],
            rune["prefix_eff"],
            rune["sec_eff"],
            sort_values,
        )
    )


def sort_runes(rune):
    return (
        rune.sort_values.reverse_slot_no,
        rune.sort_values.quality,
        rune.sort_values.is_ancient,
        rune.sort_values.reverse_set,
        rune.level,
        rune.id,
    )


def json_to_array(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        data = json.load(file)
    for record in data:
        if record == "runes":
            for rune in data[record]:
                populate_runes(rune)
        elif record == "unit_list":
            for unit in data[record]:
                if unit["runes"] == []:
                    continue
                for rune in unit["runes"]:
                    populate_runes(rune)
    return sorted(runes, key=sort_runes, reverse=True)


def output(runes):
    output = "---------------------------------------------------------------------------------------------\n"
    for rune in runes:
        output += rune.display()
    file = open("output.txt", "w")
    file.write(output)
    file.close()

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

natural_max_values = {
    "HP%": 8,
    "ATK%": 8,
    "DEF%": 8,
    "SPD": 4,
    "CRI Rate": 9,
    "CRI Dmg": 7,
    "Resistance": 9,
    "Accuracy": 9,
    "HP": 375,
    "ATK": 40,
    "DEF": 40,
}

slot_invalid_substats = {
    1: ["DEF", "DEF%", "ATK"],
    3: ["ATK", "ATK%", "DEF"],
    5: ["HP"],
}

def should_keep(rune):
    total_stats = 0
    max_stats = 0

    if rune.level < 9:
        return True
    if should_check_gem_efficiency:
        gem_stat, gem_val = simulate_gem(rune, slot_invalid_substats)
        gem_eff_str = ""
        if gem_stat:
            gem_eff = round(gem_val * stat_weights[gem_stat])
            total_stats += gem_eff
            max_stats += gem_eff
    else:
        gem_stat = None
        gem_val = 0

    for stat in rune.secondary:
        stat_type = stats[stat[0]]
        base_value = stat[1]
        if stat_type == "HP%":
            total_stats += base_value
            max_stats += 40
            if base_value >= hp_percent_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "ATK%":
            total_stats += base_value
            max_stats += 40
            if base_value >= atk_percent_sets[sets[rune.set_id]]:
                return True
        elif stat == "DEF%":
            total_stats += base_value
            max_stats += 40
            if base_value >= def_percent_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "SPD":
            total_stats += round(base_value * 1.2)
            max_stats += 30
            if base_value >= spd_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "CRI Rate":
            total_stats += round(base_value * 1.2)
            max_stats += 30
            if base_value >= crit_rate_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "CRI Dmg":
            total_stats += round(base_value * 0.9)
            max_stats += 35
            if base_value >= crit_dmg_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "Resistance":
            total_stats += round(base_value * 0.9)
            max_stats += 40
            if base_value >= resistance_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "Accuracy":
            total_stats += round(base_value * 0.9)
            max_stats += 40
            if base_value >= accuracy_sets[sets[rune.set_id]]:
                return True
        elif stat_type == "HP":
            total_stats += round(((base_value / 11000) * 100) * 0.7)
            max_stats += 40
        elif stat_type == "ATK":
            total_stats += round(((base_value / 750) * 100) * 0.7)
            max_stats += 40
        elif stat_type == "DEF":
            total_stats += round(((base_value / 650) * 100) * 0.7)
            max_stats += 40

    innate_type = stats[rune.prefix[0]]
    innate_value = rune.prefix[1]
    if innate_type == "HP":
        innate_value = round((innate_value / 11000) * 100)
    elif innate_type == "ATK":
        innate_value = round((innate_value / 750) * 100)
    elif innate_type == "DEF":
        innate_value = round((innate_value / 650) * 100)
    total_stats += innate_value

    efficiency = total_stats / max_stats
    efficiency = round(efficiency * 100)
    if should_check_combination_efficiency:
        for combination in combination_sets[sets[rune.set_id]]:
            if (
                stats[rune.secondary[0][0]] in combination
                and stats[rune.secondary[1][0]] in combination
                and stats[rune.secondary[2][0]] in combination
                and stats[rune.secondary[3][0]] in combination
            ):
                efficiency += 1
                break

    if rune.slot_id == 1 or rune.slot_id == 3 or rune.slot_id == 5:
        if efficiency >= 36:
            return True
    else:
        if efficiency >= 32:
            return True

    deleted_rune = ""
    for stat in rune.secondary:
        deleted_rune += " | " + stats[stat[0]] + "> " + str(stat[1]) + " + " + str(stat[3])
    print(str(efficiency) + deleted_rune)
    return False

import sys
import glob

should_ignore_fight = True
should_check_gem_efficiency = True
should_check_combination_efficiency = False
for arg in sys.argv:
    if arg == "--ignore-fight=on":
        should_ignore_fight = True
    if arg == "--ignore-fight=off":
        should_ignore_fight = False
    if arg == "--check-gem-efficiency=on":
        should_check_gem_efficiency = True
    if arg == "--check-gem-efficiency=off":
        should_check_gem_efficiency = False
    if arg == "--check-combination-efficiency=on":
        should_check_combination_efficiency = True
    if arg == "--check-combination-efficiency=off":
        should_check_combination_efficiency = False

files = glob.glob("user/*.json")
if len(files) != 1:
    print("Found " + str(len(files)) + " json files, there should be one.")
    exit()
file = files[0]

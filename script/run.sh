#!/bin/bash

IGNORE_FIGHT="--ignore-fight=off"
CHECK_GEM_EFFICIENCY="--check-gem-efficiency=on"
COMBINATION_EFFICIENCY="--check-combination-efficiency=on"

python program/main.py $IGNORE_FIGHT $CHECK_GEM_EFFICIENCY $COMBINATION_EFFICIENCY

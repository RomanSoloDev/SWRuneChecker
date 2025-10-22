from rune import *


def main():
    sorted_runes = json_to_array(file)
    output(sorted_runes)

    try:
        keep_count = 0
        delete_count = 0
        previous_was_kept = True
        for rune in sorted_runes:
            if previous_was_kept:
                if should_keep(rune):
                    keep_count += 1
                    previous_was_kept = True
                else:
                    delete_count += 1
                    previous_was_kept = False
            else:
                if should_keep(rune):
                    input("Keep: " + str(keep_count) + " | Delete: " + str(delete_count) + "\n")
                    keep_count = 0
                    delete_count = 0
                    previous_was_kept = True
                    if not (rune == sorted_runes[-1]):
                        keep_count += 1
                else:
                    delete_count += 1
                    previous_was_kept = False
            if rune == sorted_runes[-1]:
                input("Keep: " + str(keep_count) + " | Delete: " + str(delete_count) + "\n")
                keep_count = 0
                delete_count = 0
                previous_was_kept = True
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

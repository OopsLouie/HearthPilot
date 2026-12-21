"""Run with the HearthPilot repository on PYTHONPATH. No model or game needed."""
from pathlib import Path

from client.power_log_parser import PowerLogTracker


def snapshots(lines):
    tracker = PowerLogTracker()
    reading_options = False
    for line in lines:
        if reading_options and "GameState.DebugPrintOptions()" not in line:
            yield tracker
        tracker.feed_line(line)
        reading_options = "GameState.DebugPrintOptions()" in line
    if reading_options:
        yield tracker


def main():
    lines = Path(__file__).with_name("Power.log").read_text(encoding="utf-8").splitlines()
    seen = []
    incorrect = []
    count = 0
    for tracker in snapshots(lines):
        req = tracker.build_advise_request()
        if not req or not req["isOwnTurn"]:
            continue
        count += 1
        if tracker.options_id not in (49, 50, 51, 52):
            continue
        card = next(m for m in req["ownBoard"] if m["entityId"] == 176)
        entries = tracker.option_entries[("POWER", 176)]
        assert req["turn"] == 12 and card["cardId"] == "BE_850t"
        assert card["rush"] and card["attacksThisTurn"] == 0 and card["numTurnsInPlay"] == 0
        assert entries == [("NONE", {18, 137, 139, 144})]
        seen.append(tracker.options_id)
        print("T12 options", tracker.options_id, "targets", sorted(entries[0][1]),
              "exhausted", card["exhausted"])
        if card["exhausted"]:
            incorrect.append(tracker.options_id)
    print("Own-turn snapshots", count)
    assert count == 42 and seen == [49, 50, 51, 52], seen
    assert not incorrect, f"Legal Rush attacks marked exhausted in {incorrect}"


if __name__ == "__main__":
    main()

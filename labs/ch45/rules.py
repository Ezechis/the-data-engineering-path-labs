"""What must be so before anything is rented. A rule says what is wrong, or it says nothing."""

HOME = {"af-south-1"}                                                 # Cape Town. Mrs Ogbonna has said yes to it, and to nothing else
LONGEST = 30                                                          # minutes that a computer may stand about before it goes off


def broken(name: str, thing: dict) -> list[str]:
    """Return every rule that one thing breaks."""
    kind, tags = name.split(".")[0], thing.get("tags", {})
    if kind == "budget":
        return []
    checks = [
        (not {"bought_for", "owner"} - tags.keys(), "nobody has written down what it is for, and who answers for it"),
        (thing.get("region") in HOME, f"it would lie in {thing.get('region')}, and nobody has said yes to that"),
        (not thing.get("public"), "anybody in the world could read it"),
        (kind != "computer" or thing.get("off_after_minutes", 10**6) <= LONGEST, f"it does not go off by itself within {LONGEST} minutes"),
        (kind != "warehouse" or "most_gigabytes_a_day" in thing, "it has no limit for a day"),
    ]
    return [what for good, what in checks if not good]

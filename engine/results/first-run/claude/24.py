DAY = 144


def controller(obs, memory):
    """Warm air whenever the load allows it. The load that counts is the one that is about to come."""
    seen = memory.setdefault("load", [])
    seen.append(obs["it_load"])
    # If the last day went like the one before, the next half hour will be like yesterday's. If not, expect the worst.
    coming = 1.0
    if len(seen) > 2 * DAY and max(abs(a - b) for a, b in zip(seen[-DAY:], seen[-2 * DAY:-DAY])) < 0.02:
        coming = max(seen[-DAY - 1:-DAY + 3])
    warmest = 27.0 - 8.8 * coming
    # Outdoor air does the work alone while it is cool and dry: then, as cold as it comes. Past 17 °C, warm air again.
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0 or obs["outdoor_temp"] > 17.0:
        air = warmest
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 5.0
    return {"room": 27.0, "water": water, "air": min(air, warmest)}

def controller(obs, memory):
    # Very cold air is not free: moving it is, but below some point the fans are already at their minimum.
    warmest = 24.5 - 6.2 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 14.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 26.0 + obs["it_load"], "water": 10.0, "air": min(air, warmest)}

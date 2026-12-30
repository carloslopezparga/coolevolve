def controller(obs, memory):
    # The same, but with outdoor air shut out by its humidity there is nothing to follow: then, warm.
    warmest = 22.0 - 3.3 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 27.0, "water": 10.0, "air": min(air, warmest)}

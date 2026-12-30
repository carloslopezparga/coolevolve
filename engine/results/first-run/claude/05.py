def controller(obs, memory):
    # With dry air the evaporative coolers get below the outdoor temperature: follow the wet bulb, not the dry one.
    warmest = 22.5 - 4.1 * obs["it_load"]
    dryness = obs["outdoor_temp"] - obs["outdoor_dewpoint"]
    air = max(obs["outdoor_temp"] + 1.0 - 0.2 * dryness, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 27.0, "water": 10.0, "air": min(air, warmest)}

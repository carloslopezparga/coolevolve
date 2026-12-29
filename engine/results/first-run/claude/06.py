def controller(obs, memory):
    # Warmer at night, when the load is low and the fans have room to spare.
    warmest = 24.5 - 6.2 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 27.0, "water": 10.0, "air": min(air, warmest)}

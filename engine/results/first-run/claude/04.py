def controller(obs, memory):
    # Air as warm as the fans can hold, unless outdoor air can do the work alone: then as cold as it comes.
    warmest = 22.5 - 4.1 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 27.0, "water": 10.0, "air": min(air, warmest)}

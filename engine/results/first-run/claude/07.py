def controller(obs, memory):
    # The same with colder water: does the chiller care?
    warmest = 22.5 - 4.1 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    return {"room": 27.0, "water": 7.0, "air": min(air, warmest)}

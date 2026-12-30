def controller(obs, memory):
    # A load that can only go up needs somewhere to go: at low load the rooms wait half a degree cooler.
    warmest = 24.5 - 6.2 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    room = 26.0 + obs["it_load"]
    return {"room": room, "water": 10.0, "air": min(air, warmest)}

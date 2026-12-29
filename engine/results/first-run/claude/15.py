def controller(obs, memory):
    air = max(obs["outdoor_temp"] + 2.5, 12.5)
    if obs["outdoor_dewpoint"] > 13.0 or air > 18.2:
        air = 18.2
    return {"room": 27.0, "water": 10.0, "air": air}

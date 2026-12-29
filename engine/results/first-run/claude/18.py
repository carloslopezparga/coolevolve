def controller(obs, memory):
    # When it is freezing, is warmer air better for the tower that has to be kept from freezing?
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0 or air > 18.2:
        air = 18.2
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 6.0
    if obs["outdoor_temp"] < 2.0:
        water = 5.0
    return {"room": 27.0, "water": water, "air": air}

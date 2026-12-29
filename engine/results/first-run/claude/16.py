def controller(obs, memory):
    # The economiser shuts at a dew point of 13.5 °C, not at 13: until then, outdoor air.
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.5 or air > 18.2:
        air = 18.2
    water = 10.0 if obs["outdoor_temp"] < 16.0 else 5.0
    return {"room": 27.0, "water": water, "air": air}

def controller(obs, memory):
    # A slope instead of a step: less air to move the colder it is.
    air = min(max(12.0, 5.5 + 0.8 * obs["outdoor_temp"]), 18.2)
    if obs["outdoor_dewpoint"] > 13.0:
        air = 18.2
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 6.0
    return {"room": 27.0, "water": water, "air": air}

def controller(obs, memory):
    # How close to the outdoor air? The evaporative coolers take off some of it.
    air = max(obs["outdoor_temp"], 13.0)
    if obs["outdoor_dewpoint"] > 13.0 or air > 18.2:
        air = 18.2
    return {"room": 27.0, "water": 10.0, "air": air}

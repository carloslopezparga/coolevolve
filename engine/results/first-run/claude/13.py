def controller(obs, memory):
    # Colder water when the chiller works hard anyway, so that the pump moves less of it.
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0 or air > 18.2:
        air = 18.2
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 6.0
    return {"room": 27.0, "water": water, "air": air}

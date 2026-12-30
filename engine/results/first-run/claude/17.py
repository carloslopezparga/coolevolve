def controller(obs, memory):
    # Mild and dry: the coolers alone reach the air that is asked for, if it is not asked to be colder than the wet bulb.
    t, dew = obs["outdoor_temp"], obs["outdoor_dewpoint"]
    air = max(t + 1.0, 12.5)
    if dew > 13.0 or air > 18.2:
        air = 18.2
    water = 10.0 if t < 18.0 else 5.0
    room = 27.0
    return {"room": room, "water": water, "air": air}

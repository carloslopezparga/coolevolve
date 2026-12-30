def controller(obs, memory):
    # Cold outside: the air is free, so it goes out cold and the fans move less of it.
    # Mild or warm: as warm as the fans can hold, which depends on the load.
    warmest = 22.0 - 3.3 * obs["it_load"]
    air = min(max(obs["outdoor_temp"] + 2.0, 13.0), warmest)
    return {"room": 27.0, "water": 10.0, "air": air}

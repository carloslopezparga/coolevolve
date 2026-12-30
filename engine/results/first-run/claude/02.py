def controller(obs, memory):
    warmest = 22.0 - 3.3 * obs["it_load"]
    air = min(max(obs["outdoor_temp"], 12.0), warmest)
    return {"room": 27.0, "water": 10.0, "air": air}

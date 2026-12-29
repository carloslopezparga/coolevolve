def controller(obs, memory):
    # Between 12 and 18 °C outside, is it better to follow the outdoor air closer?
    warmest = 24.5 - 6.2 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 2.0, 13.5)
    if obs["outdoor_dewpoint"] > 12.0:
        air = warmest
    return {"room": 26.0 + obs["it_load"], "water": 10.0, "air": min(air, warmest)}

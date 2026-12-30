def controller(obs, memory):
    # Outdoor air when it is dry enough; if not, warm air: the fans cost less than the chiller.
    warmest = 24.0 - 5.7 * obs["it_load"]
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0:
        air = warmest
    hottest = max(obs["east_temp"], obs["west_temp"])
    if hottest > 26.95:
        warmest -= 2.0
    return {"room": 26.6 + 0.4 * obs["it_load"], "water": 10.0, "air": min(air, warmest)}

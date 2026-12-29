def controller(obs, memory):
    """The winner without its memory. Outdoor air while it is cool and dry; if not, the warmest that holds at full load."""
    out = obs["outdoor_temp"]
    dp = obs["outdoor_dewpoint"]
    air = max(out + 1.5, 12.0)
    if dp > 12.5 or air > 18.2:
        air = 18.2
    water = 5.0
    if out < 18:
        water = 10.0
    return {"room": 27.0, "water": water, "air": air}

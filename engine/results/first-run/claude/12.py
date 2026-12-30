def controller(obs, memory):
    # The load can jump to the top in one step, and the rooms follow it at once: the air has to be ready before.
    # 18.2 °C is the warmest that holds 27 °C at full load with the fans at their most.
    air = max(obs["outdoor_temp"] + 1.0, 12.5)
    if obs["outdoor_dewpoint"] > 13.0 or air > 18.2:
        air = 18.2
    return {"room": 27.0, "water": 10.0, "air": air}

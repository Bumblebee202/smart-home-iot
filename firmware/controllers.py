import config as c

def heating(previous, temperature, occupied):
    if temperature is None:
        return False
    target = c.COMFORT if occupied else c.ECO
    if temperature <= target - c.HYST:
        return True
    if temperature >= target + c.HYST:
        return False
    return previous

def lighting(previous, lux, occupied):
    if not occupied or lux is None or lux >= c.LIGHT_OFF:
        return False
    if lux <= c.LIGHT_ON:
        return True
    return previous

def power(heat, light):
    return 5 + 1500 * int(heat) + 15 * int(light)

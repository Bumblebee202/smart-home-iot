"""Reproducible synthetic telemetry, not measured sensor data."""
from datetime import datetime, timedelta, timezone
from math import pi, sin
from random import Random


def generate(count=60, interval_s=60, seed=42):
    rng = Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    indoor = 20.0
    heating = False
    lighting = False
    energy = 0.0
    for i in range(count):
        hour = ((i * interval_s) / 3600) % 24
        outdoor = 5 + 5 * sin(2 * pi * (hour - 6) / 24)
        lux = max(0.0, 600 * sin(pi * (hour - 6) / 12)) if 6 <= hour <= 18 else 0.0
        motion = 1 if 7 <= hour < 9 or 18 <= hour < 23 else 0
        target = 22 if motion else 18
        if indoor <= target - 0.5:
            heating = True
        elif indoor >= target + 0.5:
            heating = False
        if not motion or lux >= 350:
            lighting = False
        elif lux <= 250:
            lighting = True
        power = 5 + (1500 if heating else 0) + (15 if lighting else 0)
        energy += power * interval_s / 3_600_000
        # Illustrative first-order heat model, calibrated later.
        indoor += interval_s * ((1500 if heating else 0) - 100 * (indoor - outdoor)) / 8_000_000
        noisy = indoor + rng.gauss(0, 0.15)
        if i > 0 and i % 29 == 0:
            noisy = None
        elif i > 0 and i % 41 == 0:
            noisy = 150.0
        yield {
            "timestamp": (start + timedelta(seconds=i * interval_s)).isoformat(),
            "indoor_temperature": round(noisy, 3) if noisy is not None else None,
            "outdoor_temperature": round(outdoor, 3),
            "illuminance": round(lux, 2),
            "motion_detected": motion,
            "heating_enabled": int(heating),
            "lighting_enabled": int(lighting),
            "power_w": power,
            "energy_kwh": round(energy, 6),
            "source": "synthetic",
        }

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'firmware'))
from controllers import heating, lighting, power

def thermal_step(t, outside, heat):
    return t + 60 * (1500 * heat - 65 * (t - outside)) / 2_000_000

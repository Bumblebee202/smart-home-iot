from machine import Pin, ADC
import onewire, ds18x20
import time

class Sensors:
    def __init__(self):
        
        self.buses = [ds18x20.DS18X20(onewire.OneWire(Pin(p))) for p in (4, 19)]
        self.roms = [bus.scan() for bus in self.buses]
        self.adc = ADC(Pin(34))
        self.adc.atten(ADC.ATTN_11DB)
        self.pir = Pin(27, Pin.IN)

    def read(self):
        ready = []
        for bus, roms in zip(self.buses, self.roms):
            try:
                if roms:
                    bus.convert_temp()
                    ready.append(True)
                else:
                    ready.append(False)
            except Exception:
                ready.append(False)
        time.sleep_ms(750)
        temps = []
        for bus, roms, ok in zip(self.buses, self.roms, ready):
            try:
                v = bus.read_temp(roms[0]) if ok else None
                temps.append(v if v is not None and -55 <= v <= 125 else None)
            except Exception:
                temps.append(None)
                
        ratio = self.adc.read_u16() / 65535
        ratio = max(0.0001, min(0.9999, ratio))
        resistance = 10000 * ratio / (1 - ratio)
        lux = 10 * (50000 / resistance) ** (1 / 0.7)
        return temps[0], temps[1], round(lux, 1), bool(self.pir.value())

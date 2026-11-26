from experiment.model import heating, lighting, power

def test_lighting_hysteresis():
    state=False
    for lux, expected in [(100,True),(300,True),(500,False),(300,False),(200,True)]:
        state=lighting(state,lux,True)
        assert state==expected

def test_heating_hysteresis():
    state=False
    for temp,expected in [(20,True),(22,True),(23,False),(22,False),(21,True)]:
        state=heating(state,temp,True)
        assert state==expected

def test_absence():
    assert not lighting(True,100,False)
    assert not heating(True,20,False)
    assert power(True,True)==1520

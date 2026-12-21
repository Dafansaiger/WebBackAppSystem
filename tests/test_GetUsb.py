from BackApp.GetUSB import GetDevicesUSB

def test_GetDevicesUSB():
    assert bool(GetDevicesUSB())
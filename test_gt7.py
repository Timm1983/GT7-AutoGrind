import gt7 as g
from unittest.mock import patch
im=g.Image.new('L',(64,24),100)
step=[[0,0,160,60],[100]*1536,13]
assert g.matches(im,im)
assert not g.matches(im,g.Image.new('L',im.size,0))
with patch.object(g,'u',create=True) as backend, patch.object(g,'wait'),patch.object(g,'key') as keys,patch.object(g,'capture',return_value=im):
    backend.GetAsyncKeyState.return_value = 0
    g.detect(step,1,True)
    assert [x.args for x in keys.call_args_list]==[(38,True),(38,False),(13,True),(13,False)]
    keys.reset_mock()
    with patch.object(g,'capture',return_value=g.Image.new('L',im.size,0)),patch.object(g,'clock',side_effect=[0,0,0,0,2]):
        try: g.detect(step,1,True)
        except SystemExit: pass
        else: raise AssertionError
    assert [x.args for x in keys.call_args_list]==[(38,True),(38,False)]
for name in ("chiaki.exe", "Chiaki-NG.exe", "chiaki4deck.exe"):
    assert g.supported_client(name, "PS5 - Stream")
assert g.supported_client("RemotePlay.exe", "PS Remote Play")
assert not g.supported_client("browser.exe", "Chiaki-ng")
assert not g.supported_client("", "")
with patch.object(g, "tap") as taps:
    g.input_test()
    assert [x.args for x in taps.call_args_list] == [(38, 2), (39, .3)]

from unittest.mock import Mock
with patch.object(g,"direct_drive") as drive, patch.object(g,"tap") as taps, patch.object(g,"wait"):
    g.direct_run(2400, 1)
    assert [x.args for x in taps.call_args_list] == [(13,)]
    drive.assert_called_once_with(2400)
    taps.reset_mock()
    g.direct_run(2400, 2)
    assert [x.args[0] for x in taps.call_args_list] == [13]*7+[39,13,13]

win = Mock()
win.GetAsyncKeyState.return_value = 0
with patch.object(g,"u",win,create=True), patch.object(g,"check"), patch.object(g,"key") as keys, patch.object(g,"wait"), patch.object(g,"tap") as taps:
    with patch.object(g,"clock",side_effect=[0,0,3,3,3,2400]):
        g.direct_drive(2400)
    taps.assert_called_once_with(39,.065)
    assert [x.args for x in keys.call_args_list] == [(38,True),(38,False)]
    win.GetAsyncKeyState.side_effect = [32768,0]
    g.direct_drive(2400)
    assert keys.call_args.args == (38,False)
    with patch.object(g,"check",side_effect=SystemExit):
        try: g.direct_drive(2400)
        except SystemExit: pass
        else: raise AssertionError
    assert keys.call_args.args == (38,False)
with patch("builtins.input",side_effect=["","0","2"]):
    assert g.number("Test",2400,14400)==2400
    assert g.number("Test",1,100)==2
with patch.object(g,"u",win,create=True), patch.object(g,"clock") as now, patch.object(g,"tap") as taps, patch.object(g,"steering_ms",30):
    win.GetAsyncKeyState.side_effect = lambda vk: 0
    now.return_value = 0
    steering = g.Steering()
    now.return_value = 12
    steering.update()
    taps.assert_called_once_with(37,.03)
    now.return_value = 13
    steering.update()
    assert taps.call_count == 1
    def press(code):
        win.GetAsyncKeyState.side_effect = lambda vk: 32768 if vk == code else 0
        steering.update()
    press(0x77)
    press(0x77)
    assert g.steering_ms == 40
    press(0x76)
    assert g.steering_ms == 30
    press(0x78)
    assert g.steering_ms == 0
    press(0x76)
    taps.assert_called_with(39,.01)
print('OK')

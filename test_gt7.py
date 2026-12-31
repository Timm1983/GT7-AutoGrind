import gt7 as g
from unittest.mock import patch
im=g.Image.new('L',(64,24),100)
step=[[0,0,160,60],[100]*1536,13]
assert g.matches(im,im)
assert not g.matches(im,g.Image.new('L',im.size,0))
with patch.object(g,'wait'),patch.object(g,'key') as keys,patch.object(g,'capture',return_value=im):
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
print('OK')

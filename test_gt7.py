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
print('OK')

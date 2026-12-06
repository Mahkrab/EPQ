"""Send WM_DELETE_WINDOW to this sequential campaign's Maelstrom X11 window."""
import ctypes as C
import sys
x=C.CDLL('libX11.so.6');U=C.c_ulong;P=C.c_void_p
x.XOpenDisplay.restype=P;x.XDefaultRootWindow.argtypes=[P];x.XDefaultRootWindow.restype=U
x.XQueryTree.argtypes=[P,U,C.POINTER(U),C.POINTER(U),C.POINTER(C.POINTER(U)),C.POINTER(C.c_uint)]
x.XFetchName.argtypes=[P,U,C.POINTER(C.c_char_p)];x.XInternAtom.argtypes=[P,C.c_char_p,C.c_int];x.XInternAtom.restype=U
x.XFree.argtypes=[P];x.XCloseDisplay.argtypes=[P];x.XFlush.argtypes=[P]
class Data(C.Union):_fields_=[('b',C.c_char*20),('s',C.c_short*10),('l',C.c_long*5)]
class Client(C.Structure):_fields_=[('type',C.c_int),('serial',U),('send_event',C.c_int),('display',P),('window',U),('message_type',U),('format',C.c_int),('data',Data)]
class Event(C.Union):_fields_=[('client',Client),('pad',C.c_long*24)]
x.XSendEvent.argtypes=[P,U,C.c_int,C.c_long,C.POINTER(Event)]
d=x.XOpenDisplay(None)
if not d:raise RuntimeError('no X11 display')
def find(w):
 name=C.c_char_p();x.XFetchName(d,w,C.byref(name));text=name.value.decode(errors='replace') if name.value else ''
 if name:x.XFree(C.cast(name,P))
 if text.startswith('Maelstrom'):return [w]
 root=U();parent=U();children=C.POINTER(U)();count=C.c_uint();found=[]
 if x.XQueryTree(d,w,C.byref(root),C.byref(parent),C.byref(children),C.byref(count)):
  for i in range(count.value):found.extend(find(children[i]))
  if children:x.XFree(children)
 return found
windows=find(x.XDefaultRootWindow(d))
if '--probe' in sys.argv:
 if len(windows)!=1:x.XCloseDisplay(d);sys.exit(2 if not windows else 3)
 root=U();xx=C.c_int();yy=C.c_int();width=C.c_uint();height=C.c_uint();border=C.c_uint();depth=C.c_uint()
 x.XGetGeometry.argtypes=[P,U,C.POINTER(U),C.POINTER(C.c_int),C.POINTER(C.c_int),C.POINTER(C.c_uint),C.POINTER(C.c_uint),C.POINTER(C.c_uint),C.POINTER(C.c_uint)]
 assert x.XGetGeometry(d,windows[0],C.byref(root),C.byref(xx),C.byref(yy),C.byref(width),C.byref(height),C.byref(border),C.byref(depth))
 print('window',windows[0],'drawable',width.value,height.value);x.XCloseDisplay(d);sys.exit(0)
if len(windows)!=1:raise RuntimeError(f'expected one Maelstrom window, got {windows}')
e=Event();e.client.type=33;e.client.display=d;e.client.window=windows[0];e.client.message_type=x.XInternAtom(d,b'WM_PROTOCOLS',0);e.client.format=32;e.client.data.l[0]=x.XInternAtom(d,b'WM_DELETE_WINDOW',0);e.client.data.l[1]=0
assert x.XSendEvent(d,windows[0],False,0,C.byref(e));x.XFlush(d);x.XCloseDisplay(d);print('normal close sent',windows[0])

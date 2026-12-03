import ctypes
import time
from ctypes import POINTER, Structure, Union, byref, c_char_p, c_int, c_long, c_ubyte, c_uint, c_ulong, c_void_p

from core.processes import linux_table, tree_of


class ClientMessage(Structure):
    _fields_ = [("type", c_int), ("serial", c_ulong), ("send_event", c_int), ("display", c_void_p),
                ("window", c_ulong), ("message_type", c_ulong), ("format", c_int), ("data", c_long * 5)]


class Event(Union):
    _fields_ = [("xclient", ClientMessage), ("pad", c_long * 24)]


def library():
    x = ctypes.CDLL("libX11.so.6")
    x.XOpenDisplay.restype, x.XOpenDisplay.argtypes = c_void_p, [c_char_p]
    x.XDefaultRootWindow.restype, x.XDefaultRootWindow.argtypes = c_ulong, [c_void_p]
    x.XInternAtom.restype, x.XInternAtom.argtypes = c_ulong, [c_void_p, c_char_p, c_int]
    x.XGetWindowProperty.argtypes = [c_void_p, c_ulong, c_ulong, c_long, c_long, c_int, c_ulong, POINTER(c_ulong),
                                     POINTER(c_int), POINTER(c_ulong), POINTER(c_ulong), POINTER(POINTER(c_ubyte))]
    x.XSendEvent.argtypes = [c_void_p, c_ulong, c_int, c_long, POINTER(Event)]
    x.XFree.argtypes, x.XFlush.argtypes, x.XCloseDisplay.argtypes = [c_void_p], [c_void_p], [c_void_p]
    return x


def numbers(x, display, window, name):
    kind, size, count, rest = c_ulong(), c_int(), c_ulong(), c_ulong()
    data = POINTER(c_ubyte)()
    if x.XGetWindowProperty(display, window, x.XInternAtom(display, name.encode(), 0), 0, 4096, 0, 0, byref(kind),
                            byref(size), byref(count), byref(rest), byref(data)) or not data:
        return []
    found = list(ctypes.cast(data, POINTER(c_ulong))[:count.value]) if size.value == 32 else []
    x.XFree(data)
    return found


def send(x, display, window, message):
    name, values = message
    event = Event()
    event.xclient.type, event.xclient.window, event.xclient.format = 33, window, 32
    event.xclient.message_type = x.XInternAtom(display, name.encode(), 0)
    event.xclient.data[:len(values)] = values
    x.XSendEvent(display, x.XDefaultRootWindow(display), 0, (1 << 19) | (1 << 20), byref(event))


def move_to_desktop(pid, desktop, seconds=15):
    x = library()
    display = x.XOpenDisplay(None)
    if not display:
        return "no X display: window left on the workspace shown now"
    try:
        root = x.XDefaultRootWindow(display)
        count = (numbers(x, display, root, "_NET_NUMBER_OF_DESKTOPS") or [1])[0]
        if desktop >= count:
            return f"workspace {desktop} missing, {count} exist (0 = first): window left on the workspace shown now"
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            family = set(tree_of(pid, linux_table(())))
            windows = [window for window in numbers(x, display, root, "_NET_CLIENT_LIST")
                       if set(numbers(x, display, window, "_NET_WM_PID")) & family]
            if windows:
                shown = numbers(x, display, root, "_NET_CURRENT_DESKTOP")
                for window in windows:
                    send(x, display, window, ("_NET_WM_DESKTOP", [desktop, 2]))
                x.XFlush(display)
                time.sleep(1)
                if shown and numbers(x, display, root, "_NET_CURRENT_DESKTOP") != shown:
                    send(x, display, root, ("_NET_CURRENT_DESKTOP", [shown[0], 0]))
                    x.XFlush(display)
                return f"window moved to workspace {desktop} (0 = first)"
            time.sleep(0.5)
        return "window not found within the wait, left on the workspace shown now"
    finally:
        x.XCloseDisplay(display)

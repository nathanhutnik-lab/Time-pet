import ctypes 
import os
from ctypes import wintypes
ctypes.windll.shcore.SetProcessDpiAwareness(1)
user32 = ctypes.windll.user32
dwmapi = ctypes.windll.dwmapi
PROCHAZENI = ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)

def najdi_okna():
    # viditelna okna jako vlevo nahore... nejvissi je prvni
    vysledek = []

    def projdi(hwnd, _):
        h = wintypes.HWND(hwnd)
        if not user32.IsWindowVisible(h) or user32.IsIconic(h):
            return True
        if user32.GetWindowTextLengthW(h) == 0:
            return True
        if user32.GetWindowLongW(h,-20)& 0x20:
            return True
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(h,ctypes.byref(pid))
        if pid.value == os.getpid():
            return True
        skryte = wintypes.DWORD()
        dwmapi.DwmGetWindowAttribute(h,14,ctypes.byref(skryte),4)
        if skryte.value:
            return True
        r=wintypes.RECT()
        if dwmapi.DwmGetWindowAttribute(h, 9,ctypes.byref(r),ctypes.sizeof(r)) == 0:
            vysledek.append((r.left,r.top,r.right,r.bottom))
        return True

    user32.EnumWindows(PROCHAZENI(projdi),0)
    return vysledek

def podlaha():
    #horni okraj hlavního panelu
    r = wintypes.RECT()
    user32.SystemParametersInfoW(0x30,0,ctypes.byref(r),0)
    return r.bottom
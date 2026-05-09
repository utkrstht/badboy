import ctypes
from ctypes import wintypes
import threading
import queue

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_SYSKEYDOWN = 0x0104

user32 = ctypes.WinDLL('user32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

class KeyboardInterceptor:
    def __init__(self):
        self.hooked = False
        self.intercepting = False  
        self.hook_id = None
        self.event_queue = queue.Queue()
        self._thread = None
        self.bypass_window_title = "badboy!"
        self._callback = None

    def _low_level_handler(self, nCode, wParam, lParam):
        if nCode >= 0:
            if self.intercepting:
                buffer = ctypes.create_unicode_buffer(512)
                hwnd = user32.GetForegroundWindow()
                user32.GetWindowTextW(hwnd, buffer, ctypes.sizeof(buffer))
                
                if buffer.value == self.bypass_window_title:
                    user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
                    user32.CallNextHookEx.restype = ctypes.c_longlong
                    return user32.CallNextHookEx(self.hook_id, nCode, wParam, lParam)
                
                return 1
        
        user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
        user32.CallNextHookEx.restype = ctypes.c_longlong
        
        return user32.CallNextHookEx(self.hook_id, nCode, wParam, lParam)

    def _set_hook(self):
        CMPPROC = ctypes.WINFUNCTYPE(ctypes.c_longlong, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)
        self._callback = CMPPROC(self._low_level_handler)
        
        h_mod = 0
        
        user32.SetWindowsHookExW.argtypes = [ctypes.c_int, CMPPROC, wintypes.HINSTANCE, wintypes.DWORD]
        user32.SetWindowsHookExW.restype = wintypes.HHOOK
        
        self.hook_id = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._callback, h_mod, 0)
        
        if not self.hook_id:
            h_mod = kernel32.GetModuleHandleW(None)
            self.hook_id = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._callback, h_mod, 0)
            
        if not self.hook_id:
            print(f"badboy! hook error: {ctypes.get_last_error()}")
            return

        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) != 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def start(self):
        if not self.hooked:
            self._thread = threading.Thread(target=self._set_hook, daemon=True)
            self._thread.start()
            self.hooked = True

    def set_intercept(self, status):
        self.intercepting = status

    def stop(self):
        if self.hook_id:
            user32.UnhookWindowsHookEx(self.hook_id)
            self.hooked = False

interceptor = KeyboardInterceptor()

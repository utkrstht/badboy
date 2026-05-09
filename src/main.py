import time
import threading
import queue
import ctypes
from pynput import keyboard
from gui import BadBoyGUI
from interceptor import interceptor
from logic import TypingDetector
from hardware import DeviceManager
from hid_monitor import HIDSpecificMonitor

user32 = ctypes.WinDLL('user32', use_last_error=True)

class ProtectionService:
    def __init__(self):
        self.detector = TypingDetector(wpm_threshold=1800)
        self.quarantine_active = False
        self.quarantine_end_time = 0
        self.buffered_keys = []
        self.service_running = True
        self.gui_queue = queue.Queue()
        
        self.hardware_manager = DeviceManager(self.on_hardware_alert)
        self.hardware_manager.start_monitoring()
        
        self.hid_monitor = HIDSpecificMonitor(self.on_evilkitty_alert)
        self.hid_monitor.start_monitoring()
        
        interceptor.start()

    def on_hardware_alert(self, device_id, event_type="CONNECTED"):
        if event_type == "CONNECTED":
            print(f"untrusted device connected: {device_id}")
            self.trigger_quarantine(mode="DEVICE")

    def on_evilkitty_alert(self, details):
        print(f"untrusted hid input: {details}")
        self.trigger_quarantine(mode="BEHAVIOR")

    def start_monitoring(self):
        print("badboy! is active")
        listener_thread = threading.Thread(target=self._run_listener, daemon=True)
        listener_thread.start()
        
        threading.Thread(target=self._network_monitor, daemon=True).start()
        
        while self.service_running:
            try:
                gui_task = self.gui_queue.get(timeout=0.1)
                if gui_task == "QUARANTINE_DEVICE":
                    self._run_gui(mode="DEVICE")
                elif gui_task == "QUARANTINE_BEHAVIOR":
                    self._run_gui(mode="BEHAVIOR")
                elif gui_task == "PERMANENT":
                    self._run_permanent_gui()
            except queue.Empty:
                pass
            except Exception as e:
                print(f"badboy! loop error: {e}")

    def _network_monitor(self):
        while self.service_running:
            if not self.quarantine_active and self.hardware_manager.untrusted_active:
                if self.detector.scan_for_evilkitty(self.buffered_keys):
                    print("malicious payload executing, quarantining")
                    self.lockdown_permanent()
            time.sleep(0.5)

    def _run_listener(self):
        with keyboard.Listener(on_press=self._on_press) as listener:
            listener.join()

    def _on_press(self, key):
        if not self.service_running:
            return False

        if key == keyboard.Key.page_down:
            print("test trigger activated")
            self.trigger_quarantine(mode="DEVICE")
            return

        if not self.quarantine_active:
            if self.hardware_manager.untrusted_active:
                if self.detector.on_keystroke():
                    print("suspicious behaviour detected, triggering quarantine")
                    self.trigger_quarantine(mode="BEHAVIOR")
            else:
                self.detector.reset()
        else:
            try:
                char = key.char
                if char:
                    self.buffered_keys.append(char)
            except AttributeError:
                if key == keyboard.Key.cmd:
                    self.buffered_keys.append("[WIN]")
                elif key == keyboard.Key.enter:
                    self.buffered_keys.append("[ENTER]")

            if time.time() > self.quarantine_end_time:
                self.process_quarantine_results()

    def trigger_quarantine(self, mode="DEVICE"):
        self.quarantine_active = True
        self.quarantine_end_time = time.time() + 10 
        interceptor.set_intercept(True)
        self.buffered_keys = []
        if mode == "DEVICE":
            self.gui_queue.put("QUARANTINE_DEVICE")
        else:
            self.gui_queue.put("QUARANTINE_BEHAVIOR")

    def _run_gui(self, mode="DEVICE"):
        gui = BadBoyGUI(self, mode=mode)
        gui.mainloop()

    def process_quarantine_results(self):
        if self.quarantine_active:
            if self.detector.scan_for_evilkitty(self.buffered_keys):
                print("malicious payload executing, quarantining")
                self.lockdown_permanent()
            else:
                self.quarantine_active = False
                interceptor.set_intercept(False)
                self.detector.reset()

    def lockdown_permanent(self):
        print("PERMANENT LOCKDOWN ACTIVATED")
        self.gui_queue.put("PERMANENT")
        import subprocess
        subprocess.run(["powershell", "Get-NetAdapter | Disable-NetAdapter -Confirm:$false"], capture_output=True)
        user32.BlockInput(True)

    def _run_permanent_gui(self):
        gui = BadBoyGUI(self, verification_needed=False)
        gui.mainloop()

if __name__ == "__main__":
    service = ProtectionService()
    service.start_monitoring()

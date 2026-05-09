import wmi
import threading
import time

class DeviceManager:
    def __init__(self, on_new_device_callback):
        self.on_new_device = on_new_device_callback
        c = wmi.WMI()
        self.trusted_device_ids = {k.DeviceID for k in c.Win32_Keyboard()}
        self.untrusted_active = False 
        self.running = True
        
    def _watcher(self):
        import pythoncom
        pythoncom.CoInitialize()
        
        try:
            c = wmi.WMI()
            watcher = c.Win32_Keyboard.watch_for("operation")
            while self.running:
                try:
                    event = watcher(timeout_ms=2000)
                    device = event
                    device_id = device.DeviceID
                    
                    if event.Path_.Class == "__InstanceCreationEvent":
                        if device_id not in self.trusted_device_ids:
                            print(f"untrusted device: {device_id}")
                            self.untrusted_active = True
                            self.on_new_device(device_id, "CONNECTED")
                    
                    elif event.Path_.Class == "__InstanceDeletionEvent":
                        if device_id not in self.trusted_device_ids:
                            print(f"device removed: {device_id}")
                            current_ids = {k.DeviceID for k in c.Win32_Keyboard()}
                            untrusted_remaining = current_ids - self.trusted_device_ids
                            self.untrusted_active = len(untrusted_remaining) > 0

                except wmi.x_wmi_timed_out:
                    continue
                except Exception as e:
                    print(f"badboy! wmi error: {e}")
                    break
        finally:
            pythoncom.CoUninitialize()

    def start_monitoring(self):
        print(f"badboy! trusted devices: {len(self.trusted_device_ids)}")
        watcher_thread = threading.Thread(target=self._watcher, daemon=True)
        watcher_thread.start()

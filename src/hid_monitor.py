import hid
import threading
import queue
import time

class HIDSpecificMonitor:
    def __init__(self, on_evilkitty_keystroke_callback):
        self.on_evilkitty = on_evilkitty_keystroke_callback
        self.running = True
        self.monitored_devices = {} 
        self.trusted_vids_pids = set() 
        self._initialize_trusted_baseline()

    def _initialize_trusted_baseline(self):
        for device in hid.enumerate():
            vid = device['vendor_id']
            pid = device['product_id']
            self.trusted_vids_pids.add((vid, pid))
        print(f"badboy! baseline: {len(self.trusted_vids_pids)}")

    def start_monitoring(self):
        threading.Thread(target=self._scan_and_listen_loop, daemon=True).start()

    def _scan_and_listen_loop(self):
        while self.running:
            for device_info in hid.enumerate():
                vid = device_info['vendor_id']
                pid = device_info['product_id']
                path = device_info['path']
                
                if (vid, pid) not in self.trusted_vids_pids and path not in self.monitored_devices:
                    print(f"untrusted hid: {device_info['product_string']}")
                    try:
                        h = hid.device()
                        h.open_path(path)
                        h.set_nonblocking(True)
                        self.monitored_devices[path] = h
                        threading.Thread(target=self._read_device_raw, args=(path, h), daemon=True).start()
                    except Exception as e:
                        print(f"badboy! hid error: {e}")

            time.sleep(2) 

    def _read_device_raw(self, path, device_obj):
        print(f"monitoring {path}")
        while self.running and path in self.monitored_devices:
            try:
                report = device_obj.read(64) 
                if report:
                    self.on_evilkitty(f"untrusted input: {path}")
            except Exception:
                del self.monitored_devices[path]
                break
            time.sleep(0.01)

    def stop(self):
        self.running = False
        for h in self.monitored_devices.values():
            h.close()

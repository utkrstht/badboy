from collections import deque
import time

class TypingDetector:
    def __init__(self, wpm_threshold=1800, max_samples=100):
        self.wpm_threshold = wpm_threshold
        self.keystroke_times = deque(maxlen=max_samples)
        self.last_key_time = None
        self.is_human_possible = True
        self.suspended = False

    def on_keystroke(self):
        if self.suspended:
            return False
            
        now = time.time()
        
        if self.last_key_time is not None:
            delta = now - self.last_key_time
            self.keystroke_times.append(delta)
            
            if delta < 0.002:  
                return True
                
            if len(self.keystroke_times) >= 25:
                avg_delta = sum(self.keystroke_times) / len(self.keystroke_times)
                wpm = (1 / avg_delta) * 12
                if wpm > self.wpm_threshold:
                    return True

            if len(self.keystroke_times) >= 15:
                unique_deltas = set([round(d, 6) for d in self.keystroke_times])
                if len(unique_deltas) == 1 and delta < 0.1: 
                    return True
                
        self.last_key_time = now
        return False

    def reset(self):
        self.keystroke_times.clear()
        self.last_key_time = None
        self.suspended = False

    def suspend(self):
        self.suspended = True

    def scan_for_evilkitty(self, buffer):
        evilkitty_keywords = [
            "powershell", "cmd.exe", "invoke-webrequest", "iwr", "rm -rf", "format c:",
            "[win]r", "curl", "wget", "cmd ", "sh ", "bash ", ".exe", ".ps1", ".vbs",
            "net user", "net localgroup", "taskkill", "reg add"
        ]
        full_string = "".join(buffer).lower()
        for kw in evilkitty_keywords:
            if kw in full_string:
                return True
        return False

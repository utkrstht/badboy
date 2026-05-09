import webview
import random
import string
import os

class BadBoyAPI:
    def __init__(self, service_ref):
        self.service = service_ref
        self.window = None
        self.verification_needed = True
        self.current_code = "".join(random.choices(string.ascii_uppercase + string.digits, k=10))

    def verify(self, code):
        if not self.verification_needed:
            return

        if code.strip().upper() == self.current_code:
            self.service.quarantine_active = False
            self.window.destroy()
        else:
            self.window.evaluate_js("setStatus('IO.SYS ERROR: REPEAT COMMAND', '#ff5555'); clearInput();")

class BadBoyGUI:
    def __init__(self, service_ref, verification_needed=True, mode="DEVICE"):
        self.api = BadBoyAPI(service_ref)
        self.api.verification_needed = verification_needed
        self.mode = mode
        
        html_path = os.path.join(os.path.dirname(__file__), "ui", "index.html")

        self.window = webview.create_window(
            'badboy!', 
            url=html_path,
            width=600,
            height=400,
            frameless=True,
            on_top=True,
            js_api=self.api,
            transparent=True,
            background_color='#000000'
        )
        self.api.window = self.window

    def mainloop(self):
        # Once the window is ready, set the challenge code
        def on_loaded():
            if self.api.verification_needed:
                # Set textual content based on the trigger mode
                if self.mode == "BEHAVIOR":
                    self.window.evaluate_js("document.getElementById('header').innerText = 'SUSPICIOUS BEHAVIOR DETECTED';")
                    self.window.evaluate_js("document.querySelector('.challenge-box').innerText = 'Malicious/Suspicious behaviour has been detected! Please enter the challenge phrase below.';")
                else:
                    self.window.evaluate_js("document.getElementById('header').innerText = 'NEW DEVICE DETECTED';")
                    self.window.evaluate_js("document.querySelector('.challenge-box').innerText = 'A new HID device has been detected, please enter the challenge phrase below.';")
                
                self.window.evaluate_js(f"setChallenge('{self.api.current_code}')")
            else:
                self.window.evaluate_js("document.getElementById('challenge-section').style.display='none';")
                self.window.evaluate_js("document.getElementById('status').innerText = 'INPUT DEVICE NEUTRALIZED';")
                self.window.evaluate_js("document.getElementById('header').innerText = 'DISCONNECTED';")

        # start takes the load callback and needs to be in its own thread or called as the main loop
        webview.start(on_loaded, gui='qt')

    def set_status(self, text, color="white"):
        # This is used by the main service, but with webview we handle state differently
        pass


# badboy!
badboy is a protection service against malicious USB keyboards (USB rubberduckies, hackduckies)

## how it works
it listens for new device connections, when you connect a new device, it puts it into a quarantine where all keystrokes are intercepted.
if it detects any malicious keywords or activity, it blocks all keystrokes and does not let the keyboard execute it's payload.

## how to use
first, clone the repository:  
`git clone https://github.com/utkrstht/badboy.git`

then, cd into the repository:  
`cd badboy/`

then, install the dependencies:  
`pip install -r requirements.txt`

then, run the service:
`cd src/ && python main.py`

currently you need to re-run the service every logon


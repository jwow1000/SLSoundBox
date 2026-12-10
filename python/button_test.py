from gpiozero import Button
from signal import pause

button = Button(17, pull_up=True, bounce_time=0.05)

button.when_pressed = lambda: print("PRESSED")
button.when_released = lambda: print("RELEASED")

print("Waiting for button...")
pause()

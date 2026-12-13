
from gpiozero import Button, LED
import socket
import subprocess

# GPIO setup
button = Button(17, pull_up=True, bounce_time=0.05, hold_time=5, hold_repeat=False)
light = LED(13)

# UDP: send button events to Pure Data
pd_out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
PD_HOST = "127.0.0.1"
PD_PORT = 8001

# UDP: receive light commands from Pure Data
pd_in = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
pd_in.bind(("0.0.0.0", 8002))

long_press_detected = False

def button_pressed():
    global long_press_detected
    long_press_detected = False

def button_released():
    if not long_press_detected:
        send_button(1)
        send_button(0)

def button_held():
    global long_press_detected
    long_press_detected = True
    shutdown_pi()

def shutdown_pi():
    print("long press detected, Shutting Down!!")
    light.on()
    subprocess.Popen([
        "sudo", "-n", 
        "/usr/sbin/shutdown", "-h", "now"
    ])

def send_button(value):
    message = f"button {value}".encode()
    pd_out.sendto(message, (PD_HOST, PD_PORT))
    print(f"Button: {value}")


def set_light(value):
    value = int(float(value.rstrip(";")))

    if value > 0:
        light.on()
        print("Light ON")
    else:
        light.off()
        print("Light OFF")


# Button callbacks
button.when_pressed = button_pressed
button.when_released = button_released
button.when_held = button_held

print("Button + LED bridge running")
print("Listening for LED commands on UDP port 8002")

try:
    while True:
        data, addr = pd_in.recvfrom(1024)

        message = data.decode().strip()
        parts = message.split()

        print(f"Received: {message}")

        # Expected messages: light 1 or light 0
        if len(parts) == 2 and parts[0] == "light":
            try:
                set_light(parts[1])
            except ValueError:
                print("Invalid light value")

except KeyboardInterrupt:
    print("\nShutting down")

finally:
    light.off()
    button.close()
    light.close()
    pd_in.close()
    pd_out.close()

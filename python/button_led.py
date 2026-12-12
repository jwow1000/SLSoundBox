
from gpiozero import Button, PWMLED
import socket

# GPIO setup
button = Button(17, pull_up=True, bounce_time=0.05)
light = PWMLED(13, frequency=2000)

# UDP: send button events to Pure Data
pd_out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
PD_HOST = "127.0.0.1"
PD_PORT = 8001

# UDP: receive light commands from Pure Data
pd_in = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
pd_in.bind(("0.0.0.0", 8002))


def send_button(value):
    message = f"button {value}".encode()
    pd_out.sendto(message, (PD_HOST, PD_PORT))
    print(f"Button: {value}")


def set_light_brightness(value):
    value = max(0, min(100, int(float(value.rstrip(";")))))
    light.value = value / 100.0
    print(f"Light brightness: {value}%")


# Button callbacks
button.when_pressed = lambda: send_button(1)
button.when_released = lambda: send_button(0)

print("Button + LED bridge running")
print("Listening for LED commands on UDP port 8002")

try:
    while True:
        data, addr = pd_in.recvfrom(1024)

        message = data.decode().strip()
        parts = message.split()

        print(f"Received: {message}")

        # Expected message: light 50
        if len(parts) == 2 and parts[0] == "light":
            try:
                set_light_brightness(parts[1])
            except ValueError:
                print("Invalid brightness value")

except KeyboardInterrupt:
    print("\nShutting down")

finally:
    light.off()
    button.close()
    light.close()
    pd_in.close()
    pd_out.close()

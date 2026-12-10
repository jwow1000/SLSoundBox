
from gpiozero import Button
from signal import pause
import socket

# UDP destination: Pure Data
UDP_IP = "127.0.0.1"
UDP_PORT = 8001

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

button = Button(17, pull_up=True, bounce_time=0.05)

def send_message(value):
    message = f"button {value};".encode()
    sock.sendto(message, (UDP_IP, UDP_PORT))
    print(f"Sent: button {value}")

button.when_pressed = lambda: send_message(1)
button.when_released = lambda: send_message(0)

print(f"Button bridge running → {UDP_IP}:{UDP_PORT}")
pause()

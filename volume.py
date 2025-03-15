import RPi.GPIO as GPIO
import os

# GPIO Pin Setup for Volume Control
VOLUME_UP_PIN = 16
VOLUME_DOWN_PIN = 26

# Initial volume level
volume = 100

# Set up GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(VOLUME_UP_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(VOLUME_DOWN_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Function to Set Volume
def set_volume(vol):
    global volume
    volume = max(0, min(100, vol))  # Limit volume between 0 and 100
    os.system(f"amixer -q -M sset Speaker {volume}%")
    print(f"Volume set to {volume}%")

    # Play a sample sound to test the volume change
    #os.system("aplay /usr/share/sounds/alsa/Front_Center.wav")

# Callback Functions for GPIO Interrupts
def volume_increase(channel):
    global volume
    volume += 10  # Increase
    set_volume(volume)

def volume_decrease(channel):
    global volume
    volume -= 10  # Decrease
    set_volume(volume)

# Event Detection for Volume
GPIO.add_event_detect(VOLUME_UP_PIN, GPIO.RISING, callback=volume_increase, bouncetime=50)
GPIO.add_event_detect(VOLUME_DOWN_PIN, GPIO.RISING, callback=volume_decrease, bouncetime=50)



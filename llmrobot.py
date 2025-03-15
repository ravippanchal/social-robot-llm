import os
import Chat1
import volume
import threading
import serial
import queue
import sys
import RPi.GPIO as GPIO


# Thread-safe queue for state changes
state_queue = queue.Queue()

# Set initial volume
os.system(f"amixer -q -M sset Speaker {100}%")

# UART Setup
ser = serial.Serial('/dev/ttyAMA0', baudrate=9600, timeout=1)

# GPIO Setup for Start Button
START_BUTTON_PIN = 23
GPIO.setup(START_BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP) 
def start_button_pressed(channel):
    print("Start button pressed! Sending FSM to START_STATE.")
    state_queue.put("START")  # Pushing state change to queue
GPIO.add_event_detect(START_BUTTON_PIN, GPIO.FALLING, callback=start_button_pressed, bouncetime=300)


# States
class State:
    START_STATE = "START"
    CONVERSATION = "CONVERSATION"
    KILL = "KILL"
    IDLE = "IDLE"

def uart_listener():
    """Listens for UART messages and updates the state queue"""
    while True:
        if ser.in_waiting:
            message = ser.readline().decode().strip()
            print(f"Received UART Message: {message}")
            
            if message in (State.KILL, State.START_STATE):
                state_queue.put(message)  # Push state change to queue

# Start UART listener in a separate thread
uart_thread = threading.Thread(target=uart_listener, daemon=True)
uart_thread.start()

def uart_write(message):
    ser.write(message.encode())  # Send the FLAG
    print(f"Sent: {message}")

def update_state():
    """Check queue for new state and return it if available"""
    if not state_queue.empty():
        new_state = state_queue.get()
        print(f"FSM detected state change to: {new_state}")
        return new_state
    return None

def start_state():
    print("Entering START_STATE")
    
    fileName = "output.mp3"
    file  = Chat1.Path(fileName)
    if (file.is_file()):
        os.remove(fileName)

    greeting = "Hello, I'm a chatbot at Cal Poly. How are you doing today?"
    print(greeting)
    uart_write('HAPPY')
    fileName = Chat1.TextSpeech.text_to_speech(greeting)
    uart_write("TALKING")
    Chat1.TextSpeech.playFile(fileName)

    return State.CONVERSATION 

def conversation_state():
    print("Entering conversation")

    chat = Chat1.GeminiModel.setup()
    i = 0
    while(True):
        #print("Enter text: ")
        if (new_state := update_state()): return new_state
        text = Chat1.TextSpeech.speech_to_text()
        uart_write("LISTENING")
        i += 1
        if text[0] != '':
            break
        if i >3:
            text = "done"
            uart_write('KILL')
            return State.KILL

    print(text)
    prompt = f"<user><{text}>";

    while(True):

        print(prompt)
        if (("done" in prompt.lower())):
            uart_write('KILL')
            return State.KILL

        ############################# Response Processing #############################

        response = Chat1.GeminiModel.llm(prompt, chat)
        print(response) #debugging
        resp_list = response.split(',', 1)

        if (resp_list[0] == 'new'):
            emotion = "THINKING"
            print(emotion)
            uart_write(emotion)

            prompt, results = Chat1.newResp(response)

        elif resp_list[0] == 'same':
            emotion = "HAPPY"
            print(emotion)
            uart_write(emotion)

            print(resp_list[1])
            audio = resp_list[1]

            fileName = Chat1.TextSpeech.text_to_speech(audio)
            # Plays audio file and then removes it
            uart_write("TALKING")
            Chat1.TextSpeech.playFile(fileName)
            os.remove(fileName)

            i = 0
            while(True):
                #print("Enter text: ")
                if (new_state := update_state()): return new_state
                text = Chat1.TextSpeech.speech_to_text()
                uart_write("LISTENING")
                if (text[0] != ''):
                    break
                i += 1
                if i >3:
                    text = "done"
                    uart_write('KILL')
                    return State.KILL

            print(text)
            prompt = f"<user><{text}>";

        elif resp_list[0] == 'choosing':
            prompt = Chat1.choosingList(response, results,chat)

def kill_prog_state():
    print("Entering kill_program")

    # Cleanup before restarting
    try:
        if ser.is_open:
            ser.close()  # Close serial port
        print("Serial connection closed.")
    except Exception as e:
        print(f"Error closing serial: {e}")

    # Restart program
    print("Restarting program...")
    os.execl(sys.executable, sys.executable, *sys.argv)
    
    return State.IDLE 

def idle_state():
    print("Entered the idle state")
    uart_write("IDLE")
    
    # FSM should exit IDLE only when a new state is received
    while True:
        new_state = update_state()
        if new_state:
            return new_state

def fsm(initial_state):
    """Main FSM loop that checks for state changes"""
    state = initial_state
    
    while True:
        new_state = update_state()
        if new_state:
            state = new_state

        if state == State.START_STATE:
            state = start_state()

        elif state == State.CONVERSATION:
            state = conversation_state()

        elif state == State.KILL:
            state = kill_prog_state()

        elif state == State.IDLE:
            state = idle_state() 

        else:
            print("ERROR - Invalid state")
            break

def main():
    """Main function"""
    state = State.START_STATE
    fsm(state)

if __name__ == "__main__":
    main()

'''
Emotion Configuration Flags for UART:
_____________________________________
Happy = 'HAPPY'
Thinking = 'THINKING'
Talking = 'TALKING'
Listening = 'LISTENING'
_____________________________________

Control Configuration Flags for UART:
_____________________________________
In the Idle State = 'IDLE'
Wake up = 'START'
Goodbye = 'KILL'

'''

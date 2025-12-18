# LLM Social Robot 🤖💬

An interactive social robot powered by a Large Language Model (LLM) designed to engage students, faculty, and visitors in dynamic conversations about undergraduate research at Cal Poly’s Bently Center.

This project was developed as part of CPE 450: Capstone II at California Polytechnic State University in collaboration with the Mechanical Engineering department.

---

## Project Overview

The LLM Social Robot greets nearby users, listens to spoken questions, and responds verbally with accurate, context-aware information about Cal Poly undergraduate research projects.

The system combines:
- Speech-to-Text (STT)
- A cloud-based LLM (Google Gemini)
- Web scraping of Cal Poly Digital Commons
- PDF parsing of research papers
- Text-to-Speech (TTS)
- A finite state machine (FSM)
- Hardware integration with a Raspberry Pi and STM32

The robot is designed to remain on-topic, resist prompt injection, and support modular expansion for future use cases such as education or clinical interaction.

---

## System Architecture

The system is split across two boards.

### Raspberry Pi 5 (Computer Engineering)
- Conversational logic (FSM)
- Google Gemini LLM
- Speech-to-Text (Microsoft Azure)
- Text-to-Speech (Google Cloud)
- Web scraping and PDF reading
- UART communication with STM32

### STM32 (Mechanical Engineering)
- Motion detection
- Actuators and display
- Emotion and state visualization
- Sends and receives UART control flags

---

## Repository Structure

.
├── llmrobot.py           # Main FSM entry point  
├── WebReader.py          # Gemini logic, prompt handling, web scraping  
├── speech_to_text.py     # Microsoft Azure STT  
├── text_to_speech.py     # Google Cloud TTS  
├── uart_listener.py      # UART communication with STM32  
├── pdf_reader.py         # PDF parsing logic  
├── requirements.txt  
└── README.md  

Sensitive files, credentials, and experimental archives are intentionally excluded.

---

## Conversation Flow

1. Motion detected or wake button pressed  
2. FSM enters START_STATE  
3. Robot greets the user  
4. User speaks and is converted via Speech-to-Text  
5. Prompt analyzed by Gemini  
6. If needed:
   - Scrape Cal Poly Digital Commons
   - Download and parse PDFs  
7. Gemini generates a response  
8. Text-to-Speech speaks the answer  
9. FSM loops until conversation ends or a timeout occurs  

---

## Security and Safety

- No API keys are hardcoded
- Secrets are provided via environment variables
- Prompt injection attempts are filtered using:
  - Gemini system instructions
  - Keyword-based malicious prompt detection
- Robot refuses off-topic or unsafe requests by design

---

## Setup and Installation

### Prerequisites
- Raspberry Pi 5 (64-bit Raspberry Pi OS Lite)
- Python 3.11
- Internet connection
- Audio HAT (e.g., Adafruit Voice Bonnet)
- External microphone and speaker

### Environment Variables

Set the following before running the program:

export GOOGLE_API_KEY=your_gemini_key  
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/google_tts_key.json  
export AZURE_API_KEY=your_azure_speech_key  

### Install Dependencies

python3 -m venv env  
source env/bin/activate  
pip install -r requirements.txt  

### Run the Robot

python llmrobot.py  

---

## Auto-Start on Boot (Optional)

The system supports launching automatically via a cron @reboot job to start the FSM when the Raspberry Pi powers on.

---

## Known Issues

- Occasional Gemini output formatting errors
- Rare FSM crashes during forced KILL transitions
- PDF access inconsistencies under heavy load
- Cron startup instability due to permission mismatches

---

## Future Work

- Smarter conversation exit detection
- Improved Gemini output validation
- Persistent reference sources for the LLM
- Expanded prompt-injection defenses
- Enhanced audio robustness in noisy environments

---

## Team

Ravi Panchal – Hardware Architect and Board Research  
Miriam Brunet – Software Architect and Designer  
Victoria Killian – Project Manager and Hardware Design  
Gavin Zhang – Software Architect and Designer  

Client: Dr. Eric Espinoza-Wade (Mechanical Engineering, Cal Poly)

---

## License

This project is intended for educational and research purposes.
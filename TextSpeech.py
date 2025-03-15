import speech_recognition as speech_rec
from google.cloud import texttospeech
import os
import pyaudio
import pygame

def microphone_input(recognizer):
    """
    Microphone
    ----------
    Method for getting input from a microphone

    Parameters
    ----------
    recognizer : Recognizer
        The recognizer instance created by the caller

    Returns
    -------
    audio : audio.AudioData.
        Audio file containing input from microphone

    """
    # print(speech_rec.Microphone.list_microphone_names())

    mic_index = 0

    mic = speech_rec.Microphone(device_index=mic_index)

    with mic as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        recognizer.pause_threshold = 1.5
        audio = recognizer.listen(source, phrase_time_limit=10)


    return audio

#https://realpython.com/python-speech-recognition/
def speech_to_text():
    """
    Speech to Text
    --------------
    Method for converting speech to text.

    Returns
    -------
    text : string
        Returns a string containing the transcription of the input audio file.

    """
    recognizer = speech_rec.Recognizer()

    text = ""

    audio = microphone_input(recognizer)

    # Microsoft Speech API keys 84-character alphanumeric strings
    azure_api_key = os.getenv("AZURE_API_KEY")
    try:
        text = recognizer.recognize_azure(audio, key=azure_api_key, location="westus")

    except speech_rec.UnknownValueError:
        print("Microsoft Azure Speech could not understand audio")

    except speech_rec.RequestError as e:
        print("Could not request results from Microsoft Azure Speech service;" +
              "{0}".format(e))

    return text



# Instructions: https://github.com/GoogleCloudPlatform/python-docs-samples/blob/main/texttospeech/snippets/README.rst
def text_to_speech(text, lang="en-US"):
    """
    Text to Speech
    --------------
    Method for converting text to speech.

    Parameters
    ----------
    text : string
        String containing words to be output as audio.

    Returns
    -------
    fileName : string.
        Name of the audio file containing the input text as audio

    """

    fileName = "output.mp3"

    # Instantiates a client
    client = texttospeech.TextToSpeechClient()

    # Set the text input to be synthesized
    synthesis_input = texttospeech.SynthesisInput(text=text)

    # Build the voice request, select the language code ("en-US") and the ssml
    # voice gender ("neutral")
    voice = texttospeech.VoiceSelectionParams(
        language_code=lang,
        name = "en-US-Standard-J", ssml_gender=texttospeech.SsmlVoiceGender.MALE
    )

    #other options: en-US-Standard-A, B, D, I, J, en-US-Studio-Q

    # Select the type of audio file you want returned
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3
    )

    # Perform the text-to-speech request on the text input with the selected
    # voice parameters and audio file type
    response = client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )

    # The response's audio_content is binary.
    with open(fileName, "wb") as out:
        # Write the response to the output file.
        out.write(response.audio_content)
        print('Audio content written to file "' + fileName + '"')

    return fileName

def playFile(fileName):
    """
    Play Audio File
    _______________
    Takes the name of an audio file and plays until it is finished before deleting the
    file

    Parameters
    ----------
    fileName : string
        The name of the audio file to be played.

    Returns
    -------
    None.

    """

    pygame.mixer.init()
    pygame.mixer.music.load(fileName)
    pygame.mixer.music.play()

    while(pygame.mixer.music.get_busy()):
        pygame.time.wait(100) #Wait 100 ms, then try again

    pygame.mixer.music.stop()
    pygame.mixer.music.unload()


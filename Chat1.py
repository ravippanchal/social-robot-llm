# -*- coding: utf-8 -*-
"""
Created on Wed Feb 19 12:00:14 2025

@author: mwbru
"""

from WebReader import GeminiModel
from WebReader import WebScraper
import PDFReader
import TextSpeech
import re
from pathlib import Path
import os
import pygame



emotion = "HAPPY"
######################################################################################
################ ~~~~~~~~~~~~~~~~~~ Main Functions ~~~~~~~~~~~~~~~~~~ ################
######################################################################################

def newResp(response):
    """
    New Reponse Processor
    ---------------------
    Processes responses from the robot that are of the type "new".

    Parameters
    ----------
    response : str
        The response from the llm.

    Returns
    -------
    prompt : str
        The new prompt for the llm.
    results : list
        The search results from the Cal Poly website.

    """
    search_terms = "q=(%20%20)"
    start_date = "&start_date="
    end_date = "&end_date="

    first_url = "https://digitalcommons.calpoly.edu/do/search/advanced/?q="
    second_url = "&start=0"
    third_url = "&context=858998&sort=score&facet="

    date_pattern = r'^\d{2}/\d{2}/\d{4}$'

    url = first_url

    resp_list = response.split(',')
    keywords = resp_list[1]

    if len(resp_list) == 2:
        start = ""
        end = ""
    elif len(resp_list) == 3:
        start = resp_list[2].replace("\n", "")
        end = ""
    else:
        start = resp_list[2]
        end = resp_list[3].replace("\n", "")


    if keywords:    #Check and make sure there are acutally keywords
        keywords = keywords.replace(",", ""); #remove the commas
        search_terms = "( " + keywords + " )"
        url += search_terms

    url += second_url         #Add second contstant


    if (start):
        start = start.replace(" ", "") #remove spaces
        if (re.match(date_pattern, start)):
            start_date = "&start_date=" + start
        url += start_date

    if (end):
        end = end.replace(" ", "") #remove spaces
        if (re.match(date_pattern, end)):
            end_date = "&end_date=" + end
        url += end_date

    url += third_url

    results = WebScraper.getLinksDynamic(url)

    return f"<system><{results}>", results

def choosingList(response, results, chat):
    print("Choosing...")
    resp_list = response.split(',', 2) #split once more for indices
    indices = resp_list[1].split(' ')
    print(resp_list[2])

    audio = resp_list[2]

    fileName = TextSpeech.text_to_speech(audio)
    # Plays audio file and then removes it

    ###########################################################################
    #Play File while doing loading abstracts

    pygame.mixer.init()
    pygame.mixer.music.load(fileName)
    pygame.mixer.music.play()



    emotion = "HAPPY"
    print(emotion)

    chosenList =[]
    print("Indices:", indices)

    for i in indices:
        i = int(i)
        if (i < 0):
            emotion = "SAD"
            print(emotion)

            break;
        if (i > 3):
            break;
        #elemID = "abstract"

        content = PDFReader.get_pdf_text(results[i].get("download"))
        data = {
            "title": results[i].get("title"),
            "author":results[i].get("author"),
            "department": results[i].get("title"),
            "date": results[i].get("date"),
            "content": content if content else "No report available.",
            "download": results[i].get("download")
        }
        if content:
            print("Content passed in")
            if "403 Client Error" in content:
                print(content)

        chosenList.append(data)

    prompt = f"<system><info><{chosenList}>";

    response = GeminiModel.llm(prompt, chat)
    print(response) #Response to system prompt: should not be output to user.

    ###########################################################################

    while(pygame.mixer.music.get_busy()):
        pygame.time.wait(100) #Wait 100 ms, then try again

    pygame.mixer.music.stop()
    pygame.mixer.music.unload()



    os.remove(fileName)


    while(True):
        #print("Enter text: ")
        text = TextSpeech.speech_to_text()
        if (text[0] != ''):
            break

    print(text)
    return f"<user><{text}>"

######################################################################################
################ ~~~~~~~~~~~~~~~~~~~~~~~ MAIN ~~~~~~~~~~~~~~~~~~~~~~~ ################
######################################################################################

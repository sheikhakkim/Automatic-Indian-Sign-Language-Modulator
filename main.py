import speech_recognition as sr
import numpy as np
import matplotlib.pyplot as plt
from easygui import *
import os
from PIL import Image, ImageTk
from itertools import count
import tkinter as tk
import string
from googletrans import Translator
import time

# Load available ISL GIFs
ISl_Gifs = {os.path.splitext(file)[0] for file in os.listdir('ISL_Gifs') if file.endswith('.gif')}

# Function to display GIFs
def display_gif(phrase):
    try:
        class ImageLabel(tk.Label):
            """A label that displays images, and plays them if they are gifs."""
            def load(self, im):
                if isinstance(im, str):
                    im = Image.open(im)
                self.loc = 0
                self.frames = []

                try:
                    for i in count(1):
                        self.frames.append(ImageTk.PhotoImage(im.copy()))
                        im.seek(i)
                except EOFError:
                    pass

                self.delay = im.info.get('duration', 100)

                if len(self.frames) == 1:
                    self.config(image=self.frames[0])
                else:
                    self.next_frame()

            def next_frame(self):
                if self.frames:
                    self.loc += 1
                    self.loc %= len(self.frames)
                    self.config(image=self.frames[self.loc])
                    self.after(self.delay, self.next_frame)

        root = tk.Tk()
        lbl = ImageLabel(root)
        lbl.pack()
        lbl.load(f'ISL_Gifs/{phrase}.gif')
        root.mainloop()
    except FileNotFoundError:
        print(f"GIF for phrase '{phrase}' not found.")
    except Exception as e:
        print(f"An error occurred while displaying GIF: {e}")

# Function to display letter images
def display_letter_image(char):
    try:
        # Convert character to lowercase to ensure case insensitivity
        char = char.lower()
        image_address = f'letters/{char}.jpg'
        image = Image.open(image_address)
        image_np = np.asarray(image)

        # Use a fixed figure for displaying images
        plt.figure("Letter Display")  # Create or reuse a figure named "Letter Display"
        plt.clf()  # Clear the current figure
        plt.imshow(image_np)
        plt.axis('off')  # Hide axes
        plt.draw()  # Draw the updated image
        plt.pause(0.3)  # Light delay of 0.3 seconds
    except FileNotFoundError:
        print(f"Image for '{char}' not found.")
    except Exception as e:
        print(f"An error occurred while displaying letter image: {e}")

# Main function to process speech and display ISL
def func(selected_language):
    r = sr.Recognizer()
    translator = Translator()

    # Map regional language codes to ISO 639-1 codes
    language_mapping = {
        "hi-IN": "hi",  # Hindi
        "mr-IN": "mr",  # Marathi
        "ta-IN": "ta",  # Tamil
        "te-IN": "te",  # Telugu
        "kn-IN": "kn",  # Kannada
        "ml-IN": "ml",  # Malayalam
        "gu-IN": "gu",  # Gujarati
        "bn-IN": "bn",  # Bengali
        "pa-IN": "pa",  # Punjabi
        "ur-IN": "ur"   # Urdu
    }

    # Get the ISO 639-1 code for the selected language
    iso_language = language_mapping.get(selected_language, "en")

    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        while True:
            print("I am Listening")
            try:
                audio = r.listen(source)
                a = r.recognize_google(audio, language=selected_language)
                print('You Said: ' + a)

                # Translate to English
                translated = translator.translate(a, src=iso_language, dest='en')
                translated_text = translated.text.lower()
                print('Translated: ' + translated_text)

                if translated_text in ['goodbye', 'good bye', 'bye']:
                    print("Exiting the program. Goodbye!")
                    break

                elif translated_text in ISl_Gifs:
                    display_gif(translated_text)
                else:
                    plt.figure("Letter Display")  # Create or reuse a figure named "Letter Display"
                    for char in translated_text:
                        if char.isalnum():  # Check if the character is a letter or number
                            display_letter_image(char)
                    plt.close()  # Automatically close the window after displaying all characters
            except sr.UnknownValueError:
                print("Sorry, I could not understand the audio.")
            except sr.RequestError as e:
                print(f"Could not request results; {e}")
            except Exception as e:
                print(f"An error occurred: {e}")

# Main program to select language and run the assistant
if _name_ == "_main_":
    languages = {
        "Hindi": "hi-IN",
        "Marathi": "mr-IN",
        "Tamil": "ta-IN",
        "Telugu": "te-IN",
        "Kannada": "kn-IN",
        "Malayalam": "ml-IN",
        "Gujarati": "gu-IN",
        "Bengali": "bn-IN",
        "Punjabi": "pa-IN",
        "Urdu": "ur-IN"
    }

    while True:
        image = "signlang.png"
        msg = "HEARING IMPAIRMENT ASSISTANT\nSelect a language to translate to English:"
        choices = list(languages.keys()) + ["All Done!"]
        reply = buttonbox(msg, image=image, choices=choices)

        if reply in languages:
            selected_language = languages[reply]
            func(selected_language)
        elif reply == "All Done!":
            print("Exiting the program. Goodbye!")
            break

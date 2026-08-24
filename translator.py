from tkinter import *
from tkinter import ttk, messagebox

import os

# ============================================================
# FFmpeg PATH
# ============================================================

FFMPEG_PATH = r"C:\Users\adars\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin"

os.environ["PATH"] += os.pathsep + FFMPEG_PATH


# ============================================================
# OTHER LIBRARIES
# ============================================================

import requests
import pyttsx3
import whisper
import sounddevice as sd
from scipy.io.wavfile import write
import sounddevice as sd
from scipy.io.wavfile import write
import os


# ============================================================
# TEXT TO SPEECH
# ============================================================

engine = pyttsx3.init()

engine.setProperty("rate", 150)
engine.setProperty("volume", 1.0)


# ============================================================
# WHISPER MODEL
# ============================================================

whisper_model = whisper.load_model("base")


# ============================================================
# SUPPORTED LANGUAGES
# ============================================================

languages = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese": "zh-CN"
}


# ============================================================
# MYMEMORY TRANSLATION API
# ============================================================

TRANSLATION_API_URL = (
    "https://api.mymemory.translated.net/get"
)


# ============================================================
# TRANSLATE FUNCTION
# ============================================================

def translate_text():

    try:

        # Get text from input box
        text = input_text.get(
            "1.0",
            END
        ).strip()

        if text == "":
            messagebox.showwarning(
                "Warning",
                "Please enter some text."
            )
            return

        # Get selected languages
        source = languages[
            source_lang.get()
        ]

        target = languages[
            target_lang.get()
        ]

        # Same language
        if source == target:

            output_text.delete(
                "1.0",
                END
            )

            output_text.insert(
                END,
                text
            )

            return

        # ----------------------------------------------------
        # MyMemory API parameters
        # ----------------------------------------------------

        params = {
            "q": text,
            "langpair": f"{source}|{target}"
        }

        # ----------------------------------------------------
        # Send request
        # ----------------------------------------------------

        response = requests.get(
            TRANSLATION_API_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        # Convert response to JSON
        result = response.json()

        # ----------------------------------------------------
        # Check API response
        # ----------------------------------------------------

        if result.get("responseStatus") != 200:

            messagebox.showerror(
                "Translation Error",
                result.get(
                    "responseDetails",
                    "Translation failed."
                )
            )

            return

        # ----------------------------------------------------
        # Get translated text
        # ----------------------------------------------------

        translated = (
            result
            .get("responseData", {})
            .get("translatedText", "")
        )

        if translated == "":

            messagebox.showerror(
                "Translation Error",
                "No translation was returned by the API."
            )

            return

        # ----------------------------------------------------
        # Display translation
        # ----------------------------------------------------

        output_text.delete(
            "1.0",
            END
        )

        output_text.insert(
            END,
            translated
        )

    except requests.exceptions.Timeout:

        messagebox.showerror(
            "Connection Error",
            "The translation request timed out."
        )

    except requests.exceptions.ConnectionError:

        messagebox.showerror(
            "Connection Error",
            "Could not connect to MyMemory API.\n\n"
            "Please check your internet connection."
        )

    except requests.exceptions.RequestException as e:

        messagebox.showerror(
            "API Error",
            str(e)
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            str(e)
        )


# ============================================================
# CLEAR FUNCTION
# ============================================================

def clear_text():

    input_text.delete(
        "1.0",
        END
    )

    output_text.delete(
        "1.0",
        END
    )


# ============================================================
# COPY FUNCTION
# ============================================================

def copy_text():

    translated = output_text.get(
        "1.0",
        END
    ).strip()

    if translated == "":

        messagebox.showwarning(
            "Warning",
            "There is no translated text to copy."
        )

        return

    root.clipboard_clear()

    root.clipboard_append(
        translated
    )

    root.update()

    messagebox.showinfo(
        "Copied",
        "Translated text copied successfully!"
    )


# ============================================================
# SPEAK TRANSLATION
# ============================================================

def speak_text():

    text = output_text.get("1.0", END).strip()

    if not text:
        messagebox.showwarning(
            "Warning",
            "Please translate some text first."
        )
        return

    try:
        engine.stop()

        # Print the text so we can verify what is being spoken
        print("Speaking:", text)

        engine.say(text)
        engine.runAndWait()

        print("Speech completed.")

    except Exception as e:
        messagebox.showerror(
            "Speech Error",
            f"Could not speak translation:\n\n{e}")

# ============================================================
# VOICE INPUT USING WHISPER
# ============================================================

def voice_input():

    audio_file = "voice_input.wav"

    try:

        messagebox.showinfo(
            "Voice Input",
            "Speak now for 7 seconds..."
        )

        # Recording settings
        sample_rate = 16000
        duration = 7

        # Record microphone
        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="int16"
        )

        sd.wait()

        # Save recording
        write(
            audio_file,
            sample_rate,
            recording
        )

        # Show processing message
        status_label.config(
            text="Processing voice..."
        )

        root.update()

        # Whisper speech-to-text
        result = whisper_model.transcribe(
            audio_file
        )

        text = result["text"].strip()

        # Put text into input box
        input_text.delete(
            "1.0",
            END
        )

        input_text.insert(
            END,
            text
        )

        status_label.config(
            text="Voice input completed."
        )

    except Exception as e:

        status_label.config(
            text="Voice input failed."
        )

        messagebox.showerror(
            "Voice Input Error",
            str(e)
        )

    finally:

        # Remove temporary audio file
        if os.path.exists(audio_file):

            try:
                os.remove(audio_file)

            except Exception:
                pass


# ============================================================
# SWAP LANGUAGES
# ============================================================

def swap_languages():

    # Current languages
    source = source_lang.get()
    target = target_lang.get()

    # Swap dropdowns
    source_lang.set(target)
    target_lang.set(source)

    # Current text
    input_value = input_text.get(
        "1.0",
        END
    ).strip()

    output_value = output_text.get(
        "1.0",
        END
    ).strip()

    # Swap input/output text
    input_text.delete(
        "1.0",
        END
    )

    input_text.insert(
        END,
        output_value
    )

    output_text.delete(
        "1.0",
        END
    )

    output_text.insert(
        END,
        input_value
    )


# ============================================================
# MAIN WINDOW
# ============================================================

root = Tk()

root.title(
    "Language Translator"
)

root.geometry(
    "800x680"
)

root.resizable(
    False,
    False
)


# ============================================================
# HEADING
# ============================================================

Label(
    root,
    text="LANGUAGE TRANSLATOR",
    font=("Arial", 20, "bold")
).pack(
    pady=15
)


# ============================================================
# SOURCE LANGUAGE
# ============================================================

Label(
    root,
    text="Source Language",
    font=("Arial", 11, "bold")
).pack()


source_lang = ttk.Combobox(
    root,
    values=list(languages.keys()),
    state="readonly",
    width=25
)

source_lang.set(
    "English"
)

source_lang.pack(
    pady=5
)


# ============================================================
# TARGET LANGUAGE
# ============================================================

Label(
    root,
    text="Target Language",
    font=("Arial", 11, "bold")
).pack()


target_lang = ttk.Combobox(
    root,
    values=list(languages.keys()),
    state="readonly",
    width=25
)

target_lang.set(
    "Hindi"
)

target_lang.pack(
    pady=5
)


# ============================================================
# SWAP BUTTON
# ============================================================

Button(
    root,
    text="⇄  Swap Languages",
    command=swap_languages,
    width=20
).pack(
    pady=8
)


# ============================================================
# INPUT LABEL
# ============================================================

Label(
    root,
    text="Enter Text",
    font=("Arial", 11, "bold")
).pack(
    pady=(5, 5)
)


# ============================================================
# INPUT BOX
# ============================================================

input_text = Text(
    root,
    height=6,
    width=80,
    font=("Arial", 11)
)

input_text.pack()


# ============================================================
# TRANSLATE BUTTON
# ============================================================

Button(
    root,
    text="Translate",
    command=translate_text,
    width=20,
    font=("Arial", 10, "bold")
).pack(
    pady=8
)


# ============================================================
# VOICE INPUT BUTTON
# ============================================================

Button(
    root,
    text="🎤 Voice Input",
    command=voice_input,
    width=20
).pack(
    pady=3
)


# ============================================================
# CLEAR BUTTON
# ============================================================

Button(
    root,
    text="Clear",
    command=clear_text,
    width=20
).pack(
    pady=3
)


# ============================================================
# OUTPUT LABEL
# ============================================================

Label(
    root,
    text="Translated Text",
    font=("Arial", 11, "bold")
).pack(
    pady=(10, 5)
)


# ============================================================
# OUTPUT BOX
# ============================================================

output_text = Text(
    root,
    height=6,
    width=80,
    font=("Arial", 11)
)

output_text.pack()


# ============================================================
# COPY BUTTON
# ============================================================

Button(
    root,
    text="Copy",
    command=copy_text,
    width=20
).pack(
    pady=5
)


# ============================================================
# SPEAK BUTTON
# ============================================================

Button(
    root,
    text="🔊 Speak Translation",
    command=speak_text,
    width=20
).pack(
    pady=3
)


# ============================================================
# STATUS LABEL
# ============================================================

status_label = Label(
    root,
    text="Ready",
    font=("Arial", 9),
    fg="gray"
)

status_label.pack(
    pady=5
)


# ============================================================
# API INFORMATION
# ============================================================

Label(
    root,
    text="Translation powered by MyMemory API",
    font=("Arial", 9),
    fg="gray"
).pack(
    pady=5
)


# ============================================================
# START APPLICATION
# ============================================================

root.mainloop()
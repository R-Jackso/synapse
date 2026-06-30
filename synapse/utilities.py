"""
================================================================================
PROJECT: Synapse GUI V3
================================================================================
Author: Oliver RJ | 10Oliver28@gmail.com
Date Created: Feb 10, 2026
Last Updated: April 30, 2026
Purpose: Stores utilities to be imported throughout the project

DISCLAIMER: Large portions of comments in this file
            were generated using AI assistance.
================================================================================
"""

from typing import Literal
from PIL import Image
from pathlib import Path
from dotenv import load_dotenv
import customtkinter as ctk
import tkinter.font as tkfont
import litellm
import os
import sys
import json
import time

# Load OPENAI_API_KEY (and any other secrets) from a local .env file
load_dotenv()


if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys._MEIPASS) / "synapse"
else:
    BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"
OPEN_AI_KEY = os.environ.get("OPENAI_API_KEY")

class IconButton(ctk.CTkButton):
    def __init__(self, master, iconPath="placeholder.png", size=(44, 44), command=None, **kwargs):
        img = Image.open(grabAsset(iconPath)).resize(size, Image.Resampling.LANCZOS)
        self._ctk_image = ctk.CTkImage(light_image=img, dark_image=img, size=size)

        kwargs.setdefault("corner_radius", 0)
        kwargs.setdefault("text", "")
        kwargs.setdefault("width", size[0])
        kwargs.setdefault("height", size[1])
        kwargs.setdefault("border_spacing", 0)
        kwargs.setdefault("border_width", 0)
        kwargs.setdefault("fg_color", "transparent")
        kwargs.setdefault("hover", True)

        super().__init__(master, image=self._ctk_image, command=command, **kwargs)

class DynamicTextBox(ctk.CTkTextbox): #TODO: Make this good. idk, just seems really specific. It should just be better
    def __init__(self, master, minHeight=60, maxHeight=160, lineHeight=20, **kwargs):
        self.minHeight = minHeight
        self.maxHeight = maxHeight
        self.lineHeight = lineHeight
        kwargs.setdefault("wrap", "word")

        super().__init__(master, **kwargs)

        kwargs.setdefault("lineHeight", tkfont.Font(font=self._textbox.cget("font")).metrics("linespace"))
        kwargs.setdefault("minHeight", minHeight)

        # Bind events to trigger auto-resize on user interaction
        self.bind("<KeyRelease>", self._autoResize)
        self.bind("<ButtonRelease-1>", self._autoResize)
        self.bind("<Control-v>", self._autoResize)
        self.bind("<Configure>", self._autoResize)

        self.configure(height=self.minHeight)
        self._autoResize()

    # Auto-resize textbox height based on content length
    def _autoResize(self, event=None):
        charCount = len(self.get("1.0", "end-1c"))

        # Calculate desired height based on character count
        desiredHeight = int((charCount/96) + 3) * self.lineHeight

        # Constrain height between minimum and maximum values
        if desiredHeight < self.minHeight:
            newHeight = self.minHeight
        elif desiredHeight > self.maxHeight:
            newHeight = self.maxHeight
        else:
            newHeight = desiredHeight

        # Only update if height has changed
        currentHeight = int(self.cget("height"))

        if currentHeight != int(newHeight):
            self.configure(height=int(newHeight))

class CoolCombobox(ctk.CTkComboBox):
    def __init__(self, master, values=None, command=None, **kwargs):
        fontSize = 16

        kwargs.setdefault("values", ["placeholder1", "placeholder2", "veryLongPlaceholder"])
        kwargs.setdefault("fg_color", "#ffffff")
        kwargs.setdefault("button_color", "#ffffff")
        kwargs.setdefault("text_color", "#000000")
        kwargs.setdefault("border_width", 0)
        kwargs.setdefault("corner_radius", 50)
        kwargs.setdefault("font", ("Segoe UI", fontSize))
        kwargs.setdefault("dropdown_font", ("Segoe UI", fontSize))
        kwargs.setdefault("height", 44)
        kwargs.setdefault("justify", "center")

        if values is not None:
            kwargs["values"] = values

        if command is not None:
            kwargs["command"] = command

        super().__init__(master, **kwargs)

class SystemMessage:
    def __init__(self, master, text, **kwargs):
        messageWindow = ctk.CTkToplevel()
        messageWindow.title("System Message")
        messageWindow.transient(master)
        messageWindow.grab_set()
        popupGeometry(messageWindow, "200x100")
        messageWindow.columnconfigure(0, weight=1)
        messageWindow.rowconfigure(0, weight=1)

        if text is not None:
            kwargs.setdefault("text", "Sample Text")

        message = ctk.CTkLabel(
            messageWindow,
            text=text,
            fg_color="transparent",
            font=("Segoe UI", 22),
            text_color="#000000"
        )

        message.grid(column=0, row=0, sticky="nesw")

class EntryDropdown:
    def __init__(self, master, column, row, padx, pady, items):
        self.mountingFrame = ctk.CTkFrame(master, fg_color="#43aee3")
        self.mountingFrame.grid(column=column, row=row, sticky="ew", padx=padx, pady=pady)

        self.inputEntry = ctk.CTkEntry(self.mountingFrame, fg_color="#ffffff", border_width=0, text_color="#000000", justify="center", placeholder_text="College", width=80, height=44)
        self.inputEntry.grid(row=0, column=0, pady=5, sticky="ew")

        self.window = master.winfo_toplevel()
        self.items = items
        self._populated = False
        self.optionBox = ctk.CTkScrollableFrame(self.window, fg_color="#ffffff", border_width=0, height=200, width=200)

        self.inputEntry.bind("<FocusIn>", self._focusIn)
        self.inputEntry.bind("<FocusOut>", self._focusOut)
        self.inputEntry.bind("<KeyRelease>", lambda event: resizeWidget(self.inputEntry))

    def _populate(self):
        for item in self.items:
            btn = ctk.CTkButton(self.optionBox, fg_color="transparent", corner_radius=0, text=item)
            btn.grid(sticky="ew")
        self._populated = True

    def _focusIn(self, event):
        if not self._populated:
            self._populate()
        self.window.update_idletasks()
        x = self.inputEntry.winfo_rootx() - self.window.winfo_rootx()
        y = self.inputEntry.winfo_rooty() - self.window.winfo_rooty() + self.inputEntry.winfo_height()
        width = max(self.inputEntry.winfo_width(), 200)
        self.optionBox.configure(width=width)
        self.optionBox.place(x=x, y=y)

    def _focusOut(self, event):
        self.optionBox.place_forget()

class ExpandedCombobox(ctk.CTkComboBox):
    def __init__(self, master, hint=None, values=None, command=None, **kwargs):
        fontSize = 16
        self._all_values = sorted(values, key=str.lower) if values is not None else []
        self._placeholder = hint if hint is not None else ""

        kwargs.setdefault("values", ["placeholder1", "placeholder2", "veryLongPlaceholder"])
        kwargs.setdefault("fg_color", "#ffffff")
        kwargs.setdefault("button_color", "#ffffff")
        kwargs.setdefault("text_color", "#000000")
        kwargs.setdefault("border_width", 0)
        kwargs.setdefault("corner_radius", 50)
        kwargs.setdefault("font", ("Segoe UI", fontSize))
        kwargs.setdefault("dropdown_font", ("Segoe UI", fontSize))
        kwargs.setdefault("height", 44)
        kwargs.setdefault("justify", "center")

        if values is not None:
            kwargs["values"] = self._all_values[:16]

        if command is not None:
            kwargs["command"] = command

        super().__init__(master, **kwargs)

        if self._placeholder:
            self.set(self._placeholder)
            self.configure(text_color="#9E9E9E")

        self.bind("<FocusIn>", self._onFocusIn)
        self.bind("<FocusOut>", self._onFocusOut)
        self.bind("<KeyRelease>", self._narrow)

    def _onFocusIn(self, event):
        if self.get() == self._placeholder:
            self.set("")
            self.configure(text_color="#000000")

    def _onFocusOut(self, event):
        if self.get() == "":
            self.set(self._placeholder)
            self.configure(text_color="#9E9E9E")

    def _narrow(self, event):
        self.configure(text_color="#000000")
        typed = self.get().lower()
        filtered = [v for v in self._all_values if typed in v.lower()]
        self.configure(values=filtered[:16])

def jsonCleaner(data):
    if isinstance(data, dict):
        cleanedDict = {}

        for k, v in data.items():

            if v is not None and v != "null":
                cleanedDict[k] = jsonCleaner(v)

        return cleanedDict

    elif isinstance(data, list):
        cleanedList = []

        for item in data:

            if item is not None and item != "null":
                cleanedItem = jsonCleaner(item)
                cleanedList.append(cleanedItem)

        return cleanedList

    else:
        return data

def cleanAverage(list):
    average = sum(list)/len(list)

    if average.is_integer():
        return average

    else:
        return round(average, 1)

def llmCall(provider: Literal["OpenAI"], tier: Literal["low", "high"], prompt, parseJson: bool = True):
    # OPENAI_API_KEY is loaded from the environment via load_dotenv() at import time
    response = None

    if provider == "OpenAI":
        if tier == "high":
            model = "gpt-5.4"
        elif tier == "low":
            model = "gpt-5-mini-2025-08-07"
        else:
            return

        for attempt in range(10):
            try:
                response = litellm.responses(
                    model=model,
                    input=prompt,
                    stream=False,
                )
                break
            except Exception:
                if attempt < 10:
                    time.sleep(2)
                else:
                    raise

    else:
        return

    if response != None:
        if parseJson:
            return json.loads(response.output_text)
        else:
            return response.output_text

def textboxDefaultText(widget, placeholderText):
    if widget.get("1.0", "end-1c") == "":
        widget.insert("1.0", placeholderText)
        widget.configure(text_color="#9e9e9e")

    def clear():
        if widget.get("1.0", "end-1c") == placeholderText:
            widget.delete("1.0", "end")
            widget.configure(text_color="#000000")

    widget.bind("<FocusIn>", lambda event: clear())
    widget.bind("<FocusOut>", lambda event: textboxDefaultText(widget=widget, placeholderText=placeholderText))

def feedbackPlacer(widget, feedbackText):
    initialState = widget._textbox["state"]
    initialTextColor = widget.cget("text_color")

    widget.configure(state="normal", text_color="#9e9e9e")
    widget.delete(0.0, "end")
    widget.insert("1.0", feedbackText)

    widget.configure(state=initialState, text_color=initialTextColor)

def listDirectory(path, includeFilePath=False):
    fileNames = []
    filePaths = []

    for fileName in os.listdir(path):
        fileNames.append(fileName.removesuffix(".txt"))
        filePath = os.path.join(path, fileName)
        filePaths.append(os.path.join(path, fileName))

    if includeFilePath:
        return filePaths, fileNames

    else:
        return fileNames

def resizeWidget(widget):
    font = tkfont.Font(font=widget.cget("font"))

    if isinstance(widget, (ctk.CTkButton, ctk.CTkLabel)):
        text = widget.cget("text")
    else:
        text = widget.get()

    width = font.measure(text) + 10
    widget.configure(width=width)

def resizeEntry(entry):
    font = tkfont.Font(font=entry.cget("font"))
    widthPx = font.measure(entry.get()) + 24

    entry.configure(width=widthPx)

def grabAsset(filename: str):
    return ASSET_DIR / filename

def defaultGeometry(window, geometry="800x600"):
    width, height = map(int, geometry.split('x'))
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.iconbitmap(BASE_DIR / "assets" / "synapseLogoTransparentWhite.ico")
    window.configure(fg_color="#43aee3")

def popupGeometry(window, geometry="200x150"):
    width, height = map(int, geometry.split('x'))
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.iconbitmap(BASE_DIR / "assets" / "synapseLogoTransparentWhite.ico")
    window.configure(fg_color="#ffffff")

def backButtonFunction(master, window, root, row:int=0, column:int=0):
    master.backButton = IconButton(master, iconPath="back.png")
    master.backButton.grid(row=row, column=column, sticky="w")
    master.backButton.configure(command=onClose(window, root))
    return master.backButton

def onClose(subWindow, rootWindow):
    def handler():
        subWindow.destroy()
        rootWindow.deiconify()
    return handler

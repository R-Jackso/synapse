"""
================================================================================
PROJECT: Synapse GUI V3
================================================================================
Author: Oliver RJ | 10Oliver28@gmail.com
Date Created: Jan 15, 2026
Last Updated: April 30, 2026
Purpose: Main GUI application for Synapse V3 deployment interface.
         Provides a customizable window with launchpad navigation,
         dynamic input textbox, and multiple option buttons.

DISCLAIMER: Large portions of comments in this file
            were generated using AI assistance.
================================================================================
"""


import customtkinter as ctk
import threading
from PIL import Image
from synapse.utilities import defaultGeometry, BASE_DIR, DynamicTextBox, SystemMessage, IconButton, ASSET_DIR, llmCall
from synapse.studentGrouper.sg_main import studentGrouper
from synapse.collegeLikelihoodReporter.clr_main import collegeLikelihoodReporter


#Functional----------------------------------------------------------------------------------

def openLaunchpad():
    launchpadButton.configure(command=closeLaunchpad)

    root.columnconfigure(0, weight=0)
    root.columnconfigure(3, weight=1)

    studentGrouperButton.grid(row=0, column=1, padx=5, pady=5)
    clrButton.grid(row=0, column=2, padx=5, pady=5)

def closeLaunchpad():
    launchpadButton.configure(command=openLaunchpad)

    studentGrouperButton.grid_remove()
    clrButton.grid_remove()

logoVisible = True

def addBubble(text, role):
    bubbleFrame = ctk.CTkFrame(chatFrame, fg_color="transparent")
    bubbleFrame.pack(fill="x", padx=10, pady=4)

    if role == "user":
        fg, textColor, side, anchor = "#ffffff", "#000000", "right", "e"
    else:
        fg, textColor, side, anchor = "#2980b9", "#ffffff", "left", "w"

    label = ctk.CTkLabel(bubbleFrame, text=text, fg_color=fg, text_color=textColor,
                         corner_radius=15, font=("Segoe UI", 16),
                         wraplength=480, justify="left", padx=12, pady=8)
    label.pack(side=side, anchor=anchor)

    chatFrame.after(50, lambda: chatFrame._parent_canvas.yview_moveto(1.0))

def sendPrompt(e=None):
    global logoVisible
    instructions = (
        "You are an AI assistant designed to help in educational contexts. You are a consummate professional with the utmost respect for teachers and a genuine passion for helping students learn. You will communicate with teachers and assist them in any way you ethically can in relation to education. You do not use formatting such as asterisks. You respond only in plain text"
        "User input is as follows: "
    )
    text = promptInput.get("1.0", "end-1c").strip()
    if not text:
        return "break"

    promptInput.delete(0.0, "end")

    if logoVisible:
        logoLabel.place_forget()
        chatFrame.place(relx=0, rely=0, relwidth=1, relheight=1)
        logoVisible = False

    addBubble(text, "user")

    def worker():
        response = llmCall("OpenAI", "high", (instructions + text), parseJson=False)
        root.after(0, lambda: addBubble(response, "assistant"))

    threading.Thread(target=worker, daemon=True).start()
    return "break"

#UI------------------------------------------------------------------------------------------

root = ctk.CTk()
root.title("Synapse GUI V3")
defaultGeometry(root)

# Launchpad Button
launchpadButton = IconButton(root, iconPath="launchpadIcon.png", command=openLaunchpad)
launchpadButton.grid(row=0, column=0, sticky="nw", padx=5, pady=5)

## Main Frame ##
root.rowconfigure(1, weight=1)
root.columnconfigure(0, weight=1)
mainFrame = ctk.CTkFrame(root, fg_color="transparent")
mainFrame.grid(row=1, column=0, sticky="nsew", columnspan=999, padx=5)

# logo
logo = ctk.CTkImage(light_image=Image.open(ASSET_DIR / "synapseLogoTransparentWhite.png"), size=(288, 288))
logoLabel = ctk.CTkLabel(mainFrame, image=logo, text="", fg_color="#43aee3")
logoLabel.place(relx=0.5, rely=0.4, anchor="center")

# Chat Frame
chatFrame = ctk.CTkScrollableFrame(mainFrame, fg_color="transparent", scrollbar_button_color="#43aee3", scrollbar_button_hover_color="#2d8bbf")

# Prompt Input
promptInput = DynamicTextBox(root, text_color="#000000", fg_color="#ffffff", corner_radius=20)
promptInput.grid(row=2, column=0, columnspan=999, pady=(10, 15), padx=10, sticky="ew")
promptInput.bind("<Return>", lambda e: sendPrompt())

# College Likelihood Reporter Button
clrButton = ctk.CTkButton(root, text="College Likelihood Reporter", fg_color="#ffffff", border_width=0, text_color="#000000", corner_radius=35, height=45, font=("Segoe UI", 16), command=lambda: collegeLikelihoodReporter(root))

# Student Grouper Button
studentGrouperButton = ctk.CTkButton(root, text="Student Grouper", fg_color="#ffffff", border_width=0, text_color="#000000", corner_radius=35, height=45, font=("Segoe UI", 16), command=lambda: studentGrouper(root))

root.mainloop()

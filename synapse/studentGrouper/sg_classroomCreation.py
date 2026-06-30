"""
================================================================================
PROJECT: Synapse GUI V3
APPLICATION: Student Grouper V2, Classroom Creation Interface
================================================================================
Author: Oliver RJ | 10Oliver28@gmail.com
Date Created: Feb 26, 2026
Last Updated: April 1, 2026
Purpose: Interface for creating classrooms that will be used in the main
         student grouper.

DISCLAIMER: Large portions of comments in this file
            were generated using AI assistance.
================================================================================
"""

from pathlib import Path
import customtkinter as ctk
from synapse.utilities import defaultGeometry, BASE_DIR, backButtonFunction, onClose, IconButton, listDirectory, popupGeometry, textboxDefaultText, SystemMessage


def sg_classroomCreation(rootWindow):
    studentContents = []
    names = []

    #Functional----------------------------------------------------------------------------------

    def submitClick():
        name = nameEntry.get()
        content = studentContentBox.get("0.0", "end").strip("\n")

        if name == "":
            warning = SystemMessage(sg_classroomCreationWindow, text="Please Input\nA Name")
            return
        if content == "" or content == "What makes this student unique?":
            warning = SystemMessage(sg_classroomCreationWindow, text="Please Input\nStudent Data")
            return
        if name in names:
            warning = SystemMessage(sg_classroomCreationWindow, text="Please Do Not\nRepeat Names")
            return

        names.append(name)
        studentContents.append(content)

        classroomDisplay.configure(state="normal")
        classroomDisplay.insert("0.0", f"{name}\n")
        classroomDisplay.configure(state="disabled")

        nameEntry.delete(0, "end")
        studentContentBox.delete("0.0", "end")

    def saveClick():
        SAVE_PATH = BASE_DIR / "studentGrouper" / "classrooms"
        nameClassroomWindow = ctk.CTkToplevel()
        nameClassroomWindow.title("")
        nameClassroomWindow.transient(sg_classroomCreationWindow)
        nameClassroomWindow.grab_set()
        popupGeometry(nameClassroomWindow)
        nameClassroomWindow.columnconfigure(0, weight=1)

        classroomNameEntry = ctk.CTkEntry(nameClassroomWindow, fg_color="#c4c4c4", border_width=0, text_color="#000000", justify="center", placeholder_text="Classroom Name", corner_radius=50, height=44)
        classroomNameEntry.grid(column=0, row=0, sticky="ew", padx=10, pady=(20, 5))

        nameClassroomButton = ctk.CTkButton(nameClassroomWindow, text="Save", fg_color="#c4c4c4", border_width=0, text_color="#000000", corner_radius=50, height=44, command=lambda: saveSaveClick())
        nameClassroomButton.grid(column=0, row=1, sticky="ew", padx=10, pady=(5, 10))

        def saveSaveClick():
            classroomName = classroomNameEntry.get()
            newClassroomFolder = SAVE_PATH / classroomName
            newClassroomFolder.mkdir(parents=True, exist_ok=True)

            for i in range(len(names)):
                with open(SAVE_PATH / classroomName / names[i], "w") as file:
                    file.write(studentContents[i])

            nameClassroomWindow.destroy() #TODO Make it so the class creation window closes to

    #UI------------------------------------------------------------------------------------------

    rootWindow.withdraw()
    sg_classroomCreationWindow = ctk.CTkToplevel(rootWindow)
    sg_classroomCreationWindow.title("Classroom Creation")
    defaultGeometry(sg_classroomCreationWindow)
    sg_classroomCreationWindow.rowconfigure(0, weight=1)
    sg_classroomCreationWindow.protocol("WM_DELETE_WINDOW", onClose(sg_classroomCreationWindow, rootWindow))

    ## Left Frame ##
    sg_classroomCreationWindow.columnconfigure(0, weight=1)
    leftFrame = ctk.CTkFrame(sg_classroomCreationWindow, fg_color="#43aee3")
    leftFrame.grid(sticky="nesw", padx=(10, 5), rowspan=2, pady=10, column=0, row=0)

    # Back Button
    backButton = backButtonFunction(leftFrame, sg_classroomCreationWindow, rootWindow)

    # Save Button
    leftFrame.columnconfigure(1, weight=1)
    saveButton = ctk.CTkButton(leftFrame, text="Save", fg_color="#ffffff", border_width=0, text_color="#000000", corner_radius=50, height=44, font=("Segoe UI", 16), command=lambda: saveClick())
    saveButton.grid(row=0, column=1, padx=(10, 0), pady=2, sticky="ew")

    # Classroom Display
    leftFrame.rowconfigure(1, weight=1)
    classroomDisplay = ctk.CTkTextbox(leftFrame, fg_color="#ffffff", border_width=0, text_color="#000000", state="disabled", font=("Segoe UI", 28))
    classroomDisplay.grid(column=0, row=1, columnspan=2, sticky="nsew", pady=(8, 0))

    ## Right Frame ##
    sg_classroomCreationWindow.columnconfigure(1, weight=1)
    rightFrame = ctk.CTkFrame(sg_classroomCreationWindow, fg_color="#43aee3")
    rightFrame.grid(sticky="nswe", padx=(5, 10), pady=10, column=1, row=0)

    # Name Entry
    rightFrame.columnconfigure(0, weight=1)
    nameEntry = ctk.CTkEntry(rightFrame, fg_color="#ffffff", border_width=0, text_color="#000000", justify="center", placeholder_text="Student Name", corner_radius=50, height=44, font=("Segoe UI", 16))
    nameEntry.grid(row=0, column=0, padx=(0, 10), pady=2, sticky="ew")

    # Submit Button
    submitButton = ctk.CTkButton(rightFrame, text="Submit", fg_color="#ffffff", border_width=0, text_color="#000000", corner_radius=50, height=44, font=("Segoe UI", 16), command=lambda: submitClick())
    submitButton.grid(row=0, column=1, padx=(0, 10), pady=2, sticky="ew")

    # Student Content Window
    rightFrame.rowconfigure(1, weight=1)
    studentContentBox = ctk.CTkTextbox(rightFrame, fg_color="#ffffff", border_width=0, text_color="#000000")
    studentContentBox.grid(column=0, row=1, columnspan=3, sticky="nsew", pady=(8, 0))
    textboxDefaultText(studentContentBox, "What makes this student unique?")

    ## Bottom Right Frame ##
    sg_classroomCreationWindow.columnconfigure(1, weight=1)
    bottomRightFrame = ctk.CTkFrame(sg_classroomCreationWindow, fg_color="#43aee3")
    bottomRightFrame.grid(sticky="nswe", padx=(0, 10), pady=(0, 10), column=1, row=1)

    # File Upload Button
    fileUploadButton = IconButton(bottomRightFrame)
    fileUploadButton.grid(row=0, column=0, sticky="w")

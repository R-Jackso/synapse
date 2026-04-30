"""
================================================================================
PROJECT: Synapse GUI V3
APPLICATION: Student Grouper V2
================================================================================
Author: Oliver RJ | 10Oliver28@gmail.com
Date Created: Feb 9, 2026
Last Updated: April 1, 2026
Purpose: Automated student grouping application that reads student data,
         condenses information using OpenAI API, and generates balanced
         groups based on specified criteria and group size.

DISCLAIMER: Large portions of comments in this file
            were generated using AI assistance.
================================================================================
"""


from pathlib import Path
import customtkinter as ctk
import copy
import json
import threading
import queue
import time
from synapse.studentGrouper.sg_classroomCreation import sg_classroomCreation
from synapse.utilities import defaultGeometry, BASE_DIR, backButtonFunction, onClose, IconButton, CoolCombobox, listDirectory, textboxDefaultText, SystemMessage, llmCall


def studentGrouper(rootWindow):

    #Functional----------------------------------------------------------------------------------

    with open(BASE_DIR / "studentGrouper" / "promptAssemblyTemplate.json", "r", encoding="utf-8") as promptAssemblyTemplate:
        promptAssemblyTemplate_json = json.load(promptAssemblyTemplate)

    CLASSROOMS_PATH = BASE_DIR / "studentGrouper" / "classrooms"

    def classroomSelect(value):
        global classroom
        classroom = value

        global names
        names = listDirectory(CLASSROOMS_PATH / classroom)

        classroomDisplay.configure(state="normal")
        classroomDisplay.delete("0.0", "end")

        for i in range(len(names)):
            classroomDisplay.insert("0.0", f" - {names[i]}\n")

        classroomDisplay.configure(state="disabled")

    def goClick():
        # Error catching. You need a classroom, criteria, and group size as an int
        if classroomDropdown.get() == "Select Classroom":
            warning = SystemMessage(sgWindow, text="Please Select\nThe Classroom")
            return
        if criteriaDropdown.get() == "Select Criteria":
            warning = SystemMessage(sgWindow, text="Please Select\nThe Criteria")
            return
        if groupSizeEntry.get() == "":
            warning = SystemMessage(sgWindow, text="Please Specify\nGroup Size")
            return
        try:
            int(groupSizeEntry.get())
        except:
            warning = SystemMessage(sgWindow, text="Please Use A\nNumber For\nGroup Size")
            return

        customInstructionBox.delete(0.0, "end")
        customInstructionBox.insert(0.0, "Working")
        customInstructionBox.configure(state="disabled")

        # Creates a copy of the json schema, which is built up and is eventually sent to the LLM
        prompt = copy.deepcopy(promptAssemblyTemplate_json)

        # Criteria
        if criteriaDropdown.get() == "Efficiency":
            prompt["criteria"]["summary"] = "You must create groups that will complete a given task in a timely manner with skillsets relevant to the task, " \
                "and/or complimentary skillsets. The groups should not have a single student completing all the work and each student should be similarly willing " \
                "to complete the task. They should be designed to minimize interpersonal conflict and maximize synergy."
            prompt["criteria"]["priorities"] = ["Skillset relevent to the given task", "Goal oriented groups", "Efficient time management"]
            prompt["criteria"]["mustBalance"] = ["Skill level", "Communication Styles", "Skillsets", "Work ethic"]
            prompt["criteria"]["mustAvoid"] = ["Groups where one student will do all the work", "Groups prone to distraction", "Interpersonal conflict"]
            prompt["criteria"]["notes"] = "The idea is to create goal-oriented groups that will complete the goal in a manner that results in individual" \
                "growth and improves the target skills."

        elif criteriaDropdown.get() == "Efficiency":
            prompt["criteria"]["summary"] = ""
            prompt["criteria"]["priorities"] = [""]
            prompt["criteria"]["mustBalance"] = [""]
            prompt["criteria"]["mustAvoid"] = [""]
            prompt["criteria"]["notes"] = ""

        elif criteriaDropdown.get() == "Efficiency":
            prompt["criteria"]["summary"] = ""
            prompt["criteria"]["priorities"] = [""]
            prompt["criteria"]["mustBalance"] = [""]
            prompt["criteria"]["mustAvoid"] = [""]
            prompt["criteria"]["notes"] = ""

        # Custom Instructions
        prompt["customInstructions"]["rawUserText"] = customInstructionBox.get("1.0", "end-1c")

        # Grouping
        prompt["grouping"]["groupSize"] = int(groupSizeEntry.get())

        # Roster
        students = []

        for i in range(len(names)):
            currentName = names[i]
            studentFilePath = CLASSROOMS_PATH / classroom / currentName

            with open(f"{studentFilePath}.txt", "r", encoding="utf-8", errors="replace") as file:
                studentData = file.read()
            students.append({"name": currentName, "studentData": studentData})

        # Give the prompt to the LLM, start a thread, and grab the results with "completion"
        prompt["roster"]["students"] = students
        resultQueue = queue.Queue()

        def groupingWorker():
            response = llmCall("OpenAI", "high", json.dumps(prompt))
            resultQueue.put(response)

        groupingProcess = threading.Thread(target=groupingWorker, daemon=True).start()

        def resultHandler():
            if not resultQueue.empty():
                completion = resultQueue.get()
                customInstructionBox.configure(state="normal")
                customInstructionBox.configure(text_color="#000000")
                customInstructionBox.delete(0.0, "end")

                for group in completion["groups"]:
                    customInstructionBox.insert("end", f"Group {group['groupNumber']}\n\n")

                    for member in group["members"]:
                        customInstructionBox.insert("end", f"- {member['name']}\n")

                    customInstructionBox.insert("end", f"\nRationale: {group['rationale']}\n\n\n")

            else:
                customInstructionBox.configure(state="normal")
                customInstructionBox.delete(0.0, "end")
                customInstructionBox.insert("end", "Working")

                for i in range(3):
                    time.sleep(.5)

                    if i == 0:
                        customInstructionBox.insert("end", ".")
                    elif i == 1:
                        customInstructionBox.insert("end", ".")
                    elif i == 2:
                        customInstructionBox.insert("end", ".")

                customInstructionBox.configure(state="disabled")
                sgWindow.after(200, resultHandler)

        resultHandler()

    #UI------------------------------------------------------------------------------------------

    rootWindow.withdraw()
    sgWindow = ctk.CTkToplevel(rootWindow)
    sgWindow.title("Student Grouper")
    defaultGeometry(sgWindow)
    sgWindow.rowconfigure(0, weight=1)
    sgWindow.protocol("WM_DELETE_WINDOW", onClose(sgWindow, rootWindow))

    ## Left Frame ##
    sgWindow.columnconfigure(0, weight=1)
    leftFrame = ctk.CTkFrame(sgWindow, fg_color="#43aee3")
    leftFrame.grid(sticky="nesw", padx=(10, 5), pady=10, column=0, row=0)

    # Back Button
    backButton = backButtonFunction(leftFrame, sgWindow, rootWindow)

    # Classroom Dropdown
    leftFrame.columnconfigure(1, weight=1)
    classroomValues = listDirectory(Path(BASE_DIR / "studentGrouper" / "classrooms"))
    classroomValues.insert(0, "Select Classroom")
    classroomDropdown = CoolCombobox(leftFrame, values=classroomValues)
    classroomDropdown.grid(row=0, column=1, padx=(10, 0), pady=2, sticky="ew")
    classroomDropdown.configure(command=lambda value: (classroomSelect(value)))

    # Classroom Display
    leftFrame.rowconfigure(1, weight=1)
    classroomDisplay = ctk.CTkTextbox(leftFrame, fg_color="#ffffff", border_width=0, text_color="#000000", state="disabled", font=("Segoe UI", 28))
    classroomDisplay.grid(column=0, row=1, columnspan=2, sticky="nsew", pady=(8, 0))

    # New Classroom Button
    newClassroomButton = ctk.CTkButton(leftFrame, text="New Classroom", fg_color="#ffffff", border_width=0, text_color="#000000", corner_radius=50, height=50, font=("Segoe UI", 16), command=lambda: sg_classroomCreation(sgWindow))
    newClassroomButton.grid(row=2, sticky="ews", pady=10, columnspan=2)

    ## Right Frame ##
    sgWindow.columnconfigure(1, weight=1)
    rightFrame = ctk.CTkFrame(sgWindow, fg_color="#43aee3")
    rightFrame.grid(sticky="nswe", padx=(5, 10), pady=10, column=1, row=0)

    # Criteria Dropdown
    rightFrame.columnconfigure(0, weight=1)
    criteriaValues = ["Select Criteria", "Efficiency"]
    criteriaDropdown = CoolCombobox(rightFrame, values=criteriaValues)
    criteriaDropdown.grid(row=0, column=0, padx=(0, 10), pady=2, sticky="ew")

    # Group Size Entry
    groupSizeEntry = ctk.CTkEntry(rightFrame, fg_color="#ffffff", border_width=0, text_color="#000000", justify="center", placeholder_text="Group Size", width=80, height=44)
    groupSizeEntry.grid(row=0, column=1, padx=(0, 10), pady=2)

    # Go Button TODO Add icon
    goButton = IconButton(rightFrame, iconPath="go.png", command=goClick)
    goButton.grid(row=0, column=2, sticky="e")

    # Custom Instructions Window
    rightFrame.rowconfigure(1, weight=1)
    customInstructionBox = ctk.CTkTextbox(rightFrame, fg_color="#ffffff", border_width=0, text_color="#000000", font=("Segoe UI", 16))
    customInstructionBox.grid(column=0, row=1, columnspan=3, sticky="nsew", pady=(8, 0))
    textboxDefaultText(customInstructionBox, "Input custom instructions here")

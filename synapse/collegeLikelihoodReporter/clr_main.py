"""
================================================================================
PROJECT: Synapse GUI V3
APPLICATION: Student Grouper V2
================================================================================
Author: Oliver RJ | 10Oliver28@gmail.com
Date Created: Mar 19, 2026
Last Updated: April 20, 2026
Purpose: Automated student grouping application that reads student data,
         condenses information using OpenAI API, and generates balanced
         groups based on specified criteria and group size.

DISCLAIMER: Large portions of comments in this file
            were generated using AI assistance.
================================================================================
"""

import os
from pathlib import Path
from customtkinter import filedialog
import customtkinter as ctk
import copy
import json
import threading
import queue
import time
import ast
import requests
import shutil
import pymupdf
from synapse.studentGrouper.sg_classroomCreation import sg_classroomCreation
from synapse.utilities import feedbackPlacer, defaultGeometry, BASE_DIR, backButtonFunction, onClose, IconButton, CoolCombobox, resizeWidget, listDirectory, textboxDefaultText, SystemMessage, llmCall, ExpandedCombobox, jsonCleaner, cleanAverage

def collegeLikelihoodReporter(rootWindow):

    #Functional----------------------------------------------------------------------------------

    with open(Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "collegeDictionary.pydata"), "r") as f:
        collegeDict = ast.literal_eval(f.read())

    with open(Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "likelihoodReportSchema.json"), "r") as file:
        targetSchema = json.load(file)

    targetCollege = None

    scoreGenerationInstructions = (
        "You will be given a student transcript and relevent metrics for their selected college. You will generate a score representing how likely it is for the student to be accepted at that school as a percentage, but omit the percentage sign. Generate one number and nothing else."
    )
    reportGenerationInstructions = (
        "Return ONLY valid JSON. Do not include markdown, explanations, or extra keys.\n\n"
        "Use this exact top-level structure and key names:\n\n"
        "1) collegeName\n"
        "Type: string\n"
        "Meaning: the full official college name.\n\n"
        "2) estimatedChancePercent\n"
        "Type: number from 0 to 100\n"
        "Meaning: the estimated chance of acceptance as a percent number. Do NOT include the percent sign.\n\n"
        "3) overview\n"
        "Type: string\n"
        "Format: paragraph style\n"
        "Meaning: 1 to 3 paragraphs explaining why the estimate is what it is. Include both strengths and constraints. No bullet points here.\n\n"
        "4) areasForImprovement\n"
        "Type: array of sections\n"
        "Format: bullet style with subsections\n"
        "Meaning: each section is an object with:\n"
        "- sectionTitle (string, title style)\n"
        "- bullets (array of strings)\n"
        "Bullets should be action-oriented and start with a verb when possible. Keep each bullet to one sentence.\n\n"
        "Output must be parseable JSON and match these keys exactly."
    )

    def collegeInfoGrabber():
        scorecardURL = (
            f"https://api.data.gov/ed/collegescorecard/v1/schools?"
            f"api_key={os.environ.get('SCORECARD_API_KEY')}"
            f"&id={collegeDict[targetCollege]}")
        cleanScorecard = jsonCleaner(requests.get(scorecardURL).json())
        collegeDataMin = json.dumps(cleanScorecard, separators=(",", ":"))
        return collegeDataMin

    def goClick():
        # Error Catching
        if studentProfilesDropdown.get() != "Select Student" and studentProfilesDropdown.get() != "New Student":
            studentName = studentProfilesDropdown.get()
        else:
            SystemMessage(clrWindow, "Please Select A Student")
            return

        if targetCollege == None:
            SystemMessage(clrWindow, "Please Select A Valid College")
            return

        goButton.configure(state="disabled")
        contextBox.configure(state="normal")
        contextBox.configure(text_color="#000000")
        contextBox.delete(0.0, "end")

        contextBox.insert("end", "Working...")

        with open(Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "profiles" / studentName / "profile.json")) as file:
            studentProfile = file.read()

        # Score Collecting
        aggregateQueue = queue.Queue()
        aggregatePrompt = f"Instructions: {scoreGenerationInstructions}, Student Profile: {json.dumps(studentProfile)}, College Data: {collegeInfoGrabber()}"

        def delivery(report):
            contextBox.configure(state="normal")
            contextBox.configure(text_color="#000000")
            contextBox.delete(0.0, "end")

            contextBox.insert("end", f"{report['collegeName']} | {report['estimatedChancePercent']}%\n\n")
            contextBox.insert("end", f"{report['overview']}\n\n\n")

            for section in report["areasForImprovement"]:
                contextBox.insert("end", f"{section['sectionTitle']}\n\n")

                for bullet in section["bullets"]:
                    contextBox.insert("end", f"- {bullet}\n\n")

                contextBox.insert("end", "\n")

        def aggregateWorker():
            response = llmCall("OpenAI", "low", aggregatePrompt)
            aggregateQueue.put(response)

        def monitor():
            certainty = 7
            while aggregateQueue.qsize() < certainty:
                time.sleep(0.1)
            score = cleanAverage([aggregateQueue.get() for _ in range(certainty)])

            # Report Generation
            reportPrompt = f"Instructions: {reportGenerationInstructions}, Example: {json.dumps(targetSchema)}, College: {targetCollege}, Student Profile: {studentProfile}, Score: {score}"
            report = llmCall("OpenAI", "high", reportPrompt)
            #print(report)
            delivery(report=report)

        for i in range(25):
            aggregateProcess = threading.Thread(target=aggregateWorker, daemon=True).start()

        threading.Thread(target=monitor, daemon=True).start()

    def addStudent():
        if studentProfilesDropdown.get() != "New Student":
            return

        destination = BASE_DIR / "collegeLikelihoodReporter" / "info" / "rawTranscriptData"
        dataFolderPath = BASE_DIR / "collegeLikelihoodReporter" / "info" / "rawTranscriptData"

        filePath = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[
                ("PDF files", "*.pdf")
            ])

        def resultHandler():
            if not profileBuilderQueue.empty():
                #print("\nItem In Queue\n")
                newProfile = profileBuilderQueue.get()

                nameData = newProfile["profile"]["personalInformation"]["name"]
                firstName = nameData["first"]
                lastName = nameData["last"]

                studentFolder = Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "profiles" / f"{firstName} {lastName}")
                studentFolder.mkdir(parents=True, exist_ok=True)

                with open(Path(studentFolder / "profile.json"), "w") as file:
                    file.write(json.dumps(newProfile, indent=4))

                feedbackPlacer(contextBox, "Done")
                time.sleep(5)
                feedbackPlacer(contextBox, "Results will be shown here")

                for file in dataFolderPath.iterdir():
                    file.unlink()

            else:
                clrWindow.after(200, resultHandler)

        def profileBuilder():
            profileInstructions = (
                "You are a precise data-mapper. Convert the “Completed Common App” into the “Target Outline Schema”."
                "Rules:"
                "- Do not invent data. If missing, leave fields null or omit optional fields."
                "- Follow the JSON Schema exactly (types, required keys, maxLength)."
                "- For array sections (e.g., activities, honors), include as many items as present in source. If none, return []."
                "- Keep numbers as numbers; dates as strings unless otherwise specified."
                "- Do not include extra keys; additionalProperties are not allowed."
                "- Never omit the personal essay or challenges and circumstances fields."
            )

            profileData = []
            print("\nBuilding Profile\n")

            with open(Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "studentProfileSchema.json")) as file:
                targetSchema = json.dumps(json.load(file))

            for file in listDirectory(dataFolderPath):
                doc = pymupdf.open(f"{dataFolderPath}/{file}")

                for page in doc:
                    text = page.get_text()
                    profileData.append(text)

            profileCompletion = llmCall("OpenAI", "high", f"Instructions: {profileInstructions}, Profile Data: {profileData}, Target Schema: {targetSchema}")
            #print(json.dumps(profileCompletion, indent=4))
            profileBuilderQueue.put(profileCompletion)
            #resultHandler()
            return profileCompletion

        if filePath:
            feedbackPlacer(contextBox, "Building Profile...")
            shutil.copy(filePath, destination)

            profileBuilderQueue = queue.Queue()
            profileBuilderProcess = threading.Thread(target=profileBuilder, daemon=True).start()
            clrWindow.after(200, resultHandler)

    #UI------------------------------------------------------------------------------------------

    rootWindow.withdraw()
    clrWindow = ctk.CTkToplevel(rootWindow)
    clrWindow.title("College Likelihood Reporter")
    defaultGeometry(clrWindow)
    clrWindow.rowconfigure(0, weight=0)
    clrWindow.protocol("WM_DELETE_WINDOW", onClose(clrWindow, rootWindow))

    # Context Box
    clrWindow.rowconfigure(1, weight=1)
    contextBox = ctk.CTkTextbox(clrWindow, fg_color="#ffffff", border_width=0, text_color="#000000", font=("Segoe UI", 16), state="disabled")
    contextBox.grid(column=0, row=1, sticky="nsew", padx=10, pady=(5, 10))
    textboxDefaultText(contextBox, "Results will be shown here")

    ## Top Frame ##
    clrWindow.columnconfigure(0, weight=1)
    topFrame = ctk.CTkFrame(clrWindow, fg_color="#43aee3")
    topFrame.grid(sticky="new", padx=10, pady=(10, 5), column=0, row=0)

    # Back Button
    backButton = backButtonFunction(topFrame, clrWindow, rootWindow)

    # Student Dropdown
    topFrame.columnconfigure(1, weight=1)
    studentProfiles = listDirectory(Path(BASE_DIR / "collegeLikelihoodReporter" / "info" / "profiles"))
    studentProfiles.insert(0, "Select Student")
    studentProfiles.append("New Student")

    studentProfilesDropdown = CoolCombobox(topFrame, values=studentProfiles)
    studentProfilesDropdown.grid(row=0, column=1, padx=(10, 5), pady=2, sticky="ew")
    studentProfilesDropdown.configure(command=lambda value: addStudent())

    # Go Button TODO Add icon
    goButton = IconButton(topFrame, iconPath="go.png", command=goClick)
    goButton.grid(row=0, column=3, sticky="e")

    # College Dropdown
    topFrame.columnconfigure(2, weight=1)

    def collegeTargeter(value):
        nonlocal targetCollege
        targetCollege = value

    collegeDropdown = ExpandedCombobox(topFrame, hint="Search Colleges", values=list(collegeDict.keys()), command=collegeTargeter)
    collegeDropdown.grid(column=2, row=0, padx=(5, 10), pady=2, sticky="ew")
    collegeDropdown.bind("<Return>", resizeWidget(collegeDropdown))
    collegeDropdown.bind("<FocusOut>", resizeWidget(collegeDropdown))

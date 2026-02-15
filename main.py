from tkinter import *
from tkinter import filedialog
from tkinter import ttk
import tkinter as tk
import subprocess
import sys
import shutil
import os
from pathlib import Path
import ast
import json

BASE_DIR = Path(__file__).parent

def defaultGeometry(window, geometry="800x600"):
    width, height = map(int, geometry.split('x'))
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")

root = Tk()
root.title("Synapse GUI V2")
defaultGeometry(root)
root.configure(bg="#43aee3")

inLabels = {}

def selectSG():
    multipleFiles = False
    working = True

    def on_close():
        windowSG.destroy()
        root.deiconify()

    def commitClick():
        nameValue = nameField.get()
        infoValue = infoField.get("1.0", "end")

        with open(f"{BASE_DIR}/studentGrouper/txt/studentData/{nameValue}.txt", "w") as file:
            file.write(infoValue)

        nameField.delete(0, END)
        infoField.delete("1.0", "end")

    def executeClick():
        nonlocal working
        working = True

        # Create a single blinking label
        working_label = Label(windowSG, text="Working...", bg="#eaeaee")
        working_label.grid(row=1, column=3, padx=10, pady=(10, 0))
        print("working")

        # Start main.py process
        subprocess.Popen([sys.executable, "studentGrouper/main.py"])
        checkCompletions(0, working_label)

    def checkCompletions(counter, working_label):
        nonlocal working

        # Blink effect
        if working:
            color = "#1185ac" if counter % 2 == 0 else "#eaeaee"
            working_label.config(bg=color)

        # Check if files exist
        if os.listdir("studentGrouper/txt/completions"):
            download.config(state=NORMAL)
            working = False
            working_label.destroy()  # Remove the "Working..." label

        elif counter < 120:
            windowSG.after(1000, lambda: checkCompletions(counter + 1, working_label))

    def downloadClick():
        nonlocal multipleFiles
        # Check again if multiple files exist
        if len(os.listdir("studentGrouper/txt/completions")) > 1:
            multipleFiles = True

        if multipleFiles:
            # Copy entire folder
            destination = filedialog.askdirectory()
            if destination:
                sourcePath = BASE_DIR / "studentGrouper" / "txt" / "completions"
                shutil.copytree(sourcePath, os.path.join(destination, "completions"), dirs_exist_ok=True)

        else:
            # Copy first file
            files = os.listdir(BASE_DIR / "studentGrouper" / "txt" / "completions")
            destination = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])

            if destination and files:
                sourcePath = BASE_DIR / "studentGrouper" / "txt" / "completions" / files[0]
                shutil.copyfile(sourcePath, destination)

    def setupClick():
        pass

    def focusBehavior(event):
        widget = event.widget
        try:
            if str(event.type) == "FocusIn" or str(event.type) == "9":
                if widget.get() == inLabels[widget]:
                    widget.delete(0, "end")
                    widget.config(fg="black")

            elif str(event.type) == "FocusOut" or str(event.type) == "10":
                if widget.get() == "":
                    widget.insert(0, inLabels[widget])
                    widget.config(fg="grey")

        except TypeError:
            if str(event.type) == "FocusIn" or str(event.type) == "9":
                if widget.get("1.0", "end-1c") == inLabels[widget]:
                    widget.delete(1.0, "end")
                    widget.config(fg="black")

            elif str(event.type) == "FocusOut" or str(event.type) == "10":
                if widget.get("1.0", "end-1c") == "":
                    widget.insert(1.0, inLabels[widget])
                    widget.config(fg="grey")

    root.withdraw()
    windowSG = Toplevel()
    windowSG.title("Student Grouper")
    defaultGeometry(windowSG)
    windowSG.configure(bg="#43aee3")
    windowSG.protocol("WM_DELETE_WINDOW", on_close)

    windowSG.grid_rowconfigure(2, weight=1)
    windowSG.grid_columnconfigure(2, weight=1)

    classOptions = ["Placeholder0", "Placeholder1", "Placeholder2"]

    classDropdown = ttk.Combobox(windowSG, values=classOptions, state="readonly", width=52)
    classDropdown.grid(row=0, column=0, padx=10, pady=(10, 0))
    classDropdown.set("Coming Soon")

    nameField = Entry(windowSG, width=55, fg="grey")
    nameField.grid(row=1, column=0, padx=0, pady=(10, 0))
    inLabels[nameField] = "Name"
    nameField.insert(0, inLabels[nameField])
    for i in ("<FocusIn>", "<FocusOut>"):
        nameField.bind(i, focusBehavior)

    infoField = Text(windowSG, height=1, fg="grey", wrap="word")
    infoField.grid(row=2, column=0, columnspan=5, padx=10, pady=10, sticky="nsew")
    inLabels[infoField] = "Content"
    infoField.insert(1.0, inLabels[infoField])
    for i in ("<FocusIn>", "<FocusOut>"):
        infoField.bind(i, focusBehavior)

    windowSG.grid_columnconfigure(1, weight=1)
    setup = Button(windowSG, text="Setup", padx=45, height=3, command=setupClick)
    setup.grid(row=0, rowspan=2, column=1, padx=10, pady=(10, 0), sticky="ew")

    windowSG.grid_columnconfigure(2, weight=1)
    commit = Button(windowSG, text="Commit", padx=45, height=3, command=commitClick)
    commit.grid(row=0, rowspan=2, column=2, padx=10, pady=(10, 0), sticky="ew")

    windowSG.grid_columnconfigure(3, weight=1)
    execute = Button(windowSG, text="Execute", padx=45, height=3, command=executeClick)
    execute.grid(row=0, rowspan=2, column=3, padx=10, pady=(10, 0), sticky="ew")

    windowSG.grid_columnconfigure(4, weight=1)
    download = Button(windowSG, text="Download", padx=45, height=3, command=downloadClick, state=DISABLED)
    download.grid(row=0, rowspan=2, column=4, padx=10, pady=(10, 0), sticky="ew")

    if len(os.listdir("studentGrouper/txt/completions")) != 0:
        download.config(state=NORMAL)

    if len(os.listdir("studentGrouper/txt/completions")) > 1:
        multipleFiles = True

def selectCLR():
    def on_close():
        windowCLR.destroy()
        root.deiconify()

    def focusBehavior(event):
        widget = event.widget
        try:
            if str(event.type) == "FocusIn" or str(event.type) == "9":
                if widget.get() == inLabels[widget]:
                    widget.delete(0, "end")

            elif str(event.type) == "FocusOut" or str(event.type) == "10":
                if widget.get() == "":
                    widget.insert(0, inLabels[widget])

        except TypeError:
            if str(event.type) == "FocusIn" or str(event.type) == "9":
                if widget.get("1.0", "end-1c") == inLabels[widget]:
                    widget.delete(1.0, "end")

            elif str(event.type) == "FocusOut" or str(event.type) == "10":
                if widget.get("1.0", "end-1c") == "":
                    widget.insert(1.0, inLabels[widget])

    def dropdownFilter(data: list, dropdown: Widget, idleText: str):
        dropdown["values"] = data

        inLabels[dropdown] = idleText
        dropdown.insert(0, inLabels[dropdown])
        for i in ("<FocusIn>", "<FocusOut>"):
            dropdown.bind(i, focusBehavior)

        def handler(event):
            newData = []
            typed = dropdown.get().strip().lower()

            if typed == "" or typed == idleText.lower():
                dropdown["values"] = sorted(data)
                return

            else:
                for item in data:
                    if typed in item.lower():
                        newData.append(item)

                dropdown["values"] = sorted(newData)

        return handler

    def statusUpdate(widget: Widget, message: str):
        widget.config(state=tk.NORMAL)

        try:
            widget.delete(0, "end")
            widget.insert(0, message)

        except tk.TclError:
            widget.delete("1.0", "end")
            widget.insert("1.0", message)

        widget.config(state=tk.DISABLED)

    def uploadClick():
        destination = BASE_DIR / "collegeLikelihoodReporter" / "info" / "rawTranscriptData"

        filePath = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[
                ("PDF files", "*.pdf")
            ])

        if filePath:
            shutil.copy(filePath, destination)
            #print("Selected:", filePath)

    def runActivation(event):
        validStudentSelection = False
        validCollegeSelection = False
        transcriptData = False

        if any(transcriptDataFolderPath.iterdir()):
            transcriptData = True

        if collegeDict.get(collegeDropdown.get()) is not None:
            validCollegeSelection = True

        if studentSelection.get() in studentProfiles:
            validStudentSelection = True

        if (transcriptData or validStudentSelection) and validCollegeSelection:
            run.config(state=NORMAL)

        #print(transcriptData, validCollegeSelection, validStudentSelection)

    def runClick():
        print("Running")
        profileExists = False
        multipleStudentProfiles = False
        collegeName = collegeDropdown.get()
        collegeID = collegeDict[collegeName]
        studentName = studentSelection.get()
        transcriptCollectorPath = Path(BASE_DIR) / "collegeLikelihoodReporter" / "transcriptCollector.py"
        mainPath = Path(BASE_DIR) / "collegeLikelihoodReporter" / "main.py"

        if any(transcriptDataFolderPath.iterdir()):
            statusUpdate(infoField, "Building Profile")
            infoField.update_idletasks()
            result = subprocess.run([sys.executable, str(transcriptCollectorPath)], capture_output=True, text=True, check=True)

            namePayload = json.loads(result.stdout.strip().splitlines()[-1])
            first = namePayload["first"]
            last = namePayload["last"]
            studentName = first + " " + last
            statusUpdate(infoField, "Cleaning Up")
            infoField.update_idletasks()

            for item in transcriptDataFolderPath.iterdir():
                item.unlink()

        statusUpdate(infoField, "Building Report. This can take a few minutes.")
        infoField.update_idletasks()
        subprocess.run([sys.executable, str(mainPath), "--collegeId", str(collegeID), "--collegeName", collegeName, "--studentName", studentName], check=True)

        with open(f"{BASE_DIR}/collegeLikelihoodReporter/info/profiles/{studentName}/{collegeName} Report.json") as file:
            rawReport = json.load(file)

        cleanReport = (
            f"{rawReport['collegeName']} | {rawReport['estimatedChancePercent']}% Chance of Acceptance\n\n\n"
            f"Overview: \n\n"
            f"{rawReport['overview']}\n\n"
            f"Areas for Improvement:\n"
        )

        for section in rawReport["areasForImprovement"]:
            cleanReport += f"\n{section['sectionTitle']}\n\n"

            for bullet in section["bullets"]:
                cleanReport += f"• {bullet}\n\n"

        infoField.config(state=tk.NORMAL)
        infoField.delete("1.0", "end")
        infoField.insert("1.0", cleanReport)
        infoField.config(state=tk.DISABLED)


    def downloadClick():
        destination = BASE_DIR / "collegeLikelihoodReporter" / "info" / "rawTranscriptData"

        filePath = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[
                ("PDF files", "*.pdf")
            ])

        if filePath:
            shutil.copy(filePath, destination)
            #print("Selected:", filePath)

    def settingsClick():
        pass

    root.withdraw()
    windowCLR = Toplevel()
    windowCLR.title("College Likelihood Reporter")
    defaultGeometry(windowCLR)
    windowCLR.configure(bg="#43aee3")
    windowCLR.protocol("WM_DELETE_WINDOW", on_close)

    windowCLR.grid_rowconfigure(1, weight=1)
    windowCLR.grid_columnconfigure(1, weight=1)

    ###

    header = Frame(windowCLR, bg="#43aee3", height=21)
    header.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
    header.grid_columnconfigure(1, weight=1)

    ###

    sidebar = Frame(windowCLR, bg="#43aee3", height=21, width="15",)
    sidebar.grid(row=1, column=0, padx=10, pady=10, sticky="nw")

    ###

    settingsFrame = Frame(header, width=21, height=21)
    settingsFrame.grid(row=0, column=0, columnspan=1, padx=0, pady=0, sticky="ew")
    settingsFrame.grid_propagate(False)

    ###

    with open(f"{BASE_DIR}/collegeLikelihoodReporter/info/collegeDictionary.pydata", "r") as f:
        collegeDict = ast.literal_eval(f.read())

    collegeDropdown = ttk.Combobox(header)
    collegeDropdown.grid(row=0, column=1, padx=(5, 0), pady=0, sticky="ew")
    collegeDropdown.bind("<<ComboboxSelected>>", runActivation)

    handler = dropdownFilter(list(collegeDict.keys()), collegeDropdown, "College")
    collegeDropdown.bind("<KeyRelease>", handler)

    ###

    referenceThickness = collegeDropdown.winfo_reqheight()

    ###

    settings = Button(settingsFrame, padx=25, pady=0, command=settingsClick)
    settings.place(x=0, y=0, width="21", height="21")

    ###

    studentProfilePath = BASE_DIR / "collegeLikelihoodReporter" / "info" / "profiles"
    studentProfiles = [p.name for p in studentProfilePath.iterdir()]

    studentSelection = ttk.Combobox(sidebar, width=sidebar.winfo_reqwidth())
    studentSelection.grid(row=0, column=0, pady=(0, 10), sticky="")
    studentSelection.bind("<<ComboboxSelected>>", runActivation)

    handler = dropdownFilter(studentProfiles, studentSelection, "Student")
    studentSelection.bind("<KeyRelease>", handler)

    ###

    upload = Button(sidebar, width=sidebar.winfo_reqwidth(), text="Upload", pady=10, command=uploadClick)
    upload.grid(row=1, column=0, sticky="nw")

    transcriptDataFolderPath = BASE_DIR / "collegeLikelihoodReporter" / "info" / "rawTranscriptData"

    ###

    run = Button(sidebar, width=sidebar.winfo_reqwidth(), text="Run", pady=10, command=runClick, state=DISABLED)
    run.grid(row=2, column=0, pady=10, sticky="nw")
    #studentProfiles = None

    ###

    download = Button(sidebar, width=sidebar.winfo_reqwidth(), text="Download", pady=10, command=downloadClick)
    download.grid(row=3, column=0, sticky="nw")

    ###

    infoField = Text(windowCLR, height=1, fg="black", wrap="word", state=DISABLED)
    infoField.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

launchStudentGrouper = Button(root, text="Student Grouper", padx=20, pady=10, bg="#eaeaee", command=selectSG)
launchStudentGrouper.grid(row=0, column=0, padx=10, pady=10)

launchCollegeLikelihoodReporter = Button(root, text="College Likelihood Reporter", padx=20, pady=10, bg="#eaeaee", command=selectCLR)
launchCollegeLikelihoodReporter.grid(row=0, column=2, padx=10, pady=10)

root.mainloop()

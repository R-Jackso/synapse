from tkinter import *
from tkinter import filedialog
import tkinter as tk
import subprocess
import sys
import shutil
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

def defaultGeometry(window, geometry="800x600"):
    width, height = map(int, geometry.split('x'))
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))
    window.geometry(f"{width}x{height}+{x}+{y}")

root = Tk()
root.title("Synapse GUI V1")
defaultGeometry(root)
root.configure(bg="#43aee3")

inLabels = {}

def selectSG():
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
        print("working")
        subprocess.Popen([sys.executable, "studentGrouper/main.py"])

    def downloadClick():
        files = os.listdir(BASE_DIR / "studentGrouper" / "txt" / "completions")
        destination = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])

        if destination and files:
            sourcePath = BASE_DIR / "studentGrouper" / "txt" / "completions" / files[0]
            shutil.copyfile(sourcePath, destination)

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
    windowSG.grid_columnconfigure(0, weight=1)

    nameField = Entry(windowSG, width=55, fg="grey")
    nameField.grid(row=1, column=0, padx=10, pady=(10, 0))
    inLabels[nameField] = "Name"
    nameField.insert(0, inLabels[nameField])
    for i in ("<FocusIn>", "<FocusOut>"):
        nameField.bind(i, focusBehavior)

    infoField = Text(windowSG, height=1, fg="grey", wrap="word")
    infoField.grid(row=2, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
    inLabels[infoField] = "Content"
    infoField.insert(1.0, inLabels[infoField])
    for i in ("<FocusIn>", "<FocusOut>"):
        infoField.bind(i, focusBehavior)

    commit = Button(windowSG, text="Commit", padx=45, height=3, command=commitClick)
    commit.grid(row=0, column=1, padx=10, pady=(10, 0), sticky="ew")

    execute = Button(windowSG, text="Execute", padx=45, height=3, command=executeClick)
    execute.grid(row=0, column=2, padx=10, pady=(10, 0), sticky="ew")

    download = Button(windowSG, text="Download", padx=45, height=3, command=downloadClick)
    download.grid(row=0, column=3, padx=10, pady=(10, 0), sticky="ew")

launchStudentGrouper = Button(root, text="Student Grouper", padx=20, pady=10, bg="#eaeaee", command=selectSG)
launchStudentGrouper.grid(row=0, column=0, padx=10, pady=10)

root.mainloop()

import tkinter as tk
from tkinter import *
from tkinter import filedialog
from tkinter import ttk
import subprocess
import sys
import shutil
import os
from pathlib import Path
import json

BASE_DIR = Path(__file__).parent

with open(f"{BASE_DIR}/info/likelihoodReportSchema.json") as file:
    targetSchema = json.load(file)

print(targetSchema)

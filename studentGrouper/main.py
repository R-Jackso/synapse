"""
Synapse - Student Grouper (V2, command-line component)

This program is designed to process information from teachers containing information about their students
and use it to sort them into groups based on criteria chosen by the teacher.

Author: Oliver Rich-Jackson | 10Oliver28@gmail.com
Date: 4/19/25
"""

# To add-- Make it so you can upload any file type and it will read it as text

from pathlib import Path
from dotenv import load_dotenv
import os
import sys
from openai import OpenAI
import openai
import argparse


load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument("--groupSize", required=True, type=int)
parser.add_argument("--classSelection", required=True, type=str)
args = parser.parse_args()

collegeId = args.collegeId
collegeName = args.collegeName
studentName = args.studentName

# how many times the program will try to group the students before timing out
maxRunNum = 5
# number of students in each group
groupSize = args.groupSize
# which class is to be grouped
classNum = args.classSelection
# how students should be grouped
groupingCriteriaChoice = "default"

client = client = (
    OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
)
grouping = True
maxRunNumExceeded = True
cleanResponse = ""
condensedData = []
BASE_DIR = Path(__file__).parent
folderPath = BASE_DIR / "txt" / "studentData" / classNum
names = []
rawData = []

# fills the names and rawData lists
for filename in os.listdir(folderPath):
    filePath = os.path.join(folderPath, filename)

    if os.path.isfile(filePath):
        names.append(filename.removesuffix(".txt"))

        with open(filePath, 'r') as f:
            rawData.append(f.read())

# selects the criteria used to group
if groupingCriteriaChoice == "default":

    with open(BASE_DIR / "txt" / "defaultCondensationCriteria", encoding="utf-8") as file:
        condensationCriteria = file.read()

    with open(BASE_DIR / "txt" / "defaultGroupingCriteria", encoding="utf-8") as file:
        groupingCriteria = file.read()

else:
    print("Error: Criteria improperly set")
    sys.exit()

# loops through the data associatad with the students and boils it down to usable amounts
for item in rawData:
    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "system", "content": condensationCriteria},
            {"role": "user", "content": item}
        ])
    condensedData.append(response.choices[0].message.content.strip())

# puts the names and data into a dictionary
info = dict(zip(names, condensedData))
#print(f"\n{info}")

# loops through until each student is listed exactly once
for i in range(maxRunNum):

    # uses the dictionary to group the students
    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "assistant", "content": cleanResponse},
            {"role": "system", "content": groupingCriteria + groupSize},
            {"role": "user", "content": str(info)}
        ])
    cleanResponse = response.choices[0].message.content.strip()

    # catches students appearing the incorrect number of times and tries again
    for name in names:
        if cleanResponse.count(name) == 1:
            maxRunNumExceeded = False

        elif cleanResponse.count(name) == 0:
            groupingCriteria += f"\n\n --'{name}' is missing. INCLUDE ALL STUDENTS!."
            print(f"\nError: Missing Student ({name}), Retrying")

        else:
            groupingCriteria += f"\n\n --'{name}' appears multiple times. EACH STUDENT SHOULD BE LISTED ONCE!"
            print("\nError: Student ({name}) Repeated, Retrying")

if maxRunNumExceeded:
    print("\nError: Maximum Number of Runs Exceeded")

else:
    completionsDir = BASE_DIR / "txt" / "completions"
    completionsDir.mkdir(parents=True, exist_ok=True)  # Ensure the directory exists

    base_filename = "groupedStudents"
    file_ext = ""
    output_file = completionsDir / base_filename

    # Find a unique filename
    counter = 1
    while output_file.exists():
        output_file = completionsDir / f"{base_filename}_{counter}"
        counter += 1

    with open(str(output_file) + ".md", "w", encoding="utf-8") as file:
        file.write(cleanResponse)

import requests
import os
import tiktoken
import json
from openai import OpenAI
import argparse
from dotenv import load_dotenv

load_dotenv()


# TODO
# Token Limiters so it never hits the context window cap
parser = argparse.ArgumentParser()
parser.add_argument("--collegeId", required=True, type=int)
parser.add_argument("--collegeName", required=True, type=str)
parser.add_argument("--studentName", required=True, type=str)
args = parser.parse_args()

collegeId = args.collegeId
collegeName = args.collegeName
studentName = args.studentName
testMode = False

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

scorecardURL = (
    f"https://api.data.gov/ed/collegescorecard/v1/schools?"
    f"api_key={os.environ.get('SCORECARD_API_KEY')}"
    f"&id={collegeId}")
scoreGenerationInstructions = (
    "You will be given a student transcript and relevent metrics for their selected college. You will generate a score representing how likely it is for the student to be accepted at that school as a percentage, but omit the percentage sign. Generate one number and nothing else."
)
reportGenerationInstructions = """
Return ONLY valid JSON. Do not include markdown, explanations, or extra keys.

Use this exact top-level structure and key names:

1) collegeName
Type: string
Meaning: the full official college name.

2) estimatedChancePercent
Type: number from 0 to 100
Meaning: the estimated chance of acceptance as a percent number. Do NOT include the percent sign.

3) overview
Type: string
Format: paragraph style
Meaning: 1 to 3 paragraphs explaining why the estimate is what it is. Include both strengths and constraints. No bullet points here.

4) areasForImprovement
Type: array of sections
Format: bullet style with subsections
Meaning: each section is an object with:
 - sectionTitle (string, title style)
 - bullets (array of strings)
Bullets should be action-oriented and start with a verb when possible. Keep each bullet to one sentence.

Output must be parseable JSON and match these keys exactly.
"""
client = (
    OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
)
certainty = 25
aiLowModel = "gpt-5-nano"
aiHighModel = "gpt-5"
baseDir = os.path.dirname(os.path.abspath(__file__))
cleanScorecard = jsonCleaner(requests.get(scorecardURL).json())
collegeDataMin = json.dumps(cleanScorecard, separators=(",", ":"))

with open(f"{baseDir}/info/likelihoodReportSchema.json") as file:
    targetSchema = json.load(file)

with open(f"{baseDir}/info/profiles/{studentName}/profile.json") as file:
    studentTranscript = file.read()

if testMode:
    errorLog = ["test"]

    try:
        print(scoreGenerationInstructions)
    except:
        errorLog += "Score Generation Instructions Error"

    try:
        print(reportGenerationInstructions)
    except:
        errorLog += "Report Generation Instructions Error"

    try:
        print(studentTranscript)
    except:
        errorLog += "Student Transcript Error"

    try:
        print(collegeDataMin)
    except:
        errorLog += "Scorecard Error"

    collegeName = "test"
    generatedReport = str(errorLog)

else:
    scoreCollector = []
    print(f"\r0/{certainty} runs completed", end="", flush=True)

    for i in range(certainty):
        generatedScore = client.responses.create(
            model=aiLowModel,
            input=f"~Instructions: {scoreGenerationInstructions}~ ~Transcript: {studentTranscript}~ ~College Data: {collegeDataMin}",
            reasoning={ "effort": "low" },
            text={ "verbosity": "low" },
        )
        scoreCollector.append(float(generatedScore.output_text))
        print(f"\r{i+1}/{certainty} runs completed", end="", flush=True) #Dev
    likelyhoodScore = cleanAverage(scoreCollector)

    generatedReport = client.responses.create(
        model=aiHighModel,
        input=f"~Instructions: {reportGenerationInstructions}~ ~Example: {targetSchema}~ ~College: {collegeName}~ ~Student Transcript: {studentTranscript}~ ~Score: {likelyhoodScore}~",
        reasoning={"effort": "high"},
        text={"verbosity": "high", "format": {"type": "json_object"}}
    ).output_text

with open(f"{baseDir}/info/profiles/{studentName}/{collegeName} Report.json", "w", encoding="utf-8") as file:
    file.write(generatedReport)

import requests
import os
import tiktoken
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


# TO ADD
# Token Limiters so it never hits the context window cap
# Check to see if the college exists before doing all the stuff
collegeName = "Florida State University"
testMode = True

def tokenCount(text):
    return len(tiktoken.encoding_for_model(textModel).encode(text))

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
    f"&school.name={collegeName}")
scoreGenerationInstructions = (
    "You will be given a student transcript and relevent metrics for their selected college. You will generate a score representing how likely it is for the student to be accepted at that school as a percentage, but omit the percentage sign. Generate one number and nothing else."
)
reportGenerationInstructions = (
    "You will be given a number representing the percent chance a student being admitted to a given college. You will justify this score in a short report. The format is as follows: \n[College Name] -- Estimated Chance of Admittance: [score]% \nOverview: \n[overview of why the student recieved the score they did] \nAreas for Improvement: \n[ways to improve their score based on their transcript]"
)
client = (
    OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
)
certainty = 25
aiLowModel = "gpt-5-nano"
aiHighModel = "gpt-5"
baseDir = os.path.dirname(os.path.abspath(__file__))
cleanScorecard = jsonCleaner(requests.get(scorecardURL).json())

with open(f"{baseDir}/info/studentProfile.json") as file:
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
        print(json.dumps(cleanScorecard, separators=(",", ":")))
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
            input=f"~Instructions: {scoreGenerationInstructions}~ ~Transcript: {studentTranscript}~ ~College Data: {json.dumps(cleanScorecard, separators=(',', ':'))}",
            reasoning={ "effort": "low" },
            text={ "verbosity": "low" },
        )
        scoreCollector.append(float(generatedScore.output_text))
        print(f"\r{i+1}/{certainty} runs completed", end="", flush=True) #Dev
    likelyhoodScore = cleanAverage(scoreCollector)

    generatedReport = client.responses.create(
        model=aiHighModel,
        input=f"~Instructions: {reportGenerationInstructions}~ ~College: {collegeName}~ ~Student Transcript: {studentTranscript}~ ~Score: {likelyhoodScore}~",
        reasoning={"effort": "high"},
        text={"verbosity": "high"},
    ).output_text

with open(f"{baseDir}/info/completions/{collegeName} Results.md", "w", encoding="utf-8") as file:
    file.write(generatedReport)

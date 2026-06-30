from openai import OpenAI
import pymupdf
import fitz
import os
from pathlib import Path
import json
from dotenv import load_dotenv

load_dotenv()


client = (
    OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
)
instructions = "You are a precise data-mapper. Convert the “Completed Common App” into the “Target Outline Schema”." \
"Rules:" \
"- Do not invent data. If missing, leave fields null or omit optional fields." \
"- Follow the JSON Schema exactly (types, required keys, maxLength)." \
"- For array sections (e.g., activities, honors), include as many items as present in source. If none, return []." \
"- Keep numbers as numbers; dates as strings unless otherwise specified." \
"- Do not include extra keys; additionalProperties are not allowed." \
"- Never omit the personal essay or challenges and circumstances fields."

model = "gpt-5-nano"
baseDir = os.path.dirname(os.path.abspath(__file__))
folder = f"{baseDir}/info/rawTranscriptData"
content = []

with open(f"{baseDir}/info/studentProfileSchema.json") as file:
    targetSchema = json.load(file)

for fileName in os.listdir(folder):
    doc = pymupdf.open(f"{folder}/{fileName}")  # open a document
    with open(f"{baseDir}/info/output.txt", "ab") as out:  # create a text output
        for page in doc:  # iterate the document pages
            text = page.get_text().encode("utf-8")  # get plain text (is in UTF-8)
            out.write(text)  # write text of page
            content.append(text)

response = client.responses.create(
    model=model,
    input=f"~Instructions: {instructions}~ ~Source: {content}~ ~Schema: {targetSchema}~",
    reasoning={ "effort": "low" },
    text={
        "format": {
            "type": "json_object"}}
    )

with open(f"{baseDir}/info/studentProfile.json", "w") as file:
    file.write(response.output_text)

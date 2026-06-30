# Purpose

A note on this project. Synapse was built over my junior and senior years of high school, for a two-year program that replaces the traditional capstone and pairs a substantial research component with a deliverable that goes on public display. I started it soon after ChatGPT first became widely available, and many of the ethical questions now associated with generative AI only came into focus after I had already committed to the work. This product does not represent my views on how AI should be used or developed. It documents my effort and my growth as a developer, and I am proud of what it taught me.

---

# Synapse

Synapse is a desktop suite of AI tools for teachers, built by [Oliver Rich-Jackson](mailto:10Oliver28@gmail.com) under Synapse AI Applications. The goal is simple: take the repetitive, time-eating parts of a teacher's job and hand them to a language model, so teachers can spend their time teaching.

The suite ships as a single customtkinter desktop app (`app.py` plus the `synapse/` package) and includes two working tools:

- **Student Grouper** reads short, freeform descriptions a teacher writes about each student, then sorts the class into balanced groups based on a chosen strategy, returning a short rationale for every group.
- **College Likelihood Reporter (CLR)** ingests a student's Common Application PDFs, maps them into a structured profile, cross-references the target college against the U.S. Department of Education's College Scorecard, and produces an estimated chance of admission alongside concrete areas for improvement.

The home screen also includes a lightweight chat assistant for general teaching questions.

> The `toolSources/` directory holds the original standalone command-line versions of the two tools. They are kept as component sources so the lineage of the packaged app stays visible.

---

## Project Evolution (v1 to v3)

The git history of this repository is the real changelog. Each tagged release is a full snapshot of the project at that point in time, not a folder sitting next to the others. Check out `v1.0`, `v2.0`, or `v3.0` to see the codebase exactly as it was.

### v1.0 — tkinter, one tool

The first version was a single-purpose **tkinter** desktop app wrapped around the Student Grouper. A teacher typed a student's name and description, committed it to a text file, and hit "Execute." Behind the scenes the grouper condensed each student's writing with the OpenAI chat API, then looped, asking the model to form groups and retrying until every student appeared exactly once. It worked, but it was one window, one job.

### v2.0 — tkinter, two tools, a real pipeline

v2 grew the app into a launcher with two buttons. The big addition was the **College Likelihood Reporter**, which introduced an actual data pipeline: upload Common App PDFs, extract their text with PyMuPDF, and use the LLM to map that text into a strict `studentProfileSchema.json`. A separate step queried the College Scorecard API for the chosen school and ran multiple scoring passes to estimate admission likelihood. The pieces talked to each other through `subprocess` and `argparse`, and a builder script generated the name-to-id dictionary the college search relies on.

v2 is where the limits of stock tkinter started to show. Styling meant manual geometry math, placeholder text was faked with focus-in/focus-out event hacks, and blocking API calls froze the window while the model thought.

### v3.0 — the customtkinter rewrite

v3 is a ground-up rewrite and the current product. The headline change is the migration from **tkinter to customtkinter**.

Why migrate? Stock tkinter widgets look dated, don't support rounded corners or consistent theming, and force you to hand-manage color and layout on every widget. customtkinter ships modern, themeable widgets out of the box, which let Synapse adopt a consistent brand look (the cyan `#43aee3`, rounded buttons, a clean launchpad) and finally feel like a product instead of a prototype. Because customtkinter is still pure Python and lightweight, none of that came at the cost of portability.

The rewrite also forced a cleaner architecture:

- Everything moved into a proper `synapse/` package with a shared `utilities.py` housing reusable custom widgets (`IconButton`, `DynamicTextBox`, `ExpandedCombobox`, `CoolCombobox`, `SystemMessage`) and a single `llmCall()` helper.
- Both tools are now imported directly into one app instead of being launched as separate processes.
- LLM work runs on background threads with queues, so the UI no longer freezes during a request.
- The Student Grouper gained a **classroom** system for saving and reusing rosters.
- The build is packaging-aware (`sys._MEIPASS`) so it can be frozen into a standalone executable with PyInstaller.

---

## Setup

### 1. Install dependencies

```bash
git clone <your-repo-url>
cd synapse
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Get your API keys

**OpenAI (paid).** Create a key at <https://platform.openai.com/api-keys>. Synapse uses the OpenAI API for every tool, and usage is billed to your account (see the cost note below).

**College Scorecard / data.gov (free).** The College Likelihood Reporter pulls public college data from the U.S. Department of Education's College Scorecard API. Request a free key at <https://api.data.gov/signup/>. It arrives by email, usually within a minute, and there is no cost.

### 3. Create your `.env`

Copy the example file and paste your keys in:

```bash
cp .env.example .env
```

```
OPENAI_API_KEY=sk-...your key...
SCORECARD_API_KEY=...your data.gov key...
```

`.env` is listed in `.gitignore` and must never be committed.

### 4. Run it

```bash
python app.py
```

---

## Usage

### Synapse app (`app.py`)

Launching `app.py` opens the home screen. You can chat with the built-in assistant directly, or click the **launchpad** icon (top-left) to reveal the two tools.

### Student Grouper

1. Open the Student Grouper from the launchpad.
2. Pick a **classroom** from the dropdown, or click **New Classroom** to build one (add students by name and description, then save).
3. Choose a grouping **criteria** and enter a **group size**.
4. Optionally add custom instructions in the text box.
5. Press **Go**. The app sends the roster to the model and prints each group with a short rationale.

A ready-made **Sample Class** of fictitious students is included so you can try it immediately.

### College Likelihood Reporter

1. Open the College Likelihood Reporter from the launchpad.
2. Select an existing **student**, or choose **New Student** and upload that student's Common Application PDF(s). The app extracts the text and builds a structured profile automatically.
3. Search for and select a **college**.
4. Press **Go**. The app pulls the college's Scorecard data, runs several scoring passes, and produces an estimated chance of admission plus targeted areas for improvement.

A fictitious sample student (`Jordan Rivers`) and a fabricated sample transcript are included for testing.

### Standalone tools (`toolSources/`)

The scripts under `toolSources/` are the original command-line versions of each tool and can be run directly with Python. `collegeDictionaryBuilder.py` regenerates the full college name-to-id dictionary from the Scorecard API using your `SCORECARD_API_KEY`.

---

## A note on cost

**Running these tools makes real, paid calls to the OpenAI API.** The College Likelihood Reporter is especially heavy: it runs many scoring passes plus a profile-building and a report-generating call for a single report. Watch your usage and set spending limits on your OpenAI account. The College Scorecard / data.gov API is free.

---

## Sample data and assets

To keep this repository safe to publish, all student data here is fabricated. The included profile, sample transcript PDF, and sample classroom describe invented people and do not represent any real student. The brand logo and icons in `synapse/assets/` are simple placeholders; drop in your own artwork to restore the intended look. The bundled `collegeDictionary.pydata` is a small sample; run `collegeDictionaryBuilder.py` to generate the complete mapping.

---

## Screenshots

<!-- Add screenshots of the Synapse home screen, Student Grouper, and College Likelihood Reporter here. -->

| Home screen | Student Grouper | College Likelihood Reporter |
| --- | --- | --- |
| _screenshot coming soon_ | _screenshot coming soon_ | _screenshot coming soon_ |

---

## License

Released under the [MIT License](LICENSE).

## Credits

Icon attributions: Return icons created by Kiranshastry (Flaticon); Booster icons created by icon_small (Flaticon).
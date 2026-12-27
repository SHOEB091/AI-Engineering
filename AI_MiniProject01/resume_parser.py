"""
AI-Powered Resume Screening and Job Matching
--------------------------------------------
What this script does:
1. Sends a Job Description (JD) to Groq and extracts structured requirements.
2. Reads PDF and DOCX resumes from the "resumes" folder.
3. Uses Groq to convert each resume into structured candidate data.
4. Compares each candidate with the JD.
5. Ranks candidates by their match score.
6. Saves the results to output/results.json and output/results.csv.

Before running:
- Install dependencies:
    uv add groq pydantic python-dotenv pypdf python-docx
- Add GROQ_API_KEY=your_key to the .env file.
- Put PDF/DOCX resumes inside the "resumes" folder.
- Run:
    uv run python resume_parser.py
"""

# ----------------------------- 1. IMPORTS -----------------------------

import csv
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field, ValidationError
from pypdf import PdfReader
from docx import Document


# -------------------------- 2. CONFIGURATION --------------------------

# Load variables from the .env file in the project folder.
load_dotenv()

# Read the Groq API key without hardcoding it in this Python file.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY was not found. Add it to your project's .env file."
    )

# Create the Groq API client.
client = Groq(api_key=GROQ_API_KEY)

# This model ID is listed in Groq's supported-model documentation.
MODEL = "qwen/qwen3.8-27b"

# Folders are relative to the directory from which you run this script.
RESUME_FOLDER = Path("resumes")
OUTPUT_FOLDER = Path("output")


# ----------------------- 3. PYDANTIC DATA SCHEMAS ----------------------

# Pydantic models define the structure and validate the data returned by
# the LLM. The LLM returns JSON; Pydantic checks that JSON.


class JobDescription(BaseModel):
    """Structured information extracted from one job description."""

    role: str = "Not specified"
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    """One work experience or internship entry from a resume."""

    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    """Structured information extracted from one candidate's resume."""

    name: str | None = None
    email: str | None = None
    phone: str | None = None

    # Keep unknown experience as None. Do not guess or calculate it.
    total_experience_years: float | None = None

    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class MatchResult(BaseModel):
    """Structured result of comparing one resume with the job description."""

    candidate_name: str | None = None
    matching_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    experience_requirement_met: bool | None = None
    score: float = Field(ge=0, le=100)
    verdict: str


# ---------------------- 4. SHARED LLM HELPER ---------------------------

def ask_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and user prompt to Groq.

    System prompt = instructions for the LLM.
    User prompt   = the actual JD or resume text to analyze.

    Returns the assistant's response as text.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        # JSON mode asks the model to return a valid JSON object.
        # Pydantic validation below checks the actual fields and types.
        response_format={"type": "json_object"},
        temperature=0,
        max_tokens=900,
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The LLM returned an empty response.")

    return content


# -------------------- 5. JOB DESCRIPTION PARSER ------------------------

def parse_job_description(job_description_text: str) -> JobDescription:
    """
    Convert raw Job Description text into a validated JobDescription object.
    """

    # Generate a JSON schema from the Pydantic model.
    job_schema = JobDescription.model_json_schema()

    system_prompt = f"""
You are an expert HR assistant.

Read the job description and extract only information supported by its text.

Return one JSON object matching this Pydantic schema:
{json.dumps(job_schema, indent=2)}

Rules:
1. Do not return the schema itself. Return actual extracted values.
2. Do not invent skills, experience, qualifications, or responsibilities.
3. If minimum experience is not stated, return null.
4. If a list field has no information, return an empty list.
5. Separate required skills from preferred skills.
6. Do not treat general company marketing language as a job responsibility.
7. Return valid JSON only.
"""

    user_prompt = f"""
Analyze this Job Description:

{job_description_text}
"""

    # Ask the LLM to extract the JD information.
    raw_json = ask_llm(system_prompt, user_prompt)

    # Convert JSON text into a Python dictionary.
    job_data = json.loads(raw_json)

    # Validate the dictionary and create a JobDescription object.
    return JobDescription(**job_data)


# ------------------------- 6. RESUME READERS ---------------------------

def read_pdf(file_path: Path) -> str:
    """Extract selectable text from every page of a PDF."""

    reader = PdfReader(str(file_path))
    extracted_text = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            extracted_text.append(page_text)

    return "\n".join(extracted_text)


def read_docx(file_path: Path) -> str:
    """Extract text from DOCX paragraphs and tables."""

    document = Document(str(file_path))
    extracted_text = []

    # Read normal paragraphs.
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            extracted_text.append(paragraph.text)

    # Some resumes store skills or education inside tables.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    extracted_text.append(cell.text)

    return "\n".join(extracted_text)


def read_resume(file_path: Path) -> str:
    """
    Select the correct reader based on the file extension.

    Supported formats: PDF and DOCX.
    Scanned/image-only PDFs may need OCR; pypdf cannot read their image text.
    """

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return read_pdf(file_path)

    if extension == ".docx":
        return read_docx(file_path)

    raise ValueError(f"Unsupported resume format: {extension}")


# ------------------------- 7. RESUME PARSER ----------------------------

def parse_resume(resume_text: str) -> Resume:
    """
    Convert extracted resume text into a validated Resume object.
    """

    # Create the schema that tells the LLM which fields to extract.
    resume_schema = Resume.model_json_schema()

    system_prompt = f"""
You are an expert resume parser.

Extract candidate information from the resume based on meaning,
not only on exact section headings.

Return one JSON object matching this Pydantic schema:
{json.dumps(resume_schema, indent=2)}

Rules:
1. Do not invent information.
2. Use null when an individual value is unavailable.
3. Use an empty list when a list has no information.
4. Include internships in experiences, and identify them as internships
   in the role or description when the resume makes that clear.
5. Extract skills mentioned across the resume, including projects
   and work experience.
6. Do not assume internship or project duration is full-time experience.
7. Do not calculate total experience unless the dates clearly support it.
8. Return valid JSON only.
"""

    user_prompt = f"""
Parse the following resume:

{resume_text}
"""

    # Ask the LLM to extract candidate information.
    raw_json = ask_llm(system_prompt, user_prompt)

    # Parse JSON and validate it with the Resume model.
    resume_data = json.loads(raw_json)

    return Resume(**resume_data)


# ------------------------ 8. RESUME MATCHING ----------------------------

def final_score(job: JobDescription, resume: Resume) -> MatchResult:
    """
    Compare one candidate's structured resume with the structured JD.

    The LLM returns:
    - matching skills
    - missing required skills
    - experience requirement status
    - overall score from 0 to 100
    - short verdict
    """

    match_schema = MatchResult.model_json_schema()

    system_prompt = f"""
You are an evidence-based HR resume screening assistant.

Compare the candidate resume with the job description.

Return one JSON object matching this schema:
{json.dumps(match_schema, indent=2)}

Evaluation instructions:
1. Match skills by meaning, not only exact wording.
2. Put relevant required and preferred skills found in the resume
   into matching_skills.
3. Put important required skills not evidenced in the resume
   into missing_skills. Do not list every preferred skill as missing.
4. Set experience_requirement_met to null if the JD has no minimum
   experience requirement or the resume does not provide enough evidence.
5. Do not invent candidate experience or qualifications.
6. Consider relevant experience, required skills, education,
   projects, and responsibilities when assigning the score.
7. The score must be between 0 and 100.
8. Explain the result briefly in verdict.
9. Do not use protected personal characteristics or demographic details
   in the evaluation.
10. A score is a screening aid, not a final hiring decision.
11. Return valid JSON only.
"""

    user_prompt = f"""
JOB DESCRIPTION:
{job.model_dump_json(indent=2)}

CANDIDATE RESUME:
{resume.model_dump_json(indent=2)}
"""

    # Get the comparison result from the LLM.
    raw_json = ask_llm(system_prompt, user_prompt)

    # Parse and validate the matching result.
    match_data = json.loads(raw_json)

    return MatchResult(**match_data)


# ----------------------- 9. SAVE SCREENING RESULTS ---------------------

def save_results(results: list[dict]) -> None:
    """Save all candidate results as JSON and CSV files."""

    # Create output folder if it does not already exist.
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    # Save complete results in JSON format.
    json_path = OUTPUT_FOLDER / "results.json"

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    # Save a simple summary in CSV format.
    csv_path = OUTPUT_FOLDER / "results.csv"

    with csv_path.open("w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "candidate_name",
            "resume_file",
            "score",
            "experience_requirement_met",
            "verdict",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for candidate in results:
            writer.writerow({
                "candidate_name": candidate.get("candidate_name"),
                "resume_file": candidate.get("resume_file"),
                "score": candidate.get("score"),
                "experience_requirement_met": candidate.get(
                    "experience_requirement_met"
                ),
                "verdict": candidate.get("verdict"),
            })

    print(f"\nFull results saved to: {json_path}")
    print(f"Summary saved to: {csv_path}")


# ----------------------- 10. MAIN APPLICATION -------------------------

def main():
    """
    Run the complete resume screening workflow.

    Keeping the workflow inside main() prevents it from running
    automatically if this file is imported by another Python file.
    """

    # Paste the job description that candidates will be evaluated against.
    job_description = """
    Job Title: Python Backend Developer

    Experience: 2+ years

    Required Skills:
    - Python
    - FastAPI
    - Django
    - REST API Development
    - SQL
    - PostgreSQL
    - Data Structures and Algorithms

    Preferred Skills:
    - AWS
    - Docker
    - Kubernetes
    - Redis
    - CI/CD

    Education:
    Bachelor's degree in Computer Science or a related field.

    Responsibilities:
    - Develop and maintain backend applications.
    - Design and develop REST APIs.
    - Work with SQL databases.
    - Write clean and maintainable Python code.
    - Collaborate with frontend developers.
    - Deploy applications using cloud platforms.
"""

    # Stop early if the example JD has not been replaced.
    if "Paste your complete Job Description here" in job_description:
        raise ValueError(
            "Replace the placeholder in job_description with the actual JD."
        )

    # Step 1: Convert raw JD text into a structured object.
    print("\nSTEP 1: Parsing Job Description...")
    job = parse_job_description(job_description)

    print("Job role:", job.role)
    print("Required skills:", job.required_skills)
    print("Minimum experience:", job.minimum_experience)

    # Step 2: Check that the resumes folder exists.
    if not RESUME_FOLDER.exists():
        raise FileNotFoundError(
            "The 'resumes' folder was not found. Create it and add PDF/DOCX files."
        )

    # Find PDF and DOCX files. Sorting makes processing order predictable.
    resume_files = sorted(
        file_path
        for file_path in RESUME_FOLDER.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in {".pdf", ".docx"}
    )

    if not resume_files:
        print("\nNo PDF or DOCX resumes found in the resumes folder.")
        return

    # Store each candidate's result here.
    all_results = []

    # Step 3: Process resumes one by one.
    for file_path in resume_files:
        print(f"\nProcessing: {file_path.name}")

        try:
            # Read text from the PDF or DOCX file.
            resume_text = read_resume(file_path)

            # Do not send an empty document to the LLM.
            if not resume_text.strip():
                print("Skipped: no readable text found in this document.")
                continue

            # LLM call 1: extract structured candidate information.
            parsed_resume = parse_resume(resume_text)

            # LLM call 2: compare the candidate against the JD.
            result = final_score(job, parsed_resume)

            # Store the result and original filename together.
            candidate_result = result.model_dump()
            candidate_result["candidate_name"] = (
                result.candidate_name or parsed_resume.name or "Unknown"
            )
            candidate_result["resume_file"] = file_path.name

            all_results.append(candidate_result)

            print("Candidate:", candidate_result["candidate_name"])
            print(f"Match score: {result.score:.1f}%")
            print("Verdict:", result.verdict)

        except (json.JSONDecodeError, ValidationError, ValueError) as error:
            # A malformed response or invalid file should not stop other resumes.
            print(f"Could not process {file_path.name}: {error}")

        except Exception as error:
            # Covers API errors, unreadable files, and other unexpected failures.
            print(f"Unexpected error for {file_path.name}: {error}")

    # Step 4: Rank candidates from highest score to lowest score.
    all_results.sort(
        key=lambda candidate: candidate["score"],
        reverse=True,
    )

    if not all_results:
        print("\nNo resumes were successfully processed.")
        return

    # Step 5: Display the top candidates.
    top_candidates = all_results[:3]

    print("\n========== TOP 3 CANDIDATES ==========")

    for rank, candidate in enumerate(top_candidates, start=1):
        print(
            f"{rank}. {candidate['candidate_name']} - "
            f"{candidate['score']:.1f}%"
        )
        print("   Resume:", candidate["resume_file"])
        print("   Verdict:", candidate["verdict"])

    # Step 6: Display the lowest-scoring candidates.
    # Reverse the slice so the lowest score appears first.
    lowest_candidates = sorted(
        all_results,
        key=lambda candidate: candidate["score"],
    )[:3]

    print("\n========== LOWEST 3 CANDIDATES ==========")

    for candidate in lowest_candidates:
        print(
            f"{candidate['candidate_name']} - "
            f"{candidate['score']:.1f}%"
        )

    # Step 7: Save all results so they remain available after the program ends.
    save_results(all_results)


# This condition runs main() only when this file is executed directly.
if __name__ == "__main__":
    main()

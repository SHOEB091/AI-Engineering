# AI-Powered Resume Screening & Job Matching System

An intelligent resume screening and candidate ranking system built using **Python, Pydantic, Groq LLM, and NLP-based information extraction**.

The system analyzes a Job Description (JD), extracts structured requirements, parses multiple candidate resumes (PDF/DOCX), evaluates their compatibility using an LLM, and ranks candidates based on their matching scores.

---

## 1. Project Overview

Recruiters often receive hundreds or thousands of resumes for a single job opening. Manually reviewing every resume is time-consuming and inefficient.

This project automates the initial resume screening process using Large Language Models (LLMs).

### Main Objectives

- Automatically extract requirements from Job Descriptions.
- Convert unstructured Job Descriptions into structured JSON.
- Extract candidate information from PDF and DOCX resumes.
- Convert resumes into structured Pydantic models.
- Compare candidate profiles against job requirements.
- Calculate an overall matching score.
- Identify matching and missing skills.
- Generate a short recruitment verdict.
- Rank candidates and retrieve the Top 3, Top 5, or Top 10 candidates.

---

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Groq API | LLM inference |
| GPT-OSS-120B | Information extraction and resume matching |
| Pydantic | Data validation and schema definition |
| JSON | Structured data exchange |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| python-dotenv | Environment variable management |
| pathlib | File and directory management |

---

## 3. System Architecture

The project is divided into six major stages.

### PART 1: Job Description Processing

**Input:** Raw Job Description text.

The recruiter uploads or provides a Job Description.

The system passes the text to an LLM with a system prompt containing the JobDescription Pydantic schema.

The LLM extracts relevant information and returns a structured JSON object.

#### JobDescription Schema

```python
class JobDescription(BaseModel):
    role: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
```

#### Extraction Process

1. Define the JobDescription Pydantic model.
2. Generate its JSON schema using `model_json_schema()`.
3. Include the schema inside the LLM system prompt.
4. Pass the raw Job Description through the user prompt.
5. Ask the LLM to extract information.
6. Receive the JSON response.
7. Parse JSON using `json.loads()`.
8. Validate the response using `JobDescription(**job_data)`.

#### Example Output

```json
{
    "role": "Software Development Engineer I",
    "required_skills": [
        "Java",
        "Python",
        "Data Structures",
        "Algorithms",
        "Object-Oriented Programming"
    ],
    "preferred_skills": [
        "AWS",
        "SQL",
        "NoSQL",
        "CI/CD",
        "AI Development Tools"
    ],
    "minimum_experience": null,
    "education_requirements": [
        "Bachelor's degree in Computer Science or related STEM field"
    ],
    "responsibilities": [
        "Design scalable software solutions",
        "Build distributed systems",
        "Participate in code reviews",
        "Maintain production applications",
        "Follow CI/CD practices"
    ]
}
```

**Important:** Only extract information explicitly supported by the Job Description. Do not invent requirements.

If experience is not mentioned, return `null`. If a list has no information, return an empty list.

---

### PART 2: Resume Schema Design

Before parsing resumes, define structured models to represent candidate information.

We use two primary Pydantic models:

#### A. Experience Schema

```python
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)
```

This model represents an individual work experience.

#### B. Resume Schema

```python
class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = Field(default_factory=list)

    experiences: list[Experience] = Field(
        default_factory=list
    )

    education: list[str] = Field(default_factory=list)

    projects: list[str] = Field(default_factory=list)

    certifications: list[str] = Field(default_factory=list)
```

#### Why Nested Models?

A candidate may have multiple work experiences.

Instead of storing all experience information in a single string, we use a list of Experience objects.

This makes candidate information easier to:

- Retrieve.
- Compare.
- Filter.
- Validate.
- Analyze.
- Rank.

---

### PART 3: Resume Text Extraction

Candidates can submit resumes in different document formats.

Initially, we support:

1. PDF (`.pdf`)
2. Word documents (`.docx`)

#### A. PDF Extraction

Library: `pypdf`

```python
from pypdf import PdfReader

def read_pdf(file_path):
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text
```

This reads all pages and combines the extracted text.

#### B. DOCX Extraction

Library: `python-docx`

```python
from docx import Document

def read_docx(file_path):
    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"

    return text
```

This extracts text from paragraphs and tables.

#### C. Unified Resume Reader

Instead of calling different functions manually, create one function.

```python
from pathlib import Path

def read_resume(file_path):

    file_path = Path(file_path)

    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)

    else:
        raise ValueError("Unsupported resume format")
```

Now the system automatically detects the document format.

**Future enhancement:** Add OCR support for scanned PDFs because ordinary PDF text extraction cannot reliably read image-only documents.

---

### PART 4: Resume Parsing Using LLM

After extracting the resume text, we pass it to the LLM.

The LLM acts as an expert resume parser.

It receives:

- Extracted resume text.
- Resume Pydantic schema.
- System instructions.

It returns structured candidate information in JSON format.

#### Resume Parsing Workflow

```python
resume_text = read_resume(file_path)

parsed_resume = parse_resume(resume_text)
```

Inside `parse_resume()`:

1. Generate Resume JSON schema.
2. Create the system prompt.
3. Include the schema in the prompt.
4. Send extracted resume text through the user prompt.
5. Receive JSON output.
6. Parse using `json.loads()`.
7. Validate using `Resume(**data)`.
8. Return the structured Resume object.

#### Important Parsing Rules

- Extract information based on meaning, not just section headings.
- Recognize Professional Experience, Work History, Employment, and Internships.
- Extract skills from the entire resume.
- Include internships as experiences.
- Do not invent missing information.
- Use `null` for unavailable individual fields.
- Use empty lists when information is unavailable.
- Do not assume that internship duration equals full-time professional experience.

The final output is a structured Resume object.

---

### PART 5: Resume Matching and Scoring

This is the core intelligence of the project.

Once the JobDescription and Resume objects are available, the system compares them using an LLM.

#### MatchResult Schema

Instead of storing all information inside a generic dictionary, use explicit fields.

```python
class MatchResult(BaseModel):
    candidate_name: str | None = None

    matching_skills: list[str] = Field(
        default_factory=list
    )

    missing_skills: list[str] = Field(
        default_factory=list
    )

    experience_requirement_met: bool | None = None

    score: float = Field(ge=0, le=100)

    verdict: str
```

#### Matching Function

```python
def final_score(job, resume):
    pass
```

The function accepts two arguments:

- `job`: Validated JobDescription object.
- `resume`: Validated Resume object.

The LLM receives both structured objects and compares them.

#### Evaluation Criteria

The LLM should evaluate:

1. Required skills matching.
2. Preferred skills matching.
3. Relevant work experience.
4. Educational qualifications.
5. Project relevance.
6. Alignment with job responsibilities.

#### Expected Output

```json
{
    "candidate_name": "Abhay Singh",
    "matching_skills": [
        "Java",
        "Python",
        "AWS",
        "REST APIs",
        "Data Structures"
    ],
    "missing_skills": [
        "Distributed Systems",
        "NoSQL"
    ],
    "experience_requirement_met": true,
    "score": 82.5,
    "verdict": "Strong match. The candidate demonstrates relevant programming skills, cloud experience, and project knowledge."
}
```

#### Scoring Recommendation

Use a defined scoring rubric instead of allowing the LLM to assign arbitrary percentages.

An initial configurable rubric could be:

| Evaluation category | Weight |
|---|---:|
| Required skills | 40% |
| Relevant experience | 25% |
| Education | 10% |
| Preferred skills | 10% |
| Projects and responsibilities | 15% |
| **Total** | **100%** |

The scoring prompt should explicitly explain how each category is evaluated.

Missing or unspecified requirements should not automatically be treated as failed requirements.

Store supporting evidence for each category so recruiters can understand why a candidate received a particular score.

The score is an initial screening indicator, not a final hiring decision.

---

### PART 6: Batch Resume Processing and Candidate Ranking

Once the JobDescription is ready, we process all resumes stored inside the `resumes/` directory.

#### Folder Structure

```text
project/
│
├── main.py
├── .env
├── .gitignore
├── requirements.txt
│
├── resumes/
│   ├── resume1.pdf
│   ├── resume2.docx
│   ├── resume3.pdf
│   └── resume4.docx
│
└── output/
    ├── results.json
    └── results.csv
```

#### Processing Workflow

```python
resume_folder = Path("resumes")

all_results = []

for file_path in resume_folder.iterdir():

    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    resume_text = read_resume(file_path)

    parsed_resume = parse_resume(resume_text)

    result = final_score(job, parsed_resume)

    all_results.append(result.model_dump())
```

Each candidate goes through two LLM operations:

**LLM Call 1:** Extract candidate information from the resume.

**LLM Call 2:** Compare the candidate against the Job Description.

The results are collected in a single list.

For production, add exception handling, retries, rate-limit management, and logging so one failed resume does not stop the entire batch.

#### Candidate Ranking

Sort candidates according to their matching scores.

```python
all_results.sort(
    key=lambda candidate: candidate["score"],
    reverse=True
)
```

#### Retrieve Top 3 Candidates

```python
top_3 = all_results[:3]
```

#### Retrieve Top 10 Candidates

```python
top_10 = all_results[:10]
```

#### Retrieve Lowest Scoring Candidates

```python
lowest_3 = all_results[-3:]
```

Always handle empty result lists and ensure that the lowest-score ordering is displayed correctly.

---

## 4. Installation and Setup

### Prerequisites

- Python 3.10+
- Groq API key
- Internet connection for Groq API access

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd <project-folder>
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install groq pydantic python-dotenv pypdf python-docx
```

### Step 4: Configure Environment Variables

Create a `.env` file.

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your API key to GitHub.

### Step 5: Run the Application

```bash
python main.py
```

---

## 5. Complete Application Workflow

```text
Recruiter
   |
   v
Upload Job Description
   |
   v
Extract Job Requirements
   |
   v
JobDescription JSON
   |
   v
Load resumes/ directory
   |
   v
Read PDF / DOCX
   |
   v
Extract Resume Text
   |
   v
LLM Resume Parser
   |
   v
Resume JSON
   |
   v
LLM Matching Engine
   |
   v
MatchResult JSON
   |
   v
Collect All Candidates
   |
   v
Sort by Matching Score
   |
   v
Top 3 / Top 10 Candidates
   |
   v
Recruiter Review
```

---

## 6. Important Improvements for Production

The initial implementation is a working prototype. The following enhancements can make it production-ready.

### A. Reliable Structured Outputs

- Validate all LLM responses using Pydantic.
- Handle malformed JSON.
- Add retries for temporary API errors.
- Use provider-supported JSON Schema structured outputs when available.
- Keep prompts versioned.

### B. Better Resume Processing

- Support scanned PDF files through OCR.
- Improve table extraction.
- Handle large resumes and token limits.
- Detect empty or corrupted documents.
- Preserve source document references.

### C. Improved Matching Engine

- Add semantic skill matching.
- Recognize equivalent technologies and skill names.
- Separate relevant experience from total experience.
- Provide evidence for matching and missing skills.
- Use consistent scoring rules.
- Allow recruiters to configure scoring weights.

### D. Performance and Scalability

- Process resumes in controlled batches.
- Implement API rate-limit handling.
- Add exponential backoff.
- Cache parsed resume results.
- Avoid parsing the same resume repeatedly.
- Add asynchronous processing when supported by the API.

### E. Data Storage

Future versions can store:

- Job descriptions.
- Parsed candidate profiles.
- Matching scores.
- Candidate ranking.
- Processing status.
- Evaluation reports.

Potential database options:

- PostgreSQL
- MongoDB

### F. User Interface

A future web interface can be developed using:

- React / Next.js for frontend.
- FastAPI for backend.
- PostgreSQL for database.
- Groq API for LLM processing.

Recruiters can upload a JD, upload multiple resumes, and view ranked candidates through a dashboard.

### G. Fairness, Privacy and Human Review

- Protect candidate personal information.
- Restrict access to uploaded resumes.
- Define document retention and deletion policies.
- Do not use protected personal characteristics for scoring.
- Make scores explainable and auditable.
- Keep recruiters responsible for final hiring decisions.
- Test the system for unfair ranking outcomes.

---

## 7. Future Enhancements

| Feature | Description |
|---|---|
| Multiple JD Support | Screen candidates for different job openings |
| Semantic Matching | Match equivalent skills even when wording differs |
| Vector Database | Store embeddings for faster candidate retrieval |
| Resume Search | Search candidates by skills and experience |
| Recruiter Dashboard | Visualize candidate scores and rankings |
| Candidate Filtering | Filter by skills, education, and experience |
| Export Reports | Download results in CSV, JSON, or PDF |
| Duplicate Detection | Identify duplicate resume submissions |
| Explainable AI | Show why a candidate received a particular score |

---

## 8. Final Project Goal

The final objective is to develop an AI-powered recruitment assistant that automates the initial stages of resume screening.

Instead of manually reviewing hundreds of resumes, recruiters can:

1. Upload a Job Description.
2. Upload multiple candidate resumes.
3. Automatically extract candidate information.
4. Compare candidates against job requirements.
5. View matching and missing skills.
6. Receive explainable compatibility scores.
7. Retrieve the highest-ranking candidates.
8. Make informed decisions with human oversight.

**The goal is not to replace HR recruiters but to reduce manual screening effort and help recruiters make more consistent, evidence-based decisions.**

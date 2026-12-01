# TalentPulse AI – Enterprise CV Analyzer & System Design Suite

An AI-powered CV analysis platform designed to help candidates evaluate their resumes, identify skill gaps, improve resume content and understand ATS compatibility.

Built using **Antigravity**, TalentPulse combines resume parsing, ATS scoring, anomaly detection, AI-powered optimization and an interactive system design simulator.

## 🚀 Project Overview

TalentPulse AI aims to simplify the resume evaluation process by providing intelligent insights into resume quality, job relevance and potential improvements.

The platform allows users to analyze resumes against job descriptions and receive structured feedback to improve their applications.

## ✨ Key Features

### 1. Resume Parser
- Supports PDF, DOCX and TXT resume formats.
- Extracts important information such as contact details, education, experience and skills.
- Organizes resume content into structured sections.

### 2. ATS Score Analyzer
- Evaluates resume relevance against job descriptions.
- Identifies technical skill coverage.
- Analyzes keyword relevance and resume formatting.
- Generates an overall ATS compatibility score.

### 3. Anomaly & Fraud Detection
- Identifies keyword stuffing.
- Detects generic or repetitive resume content.
- Highlights missing measurable achievements.
- Checks potential inconsistencies in resume timelines.

### 4. AI Resume Optimizer
- Suggests improvements to resume bullet points.
- Helps create achievement-focused descriptions.
- Identifies skill gaps.
- Generates role-specific interview preparation questions.

### 5. Interactive System Design Simulator
- Demonstrates a distributed resume-processing pipeline.
- Simulates different request loads.
- Displays performance metrics such as latency and cache hit ratio.
- Provides insights into system bottlenecks and scalability.

*Note: The distributed infrastructure components are represented through the system design simulation and should not be interpreted as proof of deployed cloud infrastructure.*

## 🛠️ Technology Stack

- **Development Environment:** Antigravity
- **Backend:** Python, FastAPI
- **Frontend:** HTML, CSS, JavaScript
- **Data Validation:** Pydantic
- **Machine Learning:** Scikit-learn
- **Server:** Uvicorn

## 🏗️ System Architecture

The project follows a frontend-backend architecture.

1. User uploads a resume and provides a job description.
2. The backend processes and extracts resume information.
3. The ATS analyzer evaluates resume relevance.
4. The anomaly detector identifies potential issues.
5. The optimizer provides suggestions for improvement.
6. Results are presented through the frontend dashboard.

The System Design Studio additionally demonstrates how a scalable distributed resume-processing system could operate.

## 💻 Installation & Setup

### Prerequisites
- Python 3.10 or above
- pip (Python package installer)

### Step 1: Clone the repository

```bash
git clone https://github.com/sanghavinishra-star/TalentPulse-AI-CV-Analyzer.git
```

### Step 2: Navigate to the project directory

```bash
cd TalentPulse-AI-CV-Analyzer
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the application

```bash
python run.py
```

Open your browser and visit:

`http://127.0.0.1:8000`

### API Documentation

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## 🧪 Testing

The project includes a test module for checking important application functionality.

Run tests using:

```bash
python -m pytest
```

## 🎯 Project Objectives

- Simplify resume evaluation.
- Improve ATS compatibility awareness.
- Help candidates identify skill gaps.
- Provide actionable resume improvement suggestions.
- Demonstrate AI-powered application development and system design concepts.

## 🤖 Development Approach

TalentPulse AI CV Analyzer was developed using **Antigravity**, an AI-powered development environment.

The project involved using AI-assisted development to build and organize the frontend, backend, resume analysis functionality and system design visualization.

## 🔮 Future Scope

- Improve resume analysis accuracy.
- Support additional resume formats and languages.
- Introduce more advanced job-role recommendations.
- Enhance AI-based resume feedback.
- Explore integration with real-world recruitment platforms.

## 👩‍💻 Author

**Nishra Sanghavi**

TYBSc Artificial Intelligence Student

GitHub: [sanghavinishra-star](https://github.com/sanghavinishra-star)

---
## 📄 Project Documentation

[View Project Overview (PDF)](TalentPulse-AI-CV-Analyzer-Project-Overview.pdf.pdf)


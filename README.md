# NeuroForge — AI-Based Personalized Learning Platform

> **"One Student. One Learning Path. Infinite Possibilities."**

NeuroForge is an intelligent, adaptive educational technology platform engineered for personalized computer science education. It continuously analyzes student quiz performance, detects granular conceptual knowledge gaps, enforces prerequisite mastery via dependency graphs, and dynamically adapts curriculum pathways and difficulty tiers in real time.

---

## Live Deployments
- **Serverpod Cloud API:** https://neuroforge-cloud.api.serverpod.space/
- **Serverpod Cloud Web:** https://neuroforge-cloud.serverpod.space/
- **Streamlit Frontend:** <https://neuroforge-ai-learning-ab9snfaps4kuvrsbhpkmsn.streamlit.app/>

## 🌟 Core Features & Highlights

1. **Empirical Diagnostic Assessment**
   - 25-question comprehensive baseline across 5 foundational Python topics:
     - *Variables and Data Types*
     - *Conditional Statements*
     - *Loops*
     - *Functions*
     - *Lists and Dictionaries*
   - Real-time scoring, topic-level breakdown, and transparent post-submission explanations.

2. **Knowledge-Gap Detection & Personalization Engine**
   - **Prerequisite Dependency Graph (DAG)**: Detects when a student is attempting advanced topics while struggling with core prerequisites (e.g., blocking *Functions* when *Loops* mastery is `< 80%`).
   - **Recency-Weighted Mastery Estimation**: Blends historical accuracy (40%) with recent performance trajectories (60%).
   - **Recurring Misconception Tracking**: Tags specific sub-concept errors (e.g. *while loop state*, *mutable default arguments*, *shallow vs deep copying*).

3. **Adaptive Practice & Dynamic Difficulty Adjustment**
   - Live difficulty tier shifting (*Easy ➔ Medium ➔ Hard*).
   - Promotes difficulty upon 2 consecutive correct answers; steps down upon incorrect attempts to reinforce foundations.
   - On-demand conceptual hints and immediate answer rationale.

4. **Scikit-Learn Predictive Intelligence**
   - **Student Readiness Predictor (Logistic Regression)**: Predicts probability of passing the next topic assessment based on accuracy, volume, streak, and prerequisite retention.
   - **Learner Archetype Classifier (K-Means Clustering)**: Identifies student personas (*Analytical Master*, *Rapid Practitioner*, *Foundational Explorer*) to tailor study strategies.

5. **Context-Aware AI Learning Assistant**
   - Built-in **100% Offline Pedagogical Engine**: Answers syntax questions, explains error tracebacks (*IndexError*, *KeyError*, *TypeError*, *SyntaxError*), compares concepts (*list vs tuple*, *== vs is*), and generates custom coding challenges.
   - Optional external LLM API integration (**Google Gemini** or **OpenAI**) configured securely via environment variables or Streamlit Secrets.

6. **Interactive Visual Analytics (Plotly)**
   - 5-axis Topic Mastery Radar Chart.
   - Dynamic Proficiency Horizontal Bar Chart with 80% benchmark lines.
   - Score Progression Timeline.
   - Difficulty Tier Accuracy Breakdown.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    UI["Streamlit Frontend (Navy & Violet UI)"] --> Controller["App Controller (app.py)"]
    Controller --> Engine["Personalization & Gap Detection Engine (engine.py)"]
    Controller --> Adaptive["Adaptive Quiz Engine (adaptive_quiz.py)"]
    Controller --> AI["AI Assistant (ai_assistant.py)"]
    Controller --> ML["scikit-learn Models (ml_models.py)"]
    Controller --> Viz["Plotly Visualizations (visualizer.py)"]

    Engine --> PrereqGraph["Prerequisite DAG Evaluator"]
    Engine --> MasteryCalc["Recency-Weighted Mastery Calculator"]
    
    Controller --> DB[("SQLite Database (neuroforge.db)")]
    DB --> Tables["Students | Attempts | Responses | Mastery | Activity | Chat"]
```

---

## 🚀 Local Quick Start

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.12)
- Pip

### 2. Installation
```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd "AI Based Personalized Learning Platform"
pip install -r requirements.txt
```

### 3. Launch Locally
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## ☁️ Streamlit Community Cloud Deployment Guide

Follow these steps to deploy NeuroForge live to the web for free on **Streamlit Community Cloud**:

### Step 1: Push Code to GitHub
1. Create a new GitHub repository (public or private), e.g., `neuroforge-platform`.
2. In your local terminal, initialize and push your project:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Complete NeuroForge platform ready for deployment"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git push -u origin main
   ```

### Step 2: Deploy on Streamlit Community Cloud
1. Sign in to [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
2. Click **"New app"** (or **"Create app"**).
3. Select your repository, set the branch to `main`.
4. Set **Main file path** to `app.py`.
5. *(Optional)* Click **"Advanced settings..."** to add an API Key under **Secrets** if you wish to use an external LLM:
   ```toml
   GEMINI_API_KEY = "your-gemini-api-key"
   # or
   OPENAI_API_KEY = "your-openai-api-key"
   ```
   *(Note: NeuroForge has a built-in offline smart tutor and works 100% without any API key).*
6. Click **"Deploy!"** Your app will build and go live in ~1-2 minutes.

---

## 🎬 Demonstration Guide (For Hackathons & Evaluators)

### Scenario A: Instant Live Demo with Preloaded Student ("Alex Rivera")
1. Open the sidebar and click **`⚡ Demo Profile`** (or select **"Alex Rivera (Demo Profile)"** from the student dropdown).
2. Navigate to **`📊 Dashboard`**:
   - Observe the **🔥 3-Day Learning Streak** calculated directly from SQLite timestamps.
   - Notice the **⚠️ Prerequisite Alert Banner**: Alex is weak in *Loops* (52.7%) and *Lists & Dictionaries* (36.4%), which blocks advancing to *Functions*.
   - Examine the interactive **Radar Chart** and **Proficiency Breakdown**.
3. Navigate to **`🗺️ My Learning Path`**:
   - Notice the stage progression: *Loops* is flagged with **Needs Revision** and recommended as the immediate next step.
   - Click **`📖 Explore Lesson`** under *Loops* to view formatted code examples, common traps, and mark it studied.
4. Navigate to **`🎯 Practice & Quiz`**:
   - Solve questions adaptively. Answer 2 correctly to watch the difficulty promote from *Medium* to *Hard*!
5. Navigate to **`🤖 AI Learning Assistant`**:
   - Click one of the quick chips like *"Explain loops with an example"* or *"Difference between list and tuple"*.
   - Notice how the tutor explicitly tailors its explanation to Alex's diagnosed weak topics!
6. Navigate to **`📈 Progress Analytics`**:
   - Inspect the **ML Assessment Readiness Score** and **K-Means Learner Archetype** (*Rapid Practitioner*).

### Scenario B: Fresh Student Onboarding ("Ananya Gupta")
1. Select **"Ananya Gupta"** (or click **`🌱 New Profile`** in the sidebar).
2. The Dashboard displays an authentic onboarding state with 0 fabricated stats.
3. Click **`📝 Start Diagnostic`** and complete the 25-question assessment.
4. Submit to immediately witness real-time mastery calculation and personalized pathway generation!

---

## 📦 Project Directory Structure

```
├── .streamlit/
│   └── config.toml             # Streamlit theme & server configuration
├── .gitignore                  # Git ignore rules (caches, local DB, secrets)
├── .env.example                # Example environment variables template
├── app.py                      # Main Streamlit web application entrypoint
├── requirements.txt            # Python dependencies for pip / Cloud deployment
├── README.md                   # Complete documentation & deployment guide
├── test_core.py                # Automated backend test suite
├── neuroforge/
│   ├── __init__.py
│   ├── db.py                   # SQLite schema, CRUD & streak calculation
│   ├── engine.py               # Knowledge-gap detection & prerequisite DAG
│   ├── ml_models.py            # scikit-learn Readiness & Clustering models
│   ├── adaptive_quiz.py        # Adaptive question selection & difficulty progression
│   ├── ai_assistant.py         # Contextual AI tutor (Offline + Optional LLM)
│   └── visualizer.py           # Plotly radar, gauge, and progression charts
├── data/
│   ├── questions_bank.py       # 35+ curated diagnostic & adaptive questions
│   ├── lesson_content.py       # Comprehensive lesson modules with code snippets
│   └── sample_profiles.py      # Demo student seed generator
└── styles/
    └── custom.css              # Custom Navy & Violet design system
```

---

## 📄 License
MIT License. Built for the Hackathon.

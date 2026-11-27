# VidyaSetu – Digital Learning Platform

VidyaSetu is an independent community-based digital learning platform designed to help students from Classes 1–12 access educational resources, video lessons, notes, quizzes, AI-powered explanations, audio learning, and personalized learning progress.

---

## Key Features

- **Classes 1–12 Curriculum**: Comprehensive curriculum support including I PUC and II PUC streams (Science, Commerce, Arts / Humanities).
- **Digital Library**: Search, filter, and read textbooks, chapter notes, worksheets, and model question papers with an in-browser reader.
- **AI Tutor (RAG Grounded)**: Multi-turn learning assistant retrieving context exclusively from approved curriculum materials with source citations.
- **Smart Quizzes**: Module completion enforcement before quiz generation; includes MCQs, True/False, and question-by-question explanations.
- **Audio & Voice Learning**: Built-in Text-to-Speech (TTS) for notes and Speech-to-Text (STT) for voice questions.
- **Multilingual Support**: Supports English (`en`), Kannada (`kn`), Hindi (`hi`), Telugu (`te`), and Tamil (`ta`).
- **Unified Staff Portal**: Role-based access control for Teachers, School Administrators, and Super Administrators with content submission and review workflows.

---

## Technology Stack

- **Backend**: Python 3.13, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Migrate
- **Database**: MySQL 8 (utf8mb4 encoding)
- **Frontend**: Responsive HTML5, CSS3 (Bootstrap / Custom components), JavaScript
- **Testing**: Pytest (Automated test suite)

---

## Local Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd vidyasetu
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and fill in your database credentials:
   ```env
   DATABASE_URL=mysql+pymysql://<user>:<password>@localhost:3306/vidyasetu?charset=utf8mb4
   SECRET_KEY=your-secret-key
   FLASK_ENV=development
   ```

4. **Initialize & Seed Database**:
   ```bash
   flask --app run.py seed-db
   ```

5. **Run the Application**:
   ```bash
   python run.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

6. **Run Tests**:
   ```bash
   python -m pytest tests -v
   ```

# 🌱 AgriGuard AI

### AI-Powered Crop Health Monitoring & Analysis

AgriGuard AI is an AI-powered agricultural monitoring platform designed to help farmers analyze crop images, identify potential crop-health conditions, estimate risk, and receive practical recommendations.

The platform combines **Flask, SQLite, and Google's Gemini AI** to provide a simple and accessible crop-analysis workflow.

---

## 🚀 Features

* 🌱 **Farm Management**

  * Create and manage farm profiles
  * Store farmer name, farm name, location, crop, and growth stage

* 📷 **Crop Image Analysis**

  * Upload crop images in JPG, JPEG, or PNG format
  * Maximum image size of 10 MB
  * Preview images before analysis

* 🤖 **AI-Powered Analysis**

  * Gemini-powered crop image screening
  * Detects visible crop conditions
  * Provides severity assessment
  * Generates a risk score
  * Provides AI confidence percentage

* 📊 **Crop Health Results**

  * Risk score from 0–100
  * AI confidence percentage
  * Detected condition
  * Explanation of findings
  * Recommended actions

* 📈 **Farm Dashboard**

  * View farm information
  * Track recent crop analyses
  * Access previous analysis results

* 🗂️ **Analysis History**

  * Stores previous crop analyses
  * Keeps results associated with the selected farm

* 🛡️ **Safe API Configuration**

  * Gemini API key stored using environment variables
  * `.env` excluded from GitHub using `.gitignore`

---

## 🛠️ Tech Stack

| Technology    | Purpose                   |
| ------------- | ------------------------- |
| Python        | Backend programming       |
| Flask         | Web application framework |
| SQLite        | Database                  |
| Google Gemini | AI crop image analysis    |
| HTML5         | Frontend structure        |
| CSS3          | User interface            |
| JavaScript    | Frontend interactions     |
| Jinja2        | Flask templating          |

---

## 📁 Project Structure

```text
AgriGuard-AI/
│
├── app.py
├── .env
├── .gitignore
│
├── database/
│   └── agriguard.db
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   ├── js/
│   │   └── app.js
│   │
│   └── uploads/
│
└── templates/
    ├── base.html
    ├── index.html
    ├── farm.html
    ├── farms.html
    ├── analyze.html
    ├── dashboard.html
    └── results.html
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AgriGuard-AI.git
```

Move into the project:

```bash
cd AgriGuard-AI
```

---

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

---

### 3. Install dependencies

```bash
pip install flask python-dotenv pillow werkzeug google-genai
```

---

## 🔑 Gemini API Configuration

Create a file named:

```text
.env
```

inside the project directory.

Add:

```text
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Replace `YOUR_GEMINI_API_KEY` with your actual Gemini API key.

### ⚠️ Important

Never upload your `.env` file to GitHub.

Your `.gitignore` should contain:

```text
venv/
__pycache__/
*.pyc
.env
database/*.db
static/uploads/*
.vscode/
```

---

## ▶️ Running the Application

Activate the virtual environment:

```bash
venv\Scripts\activate
```

Then start Flask:

```bash
python app.py
```

The application will run at:

```text
http://127.0.0.1:5000
```

Open the address in your browser.

---

## 🔄 Application Workflow

```text
        ┌─────────────────┐
        │     Home Page   │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐
        │    Add Farm     │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐
        │ Select Farm     │
        │ & Upload Image  │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐
        │   Gemini AI     │
        │ Crop Analysis   │
        └────────┬────────┘
                 │
                 ▼
        ┌─────────────────┐
        │ Analysis Result │
        ├─────────────────┤
        │ Condition       │
        │ Severity        │
        │ Risk Score      │
        │ Confidence      │
        │ Explanation     │
        │ Recommendation  │
        └─────────────────┘
```

---

## 🧠 AI Analysis

AgriGuard AI sends the uploaded crop image together with farm context to Gemini.

The AI returns structured information including:

* **Detected condition**
* **Severity**
* **Risk score**
* **Confidence**
* **Explanation**
* **Recommendation**

The application stores the analysis in the SQLite database so that farmers can review previous results from their farm dashboard.

---

## 📊 Risk Score

The system represents crop risk on a scale of:

```text
0 ─────────────────────────────── 100
Low                              High
```

A lower score indicates fewer visible risk indicators, while a higher score indicates more concerning visible symptoms.

The AI result should be treated as an **assisted screening**, not a replacement for professional agricultural diagnosis.

---

## 🗄️ Database

AgriGuard AI uses SQLite for local data storage.

### Farms

Stores:

* Farmer name
* Farm name
* Location
* Crop
* Growth stage
* Creation date

### Analyses

Stores:

* Farm ID
* Crop image path
* Detected condition
* Severity
* Risk score
* Confidence
* Explanation
* Recommendation
* Creation date

---

## 🔐 Security

The project follows basic security practices:

* API keys are stored in `.env`
* `.env` is excluded from Git
* Uploaded filenames are secured using `secure_filename`
* Uploaded file types are restricted
* Upload size is limited to 10 MB
* Database queries use parameterized SQL

---

## 🎯 Problem We Solve

Farmers may not always have immediate access to agricultural experts when they notice changes in their crops.

AgriGuard AI aims to provide an easy first-level screening tool where farmers can:

1. Register their farm.
2. Upload a crop image.
3. Receive an AI-assisted health assessment.
4. Understand the potential risk.
5. Follow recommended next steps.
6. Track previous crop analyses.

---

## 🌾 Future Enhancements

Possible future improvements include:

* 📱 Mobile application
* 🌦️ Weather-based crop risk prediction
* 🛰️ Satellite and remote-sensing integration
* 📍 GPS-based farm mapping
* 🔔 Disease and risk alerts
* 📈 Long-term crop health trends
* 🌐 Regional language support
* 🧑‍🌾 Expert consultation
* 📊 Advanced analytics dashboard
* ☁️ Cloud database and deployment

---

## ⚠️ Disclaimer

AgriGuard AI provides AI-assisted crop image screening and should not be considered a definitive agricultural diagnosis.

Farmers should verify serious or uncertain crop-health issues with qualified agricultural experts before taking major treatment or crop-management decisions.

---

## 👥 Team

**Team:** codehack26

### Project

**AgriGuard AI**

AI-powered crop health monitoring for smarter and more informed farming.

---

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub.

---

### Built with 🌱 for smarter agriculture

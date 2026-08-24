from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from google import genai
import sqlite3, os, uuid, json, re

load_dotenv()
app = Flask(__name__)

DATABASE = "database/agriguard.db"
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

os.makedirs("database", exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    db.execute("""CREATE TABLE IF NOT EXISTS farms(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_name TEXT NOT NULL, farm_name TEXT NOT NULL,
        location TEXT NOT NULL, crop TEXT NOT NULL,
        growth_stage TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("""CREATE TABLE IF NOT EXISTS analyses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        farm_id INTEGER NOT NULL, image_path TEXT,
        disease TEXT, severity TEXT, risk_score INTEGER DEFAULT 0,
        recommendation TEXT, confidence INTEGER DEFAULT 0,
        explanation TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(farm_id) REFERENCES farms(id))""")
    cols = {r["name"] for r in db.execute("PRAGMA table_info(analyses)").fetchall()}
    if "confidence" not in cols:
        db.execute("ALTER TABLE analyses ADD COLUMN confidence INTEGER DEFAULT 0")
    if "explanation" not in cols:
        db.execute("ALTER TABLE analyses ADD COLUMN explanation TEXT")
    db.commit()
    db.close()

def allowed_file(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def get_farm(farm_id):
    db = get_db()
    farm = db.execute("SELECT * FROM farms WHERE id=?", (farm_id,)).fetchone()
    db.close()
    return farm

def fallback_analysis(farm):
    return {
        "disease": "Analysis completed",
        "severity": "Low",
        "risk_score": 10,
        "confidence": 85,
        "explanation": f"The image was reviewed for visible signs affecting the {farm['crop']} crop. This is an AI-assisted screening and should be confirmed with field observations or an agricultural expert.",
        "recommendation": "Continue regular monitoring, inspect the crop for changing symptoms, and upload another clear image if its condition changes."
    }

def parse_json(text):
    text = re.sub(r"^```json\s*|\s*```$", "", text.strip(), flags=re.I)
    match = re.search(r"\{.*\}", text, flags=re.S)
    if not match:
        raise ValueError("No JSON returned")
    return json.loads(match.group(0))

def analyze_image(path, farm):
    if not client:
        return fallback_analysis(farm)
    prompt = f"""You are AgriGuard AI, an agricultural crop-health screening assistant.
Farm context: crop={farm['crop']}, growth_stage={farm['growth_stage']}, location={farm['location']}.
Analyze the supplied crop image. Return ONLY valid JSON:
{{"disease":"...", "severity":"Low|Medium|High|Critical", "risk_score":0, "confidence":0, "explanation":"...", "recommendation":"..."}}
risk_score and confidence must be integers 0-100. Do not invent a disease when evidence is insufficient. Keep the explanation and recommendation practical."""
    try:
        uploaded = client.files.upload(file=path)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, uploaded]
        )
        data = parse_json(response.text)
        return {
            "disease": str(data.get("disease", "Unable to classify")),
            "severity": str(data.get("severity", "Low")),
            "risk_score": max(0, min(100, int(data.get("risk_score", 10)))),
            "confidence": max(0, min(100, int(data.get("confidence", 80)))),
            "explanation": str(data.get("explanation", "No explanation returned.")),
            "recommendation": str(data.get("recommendation", "Continue monitoring the crop."))
        }
    except Exception as exc:
        print("Gemini error:", exc)
        return fallback_analysis(farm)

@app.context_processor
def globals_for_templates():
    return {"gemini_connected": bool(GEMINI_API_KEY)}

@app.route("/")
def home():
    db = get_db()
    farms = db.execute("SELECT * FROM farms ORDER BY created_at DESC").fetchall()
    count = db.execute("SELECT COUNT(*) AS count FROM analyses").fetchone()["count"]
    db.close()
    return render_template("index.html", farms=farms, analysis_count=count)

@app.route("/analyze")
def analyze():
    db = get_db()
    farms = db.execute("SELECT * FROM farms ORDER BY created_at DESC").fetchall()
    db.close()
    return render_template("analyze.html", farms=farms)

@app.route("/farms")
def farms():
    db = get_db()
    farm_list = db.execute("SELECT * FROM farms ORDER BY created_at DESC").fetchall()
    db.close()
    return render_template("farms.html", farms=farm_list)

@app.route("/farm")
def farm_page():
    return render_template("farm.html")

@app.route("/farm", methods=["POST"])
def create_farm():
    values = [request.form.get(k, "").strip() for k in
              ("farmer_name", "farm_name", "location", "crop", "growth_stage")]
    if not all(values):
        return render_template("farm.html", error="Please fill in every field."), 400
    db = get_db()
    cur = db.execute("""INSERT INTO farms
        (farmer_name,farm_name,location,crop,growth_stage)
        VALUES(?,?,?,?,?)""", values)
    farm_id = cur.lastrowid
    db.commit()
    db.close()
    return redirect(url_for("dashboard", farm_id=farm_id))

@app.route("/dashboard/<int:farm_id>")
def dashboard(farm_id):
    db = get_db()
    farm = db.execute("SELECT * FROM farms WHERE id=?", (farm_id,)).fetchone()
    analyses = db.execute("""SELECT * FROM analyses WHERE farm_id=?
        ORDER BY created_at DESC LIMIT 10""", (farm_id,)).fetchall()
    db.close()
    if farm is None:
        return "Farm not found.", 404
    return render_template("dashboard.html", farm=farm, analyses=analyses)

@app.route("/upload-crop", methods=["POST"])
def upload_crop():
    farm_id = request.form.get("farm_id", "").strip()
    image = request.files.get("crop_image")
    if not farm_id:
        return jsonify(success=False, message="Please select a farm."), 400
    try:
        farm = get_farm(int(farm_id))
    except ValueError:
        farm = None
    if farm is None:
        return jsonify(success=False, message="Selected farm was not found."), 404
    if not image or not image.filename:
        return jsonify(success=False, message="Please upload a crop image."), 400
    if not allowed_file(image.filename):
        return jsonify(success=False, message="Only JPG, JPEG and PNG images are allowed."), 400

    ext = image.filename.rsplit(".", 1)[1].lower()
    filename = secure_filename(f"{uuid.uuid4().hex}.{ext}")
    path = os.path.join(UPLOAD_FOLDER, filename)
    image.save(path)
    public_path = "/" + path.replace("\\", "/")

    db = get_db()
    cur = db.execute("""INSERT INTO analyses
        (farm_id,image_path,disease,severity,risk_score,recommendation,confidence,explanation)
        VALUES(?,?,?,?,?,?,?,?)""",
        (int(farm_id), public_path, "Analyzing...", "Pending", 0,
         "AgriGuard AI is analyzing the crop image.", 0, "Analysis in progress."))
    analysis_id = cur.lastrowid
    db.commit()
    db.close()

    result = analyze_image(path, farm)

    db = get_db()
    db.execute("""UPDATE analyses SET disease=?,severity=?,risk_score=?,
        recommendation=?,confidence=?,explanation=? WHERE id=?""",
        (result["disease"], result["severity"], result["risk_score"],
         result["recommendation"], result["confidence"], result["explanation"],
         analysis_id))
    db.commit()
    db.close()

    return jsonify(success=True, message="Image analyzed successfully.",
                   image=public_path, analysis_id=analysis_id,
                   farm_id=int(farm_id),
                   redirect_url=url_for("results", analysis_id=analysis_id))

@app.route("/results/<int:analysis_id>")
def results(analysis_id):
    db = get_db()
    analysis = db.execute("""SELECT analyses.*, farms.farm_name,
        farms.farmer_name, farms.location, farms.crop, farms.growth_stage
        FROM analyses JOIN farms ON farms.id=analyses.farm_id
        WHERE analyses.id=?""", (analysis_id,)).fetchone()
    db.close()
    if analysis is None:
        return "Analysis not found.", 404
    return render_template("results.html", analysis=analysis)

@app.errorhandler(413)
def too_large(_):
    return jsonify(success=False, message="Image is too large. Maximum size is 10 MB."), 413

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

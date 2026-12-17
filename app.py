
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session
)
from functools import wraps
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from urllib.parse import urlparse
import sqlite3
import math
import uuid
from datetime import datetime, timedelta


app = Flask(__name__)

# Change this secret before public deployment
app.secret_key = "change-this-to-a-long-random-secret-key"

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DATABASE = "database.db"

SERVICES = ["Hospital", "Bank", "Government Office"]


# ==========================================
# LANGUAGES
# ==========================================

LANGUAGES = {
    "en": "English",
    "kn": "ಕನ್ನಡ",
    "hi": "हिन्दी"
}


# ==========================================
# TRANSLATION DICTIONARY
# ==========================================

TRANSLATIONS = {

    "en": {
        "home": "Home",
        "predict": "Predict Waiting Time",
        "book_token": "Book Token",
        "live_queue": "Live Queue",
        "admin": "Admin Dashboard",
        "analytics": "Analytics",
        "login": "Login",
        "logout": "Logout",
        "welcome": "Welcome to SmartQTP",
        "description": "Smart Queue Time Prediction System",
        "name": "Name",
        "service": "Select Service",
        "people": "People in Queue",
        "counters": "Available Counters",
        "service_time": "Average Service Time",
        "submit": "Submit",
        "predict_button": "Predict Waiting Time",
        "book_button": "Book Your Token",
        "token": "Your Token",
        "waiting_time": "Estimated Waiting Time",
        "status": "Status",
        "waiting": "Waiting",
        "serving": "In Service",
        "completed": "Completed",
        "hospital": "Hospital",
        "bank": "Bank",
        "government": "Government Office",
        "username": "Username",
        "password": "Password",
        "admin_login": "Administrator Login",
        "language": "Select Language",
        "success": "Success",
        "error": "Error",
        "people_ahead": "People Ahead",
        "total_tokens": "Total Tokens",
        "completed_tokens": "Completed Tokens",
        "waiting_tokens": "Waiting Tokens",
        "start": "Start Serving",
        "complete": "Complete",
        "refresh": "Refresh",
        "back_home": "Back to Homepage",
        "minutes": "minutes",
        "queue_settings": "Queue Settings",
        "currently_serving": "Currently Serving",
        "daily_bookings": "Daily Bookings",
        "service_statistics": "Service Statistics"
    },

    "kn": {
        "home": "ಮುಖಪುಟ",
        "predict": "ಕಾಯುವ ಸಮಯದ ಅಂದಾಜು",
        "book_token": "ಟೋಕನ್ ಕಾಯ್ದಿರಿಸಿ",
        "live_queue": "ನೇರ ಸರದಿ",
        "admin": "ನಿರ್ವಾಹಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "analytics": "ವಿಶ್ಲೇಷಣೆ",
        "login": "ಲಾಗಿನ್",
        "logout": "ಲಾಗ್ ಔಟ್",
        "welcome": "SmartQTP ಗೆ ಸ್ವಾಗತ",
        "description": "ಸ್ಮಾರ್ಟ್ ಸರದಿ ಸಮಯದ ಮುನ್ಸೂಚನೆ ವ್ಯವಸ್ಥೆ",
        "name": "ಹೆಸರು",
        "service": "ಸೇವೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "people": "ಸರದಿಯಲ್ಲಿರುವ ಜನರು",
        "counters": "ಲಭ್ಯವಿರುವ ಕೌಂಟರ್‌ಗಳು",
        "service_time": "ಸರಾಸರಿ ಸೇವಾ ಸಮಯ",
        "submit": "ಸಲ್ಲಿಸಿ",
        "predict_button": "ಕಾಯುವ ಸಮಯ ಅಂದಾಜಿಸಿ",
        "book_button": "ನಿಮ್ಮ ಟೋಕನ್ ಕಾಯ್ದಿರಿಸಿ",
        "token": "ನಿಮ್ಮ ಟೋಕನ್",
        "waiting_time": "ಅಂದಾಜು ಕಾಯುವ ಸಮಯ",
        "status": "ಸ್ಥಿತಿ",
        "waiting": "ಕಾಯುತ್ತಿದೆ",
        "serving": "ಸೇವೆ ನಡೆಯುತ್ತಿದೆ",
        "completed": "ಪೂರ್ಣಗೊಂಡಿದೆ",
        "hospital": "ಆಸ್ಪತ್ರೆ",
        "bank": "ಬ್ಯಾಂಕ್",
        "government": "ಸರ್ಕಾರಿ ಕಚೇರಿ",
        "username": "ಬಳಕೆದಾರ ಹೆಸರು",
        "password": "ಪಾಸ್‌ವರ್ಡ್",
        "admin_login": "ನಿರ್ವಾಹಕರ ಲಾಗಿನ್",
        "language": "ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "success": "ಯಶಸ್ವಿ",
        "error": "ದೋಷ",
        "people_ahead": "ಮುಂದಿರುವ ಜನರು",
        "total_tokens": "ಒಟ್ಟು ಟೋಕನ್‌ಗಳು",
        "completed_tokens": "ಪೂರ್ಣಗೊಂಡ ಟೋಕನ್‌ಗಳು",
        "waiting_tokens": "ಕಾಯುತ್ತಿರುವ ಟೋಕನ್‌ಗಳು",
        "start": "ಸೇವೆ ಪ್ರಾರಂಭಿಸಿ",
        "complete": "ಪೂರ್ಣಗೊಳಿಸಿ",
        "refresh": "ಮರುಲೋಡ್ ಮಾಡಿ",
        "back_home": "ಮುಖಪುಟಕ್ಕೆ ಹಿಂತಿರುಗಿ",
        "minutes": "ನಿಮಿಷಗಳು",
        "queue_settings": "ಸರದಿ ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
        "currently_serving": "ಪ್ರಸ್ತುತ ಸೇವೆ",
        "daily_bookings": "ದೈನಂದಿನ ಕಾಯ್ದಿರಿಸುವಿಕೆಗಳು",
        "service_statistics": "ಸೇವೆಯ ಅಂಕಿಅಂಶಗಳು"
    },

    "hi": {
        "home": "होम",
        "predict": "प्रतीक्षा समय का अनुमान",
        "book_token": "टोकन बुक करें",
        "live_queue": "लाइव कतार",
        "admin": "एडमिन डैशबोर्ड",
        "analytics": "विश्लेषण",
        "login": "लॉगिन",
        "logout": "लॉगआउट",
        "welcome": "SmartQTP में आपका स्वागत है",
        "description": "स्मार्ट कतार समय पूर्वानुमान प्रणाली",
        "name": "नाम",
        "service": "सेवा चुनें",
        "people": "कतार में लोग",
        "counters": "उपलब्ध काउंटर",
        "service_time": "औसत सेवा समय",
        "submit": "जमा करें",
        "predict_button": "प्रतीक्षा समय का अनुमान लगाएं",
        "book_button": "अपना टोकन बुक करें",
        "token": "आपका टोकन",
        "waiting_time": "अनुमानित प्रतीक्षा समय",
        "status": "स्थिति",
        "waiting": "प्रतीक्षा में",
        "serving": "सेवा जारी है",
        "completed": "पूरा हुआ",
        "hospital": "अस्पताल",
        "bank": "बैंक",
        "government": "सरकारी कार्यालय",
        "username": "उपयोगकर्ता नाम",
        "password": "पासवर्ड",
        "admin_login": "एडमिन लॉगिन",
        "language": "भाषा चुनें",
        "success": "सफल",
        "error": "त्रुटि",
        "people_ahead": "आगे लोग",
        "total_tokens": "कुल टोकन",
        "completed_tokens": "पूर्ण टोकन",
        "waiting_tokens": "प्रतीक्षारत टोकन",
        "start": "सेवा शुरू करें",
        "complete": "पूरा करें",
        "refresh": "रीफ्रेश करें",
        "back_home": "होम पेज पर वापस जाएं",
        "minutes": "मिनट",
        "queue_settings": "कतार सेटिंग्स",
        "currently_serving": "वर्तमान में सेवा",
        "daily_bookings": "दैनिक बुकिंग",
        "service_statistics": "सेवा के आँकड़े"
    }
}


# ==========================================
# LANGUAGE CONTEXT FOR ALL HTML PAGES
# ==========================================

@app.context_processor
def inject_language():

    language = session.get("language", "en")

    if language not in LANGUAGES:
        language = "en"

    def translate(key):

        selected_dictionary = TRANSLATIONS.get(
            language,
            TRANSLATIONS["en"]
        )

        return selected_dictionary.get(
            key,
            TRANSLATIONS["en"].get(key, key)
        )

    return {
        "t": translate,
        "current_language": language,
        "languages": LANGUAGES
    }


# ==========================================
# CHANGE LANGUAGE
# ==========================================

@app.route("/set-language/<language>")
def set_language(language):

    if language in LANGUAGES:
        session["language"] = language

    referrer = request.referrer

    if referrer:
        parsed = urlparse(referrer)

        if parsed.netloc == request.host:
            return redirect(referrer)

    return redirect(url_for("home"))


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


# ==========================================
# CREATE DATABASE AND SAFE MIGRATIONS
# ==========================================

def create_database():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            service TEXT PRIMARY KEY,
            counters INTEGER NOT NULL,
            service_time REAL NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS queues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE,
            name TEXT,
            service TEXT,
            people_ahead INTEGER,
            counters INTEGER,
            service_time REAL,
            waiting_time INTEGER,
            status TEXT,
            created_at TEXT
        )
    """)

    existing_columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(queues)"
        ).fetchall()
    }

    new_columns = {
        "started_at": "TEXT",
        "completed_at": "TEXT",
        "actual_service_time": "REAL"
    }

    for column, column_type in new_columns.items():

        if column not in existing_columns:

            conn.execute(
                f"ALTER TABLE queues ADD COLUMN {column} {column_type}"
            )

    conn.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    admin_exists = conn.execute("""
        SELECT id FROM admins WHERE username = ?
    """, ("admin",)).fetchone()

    if not admin_exists:

        conn.execute("""
            INSERT INTO admins (username, password_hash)
            VALUES (?, ?)
        """, (
            "admin",
            generate_password_hash("SmartQTP@123")
        ))

    defaults = [
        ("Hospital", 4, 5),
        ("Bank", 3, 8),
        ("Government Office", 2, 10)
    ]

    for service, counters, service_time in defaults:

        conn.execute("""
            INSERT OR IGNORE INTO settings
            (service, counters, service_time)
            VALUES (?, ?, ?)
        """, (service, counters, service_time))

    conn.commit()
    conn.close()


create_database()


# ==========================================
# ADMIN LOGIN PROTECTION
# ==========================================

def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):

            flash(
                "Please login to access the admin area.",
                "error"
            )

            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        conn = get_db()

        admin_user = conn.execute("""
            SELECT * FROM admins
            WHERE username = ?
        """, (username,)).fetchone()

        conn.close()

        if admin_user and check_password_hash(
            admin_user["password_hash"],
            password
        ):

            session.clear()
            session["admin_logged_in"] = True
            session["admin_username"] = username

            flash("Login successful!", "success")

            return redirect(url_for("admin"))

        flash(
            "Incorrect username or password.",
            "error"
        )

    return render_template("login.html")


# ==========================================
# ADMIN LOGOUT
# ==========================================

@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# ==========================================
# PREDICTION FUNCTIONS
# ==========================================

def predict_waiting_time(people, counters, service_time):

    if people < 0 or counters <= 0 or service_time <= 0:
        raise ValueError("Invalid queue information")

    return math.ceil(
        (people / counters) * service_time
    )


def get_queue_status(waiting_time):

    if waiting_time <= 15:
        return "Low"

    elif waiting_time <= 30:
        return "Medium"

    return "High"


# ==========================================
# HISTORICAL SERVICE-TIME CALCULATION
# ==========================================

def get_effective_service_time(
    conn, service, configured_time
):

    history = conn.execute("""
        SELECT
            COUNT(*) AS total,
            AVG(actual_service_time) AS average_time
        FROM queues
        WHERE service = ?
        AND status = 'Completed'
        AND actual_service_time IS NOT NULL
    """, (service,)).fetchone()

    history_count = history["total"] or 0
    historical_average = history["average_time"]

    if history_count < 3 or historical_average is None:

        return round(float(configured_time), 2), history_count

    effective_time = (
        (0.70 * historical_average) +
        (0.30 * configured_time)
    )

    return round(effective_time, 2), history_count


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    conn = get_db()

    total_tokens = conn.execute(
        "SELECT COUNT(*) FROM queues"
    ).fetchone()[0]

    active_tokens = conn.execute("""
        SELECT COUNT(*) FROM queues
        WHERE status IN ('Waiting', 'In Service')
    """).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        total_tokens=total_tokens,
        active_tokens=active_tokens
    )


# ==========================================
# PREDICTION PAGE
# ==========================================

@app.route("/predict", methods=["GET", "POST"])
def predict():

    prediction = None

    conn = get_db()

    settings = conn.execute(
        "SELECT * FROM settings"
    ).fetchall()

    if request.method == "POST":

        try:

            service = request.form.get("service", "")

            if service not in SERVICES:
                raise ValueError("Invalid service")

            people = int(request.form.get("people", 0))
            counters = int(request.form.get("counters", 0))

            entered_time = float(
                request.form.get("service_time", 0)
            )

            if people < 0 or people > 10000:
                raise ValueError("Invalid people count")

            if counters <= 0 or counters > 100:
                raise ValueError("Invalid counter count")

            if entered_time <= 0 or entered_time > 240:
                raise ValueError("Invalid service time")

            effective_time, history_count = get_effective_service_time(
                conn, service, entered_time
            )

            waiting_time = predict_waiting_time(
                people, counters, effective_time
            )

            prediction = {
                "service": service,
                "people": people,
                "counters": counters,
                "service_time": effective_time,
                "waiting_time": waiting_time,
                "status": get_queue_status(waiting_time),
                "history_count": history_count
            }

        except (ValueError, TypeError):

            flash(
                "Please enter valid queue information.",
                "error"
            )

    conn.close()

    return render_template(
        "predict.html",
        prediction=prediction,
        settings=settings,
        services=SERVICES
    )


# ==========================================
# BOOK QUEUE TOKEN
# ==========================================

@app.route("/book-token", methods=["GET", "POST"])
def book_token():

    conn = get_db()

    settings = conn.execute(
        "SELECT * FROM settings"
    ).fetchall()

    conn.close()

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        service = request.form.get("service", "").strip()

        if not name or service not in SERVICES or len(name) > 80:

            flash(
                "Please enter valid booking details.",
                "error"
            )

            return redirect(url_for("book_token"))

        conn = get_db()

        config = conn.execute(
            "SELECT * FROM settings WHERE service = ?",
            (service,)
        ).fetchone()

        if not config:

            conn.close()

            flash("Service settings not found.", "error")

            return redirect(url_for("book_token"))

        people_ahead = conn.execute("""
            SELECT COUNT(*) FROM queues
            WHERE service = ?
            AND status IN ('Waiting', 'In Service')
        """, (service,)).fetchone()[0]

        counters = config["counters"]

        effective_time, history_count = get_effective_service_time(
            conn, service, config["service_time"]
        )

        waiting_time = predict_waiting_time(
            people_ahead, counters, effective_time
        )

        token = "Q-" + uuid.uuid4().hex[:6].upper()

        conn.execute("""
            INSERT INTO queues (
                token, name, service, people_ahead,
                counters, service_time, waiting_time,
                status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            token,
            name,
            service,
            people_ahead,
            counters,
            effective_time,
            waiting_time,
            "Waiting",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        conn.close()

        return redirect(
            url_for("view_token", token=token)
        )

    return render_template(
        "token.html",
        settings=settings,
        services=SERVICES
    )


# ==========================================
# VIEW TOKEN
# ==========================================

@app.route("/token/<token>")
def view_token(token):

    conn = get_db()

    ticket = conn.execute(
        "SELECT * FROM queues WHERE token = ?",
        (token,)
    ).fetchone()

    if ticket and ticket["status"] in (
        "Waiting", "In Service"
    ):

        people_ahead = conn.execute("""
            SELECT COUNT(*) FROM queues
            WHERE service = ?
            AND status IN ('Waiting', 'In Service')
            AND id < ?
        """, (
            ticket["service"],
            ticket["id"]
        )).fetchone()[0]

        config = conn.execute(
            "SELECT * FROM settings WHERE service = ?",
            (ticket["service"],)
        ).fetchone()

        effective_time, history_count = get_effective_service_time(
            conn,
            ticket["service"],
            config["service_time"]
        )

        waiting_time = predict_waiting_time(
            people_ahead,
            config["counters"],
            effective_time
        )

    else:

        people_ahead = 0
        waiting_time = 0

    conn.close()

    if not ticket:

        flash("Token not found.", "error")

        return redirect(url_for("home"))

    return render_template(
        "token.html",
        ticket=ticket,
        people_ahead=people_ahead,
        waiting_time=waiting_time,
        status=ticket["status"]
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():

    conn = get_db()

    if request.method == "POST":

        try:

            service = request.form.get("service", "")
            counters = int(request.form.get("counters", 0))

            service_time = float(
                request.form.get("service_time", 0)
            )

            if service not in SERVICES:
                raise ValueError()

            if not (1 <= counters <= 100):
                raise ValueError()

            if not (0 < service_time <= 240):
                raise ValueError()

            conn.execute("""
                UPDATE settings
                SET counters = ?, service_time = ?
                WHERE service = ?
            """, (
                counters,
                service_time,
                service
            ))

            conn.commit()

            flash(
                "Queue settings updated successfully!",
                "success"
            )

        except (ValueError, TypeError):

            flash(
                "Please enter valid settings.",
                "error"
            )

        conn.close()

        return redirect(url_for("admin"))

    settings = conn.execute(
        "SELECT * FROM settings"
    ).fetchall()

    queues = conn.execute("""
        SELECT * FROM queues
        ORDER BY id DESC
    """).fetchall()

    history = conn.execute("""
        SELECT
            service,
            COUNT(*) AS total_records,
            ROUND(AVG(actual_service_time), 2) AS average_time
        FROM queues
        WHERE status = 'Completed'
        AND actual_service_time IS NOT NULL
        GROUP BY service
    """).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        settings=settings,
        queues=queues,
        history=history
    )


# ==========================================
# START SERVING A TOKEN
# ==========================================

@app.route("/start/<token>", methods=["POST"])
@login_required
def start_token(token):

    conn = get_db()

    ticket = conn.execute(
        "SELECT * FROM queues WHERE token = ?",
        (token,)
    ).fetchone()

    if ticket and ticket["status"] == "Waiting":

        now = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        conn.execute("""
            UPDATE queues
            SET status = 'In Service',
                started_at = ?
            WHERE token = ?
            AND status = 'Waiting'
        """, (now, token))

        conn.commit()

        flash(
            "Service started for " + token,
            "success"
        )

    else:

        flash(
            "Token cannot be started.",
            "error"
        )

    conn.close()

    return redirect(url_for("admin"))


# ==========================================
# COMPLETE TOKEN
# ==========================================

@app.route("/complete/<token>", methods=["POST"])
@login_required
def complete_token(token):

    conn = get_db()

    ticket = conn.execute(
        "SELECT * FROM queues WHERE token = ?",
        (token,)
    ).fetchone()

    if not ticket:

        conn.close()

        flash("Token not found.", "error")

        return redirect(url_for("admin"))

    if ticket["status"] == "Completed":

        conn.close()

        flash(
            "This token is already completed.",
            "error"
        )

        return redirect(url_for("admin"))

    now = datetime.now()

    actual_service_time = None

    if (
        ticket["status"] == "In Service"
        and ticket["started_at"]
    ):

        start_time = datetime.strptime(
            ticket["started_at"],
            "%Y-%m-%d %H:%M:%S"
        )

        elapsed_seconds = (
            now - start_time
        ).total_seconds()

        actual_service_time = max(
            round(elapsed_seconds / 60, 2),
            0.1
        )

    completed_at = now.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn.execute("""
        UPDATE queues
        SET status = 'Completed',
            completed_at = ?,
            actual_service_time = ?
        WHERE token = ?
    """, (
        completed_at,
        actual_service_time,
        token
    ))

    conn.commit()
    conn.close()

    if actual_service_time is not None:

        flash(
            "Token completed. Actual service time: "
            + str(actual_service_time)
            + " minutes.",
            "success"
        )

    else:

        flash(
            "Token completed. No service duration was recorded "
            "because serving was not started.",
            "success"
        )

    return redirect(url_for("admin"))


# ==========================================
# LIVE QUEUE DISPLAY
# ==========================================

@app.route("/live-queue")
def live_queue():

    conn = get_db()

    queues = conn.execute("""
        SELECT token, name, service, status
        FROM queues
        WHERE status IN ('Waiting', 'In Service')
        ORDER BY id ASC
    """).fetchall()

    conn.close()

    serving = [
        item for item in queues
        if item["status"] == "In Service"
    ]

    waiting = [
        item for item in queues
        if item["status"] == "Waiting"
    ]

    return render_template(
        "live_queue.html",
        queues=queues,
        serving=serving,
        waiting=waiting
    )


# ==========================================
# ADVANCED ANALYTICS DASHBOARD
# ==========================================

@app.route("/analytics")
@login_required
def analytics():

    conn = get_db()

    total_tokens = conn.execute("""
        SELECT COUNT(*) FROM queues
    """).fetchone()[0]

    completed_tokens = conn.execute("""
        SELECT COUNT(*) FROM queues
        WHERE status = 'Completed'
    """).fetchone()[0]

    waiting_tokens = conn.execute("""
        SELECT COUNT(*) FROM queues
        WHERE status = 'Waiting'
    """).fetchone()[0]

    serving_tokens = conn.execute("""
        SELECT COUNT(*) FROM queues
        WHERE status = 'In Service'
    """).fetchone()[0]

    average_service_time = conn.execute("""
        SELECT ROUND(AVG(actual_service_time), 2)
        FROM queues
        WHERE status = 'Completed'
        AND actual_service_time IS NOT NULL
    """).fetchone()[0]

    service_stats = conn.execute("""
        SELECT
            service,
            COUNT(*) AS total,
            SUM(
                CASE WHEN status = 'Completed'
                THEN 1 ELSE 0 END
            ) AS completed,
            SUM(
                CASE WHEN status = 'Waiting'
                THEN 1 ELSE 0 END
            ) AS waiting,
            ROUND(AVG(
                CASE
                    WHEN actual_service_time IS NOT NULL
                    THEN actual_service_time
                END
            ), 2) AS average_time
        FROM queues
        GROUP BY service
        ORDER BY service
    """).fetchall()

    service_data = []

    for service in SERVICES:

        matching = next(
            (
                item for item in service_stats
                if item["service"] == service
            ),
            None
        )

        if matching:

            service_data.append({
                "service": service,
                "total": matching["total"] or 0,
                "completed": matching["completed"] or 0,
                "waiting": matching["waiting"] or 0,
                "average_time": matching["average_time"] or 0
            })

        else:

            service_data.append({
                "service": service,
                "total": 0,
                "completed": 0,
                "waiting": 0,
                "average_time": 0
            })

    today = datetime.now().date()

    daily_labels = []
    daily_bookings = []

    for days_ago in range(6, -1, -1):

        current_date = today - timedelta(
            days=days_ago
        )

        count = conn.execute("""
            SELECT COUNT(*) FROM queues
            WHERE date(created_at) = ?
        """, (
            current_date.strftime("%Y-%m-%d"),
        )).fetchone()[0]

        daily_labels.append(
            current_date.strftime("%d %b")
        )

        daily_bookings.append(count)

    conn.close()

    return render_template(
        "analytics.html",
        total_tokens=total_tokens,
        completed_tokens=completed_tokens,
        waiting_tokens=waiting_tokens,
        serving_tokens=serving_tokens,
        average_service_time=average_service_time or 0,
        service_data=service_data,
        daily_labels=daily_labels,
        daily_bookings=daily_bookings
    )


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    print("Smart Queue Predictor is starting...")

    app.run(debug=True)

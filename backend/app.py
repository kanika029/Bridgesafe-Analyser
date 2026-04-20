from flask import Flask, render_template, jsonify, request
from datetime import datetime
import random
import os

# ===== Explicit template & static folders =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, '..', 'templates')
STATIC_DIR = os.path.join(BASE_DIR, '..', 'static')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

# ===== Thresholds (UPDATED) =====
TEMP_WARNING = 45
TEMP_ALERT = 50

VIB_WARNING = 8
VIB_ALERT = 10

# ===== Data storage =====
history_data = {"timestamps": [], "temperatures": [], "vibrations": []}
logs_data = {"timestamps": [], "events": [], "severity": []}

# ===== Status Function (NEW 🔥) =====
def get_status(temp, vib):
    if temp >= TEMP_ALERT or vib >= VIB_ALERT:
        return "ALERT", "High"
    elif temp > TEMP_WARNING or vib > VIB_WARNING:
        return "ABNORMAL CONDITION DETECTED", "Medium"
    else:
        return "NORMAL", "Low"

# ===== Routes =====
@app.route('/')
def index():
    return render_template('index.html', page="index")

@app.route('/manual')
def manual():
    return render_template('manual.html', page="manual")

@app.route('/history')
def history():
    return render_template('history.html', page="history")

@app.route('/logs')
def logs():
    return render_template('logs.html', page="logs")

# ===== AUTO SIMULATION API =====
@app.route('/data')
def data():
    temp = random.randint(20, 60)
    vib = random.randint(0, 15)
    timestamp = datetime.now().strftime("%H:%M:%S")

    # Store history
    history_data["timestamps"].append(timestamp)
    history_data["temperatures"].append(temp)
    history_data["vibrations"].append(vib)

    # Get status
    status, severity = get_status(temp, vib)

    # Store logs
    logs_data["timestamps"].append(timestamp)
    logs_data["events"].append(status)
    logs_data["severity"].append(severity)

    # Keep last 50 entries
    for dataset in [history_data, logs_data]:
        for key in dataset:
            if len(dataset[key]) > 50:
                dataset[key].pop(0)

    return jsonify({
        "temperature": temp,
        "vibration": vib,
        "status": status
    })

# ===== MANUAL INPUT API (VERY IMPORTANT FIX 🔥) =====
@app.route('/submit_manual', methods=['POST'])
def submit_manual():
    try:
        temp = float(request.form['temperature'])
        vib = float(request.form['vibration'])
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Store history
        history_data["timestamps"].append(timestamp)
        history_data["temperatures"].append(temp)
        history_data["vibrations"].append(vib)

        # Get status
        status, severity = get_status(temp, vib)

        # Store logs
        logs_data["timestamps"].append(timestamp)
        logs_data["events"].append(status)
        logs_data["severity"].append(severity)

        # Keep last 50 entries
        for dataset in [history_data, logs_data]:
            for key in dataset:
                if len(dataset[key]) > 50:
                    dataset[key].pop(0)

        return jsonify({
            "temperature": temp,
            "vibration": vib,
            "status": status
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ===== HISTORY API =====
@app.route('/history_data')
def history_api():
    return jsonify(history_data)

# ===== LOGS API =====
@app.route('/logs_data')
def logs_api():
    return jsonify(logs_data)

# ===== Run App =====
if __name__ == '__main__':
    app.run(debug=True)
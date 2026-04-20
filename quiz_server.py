from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import sys
import subprocess
import threading
import time
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for browser requests

# File to store current quiz state
STATE_FILE = 'quiz_state.json'
SESSION_FILE = 'current_session.json'

# Monitor process management
monitor_process = None
monitor_thread = None
session_start_time = None

def get_current_state():
    """Read current quiz state from file"""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {
        'game_type': 'home',
        'question_num': 0,
        'timestamp': None
    }

def save_state(state):
    """Save quiz state to file"""
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f)

def save_session_info(info):
    """Save session start time"""
    with open(SESSION_FILE, 'w') as f:
        json.dump(info, f)

def get_session_info():
    """Get session info"""
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {}

def run_monitor_background():
    """Run monitor in headless mode (no window)"""
    global monitor_process
    try:
        # Get the Python interpreter from the virtual environment
        import sys
        python_exe = sys.executable
        
        # Run monitor.py with headless flag, logging to file
        log_file = open('monitor_debug.log', 'w')
        
        monitor_process = subprocess.Popen(
            [python_exe, 'monitor_headless.py'],
            stdout=log_file,
            stderr=log_file,
            cwd=os.getcwd()
        )
        print(f"✅ Monitor started (PID: {monitor_process.pid}, Python: {python_exe})")
        print(f"   Debug log: monitor_debug.log")
        sys.stdout.flush()
    except Exception as e:
        print(f"❌ Failed to start monitor: {e}")
        import traceback
        traceback.print_exc()

def stop_monitor_background():
    """Stop the background monitor"""
    global monitor_process
    if monitor_process and monitor_process.poll() is None:
        try:
            monitor_process.terminate()
            monitor_process.wait(timeout=5)
            print("✅ Monitor stopped gracefully")
        except subprocess.TimeoutExpired:
            monitor_process.kill()
            print("⚠️ Monitor killed forcefully")
        except Exception as e:
            print(f"❌ Error stopping monitor: {e}")
        finally:
            monitor_process = None

@app.route('/update_state', methods=['POST'])
def update_state():
    """Receive quiz state updates from app.js"""
    data = request.json
    save_state(data)
    return jsonify({'status': 'ok'})

@app.route('/get_state', methods=['GET'])
def get_state():
    """Return current quiz state for monitor.py"""
    return jsonify(get_current_state())

@app.route('/start_quiz', methods=['POST'])
def start_quiz():
    """Start monitoring when quiz begins"""
    global monitor_process, session_start_time
    
    if monitor_process is None or monitor_process.poll() is not None:
        session_start_time = datetime.now()
        save_session_info({'start_time': session_start_time.isoformat()})
        
        # Start monitor in background thread
        monitor_thread = threading.Thread(target=run_monitor_background, daemon=True)
        monitor_thread.start()
        
        return jsonify({'status': 'monitor_started'}), 200
    
    return jsonify({'status': 'monitor_already_running'}), 200

@app.route('/end_quiz', methods=['POST'])
def end_quiz():
    """Stop monitoring and generate reports when quiz ends"""
    global monitor_process, session_start_time
    
    print("⏹️ End quiz called - stopping monitor...")
    sys.stdout.flush()
    
    # Stop the monitor
    stop_monitor_background()
    
    # Wait for monitor process to complete - minimum wait
    time.sleep(1)
    
    # Check if reports were generated
    csv_exists = os.path.exists('distraction_report.csv')
    html_exists = os.path.exists('distraction_report.html')
    
    print(f"📊 CSV exists: {csv_exists}, HTML exists: {html_exists}")
    sys.stdout.flush()
    
    reports_exist = {
        'csv': csv_exists,
        'html': html_exists
    }
    
    return jsonify({
        'status': 'quiz_ended',
        'reports_generated': reports_exist,
        'reports': {
            'csv': 'distraction_report.csv' if reports_exist['csv'] else None,
            'html': 'distraction_report.html' if reports_exist['html'] else None
        }
    }), 200

@app.route('/monitor_status', methods=['GET'])
def monitor_status():
    """Check if monitor is running"""
    global monitor_process
    
    is_running = False
    if monitor_process:
        is_running = monitor_process.poll() is None
    
    return jsonify({
        'is_running': is_running,
        'reports': {
            'csv': os.path.exists('distraction_report.csv'),
            'html': os.path.exists('distraction_report.html')
        }
    })

@app.route('/download_report/<report_type>', methods=['GET'])
def download_report(report_type):
    """Trigger report download"""
    if report_type == 'csv':
        filename = 'distraction_report.csv'
    elif report_type == 'html':
        filename = 'distraction_report.html'
    else:
        return jsonify({'error': 'invalid report type'}), 400
    
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        return content, 200, {'Content-Disposition': f'attachment; filename="{filename}"'}
    
    return jsonify({'error': 'report not found'}), 404

@app.route('/get_report_data', methods=['GET'])
def get_report_data():
    """Return the latest distraction report data as JSON"""
    try:
        if os.path.exists('distraction_report.csv'):
            with open('distraction_report.csv', 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if len(lines) >= 2:
                    # Parse the CSV data
                    headers = lines[0].strip().split(',')
                    data_line = lines[1].strip().split(',')
                    
                    report = {
                        'session_start': data_line[0] if len(data_line) > 0 else '',
                        'session_end': data_line[1] if len(data_line) > 1 else '',
                        'total_time': float(data_line[2]) if len(data_line) > 2 else 0,
                        'focus_percentage': float(data_line[3].replace('%', '')) if len(data_line) > 3 else 0,
                        'distraction_count': int(data_line[4]) if len(data_line) > 4 else 0,
                        'details': data_line[5] if len(data_line) > 5 else ''
                    }
                    return jsonify({'status': 'success', 'report': report}), 200
        
        return jsonify({'status': 'no_report', 'report': None}), 200
    except Exception as e:
        print(f"Error reading report: {e}")
        return jsonify({'status': 'error', 'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Quiz Server & Monitor Control System")
    print("   Listening on http://localhost:5000")
    app.run(port=5000, debug=False)

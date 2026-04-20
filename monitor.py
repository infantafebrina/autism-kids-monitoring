import cv2
import mediapipe as mp
import time
import csv
from datetime import datetime
import os
import requests
import json
from collections import defaultdict

# Initialize MediaPipe
mp_face_mesh = mp.solutions.face_mesh

# Tracking variables
is_distracted = False
distraction_start_time = None
distractions = []  # Now stores: (start_time, end_time, duration, game_type, question_num)
current_quiz_state = {'game_type': 'home', 'question_num': 0}

# Question mappings
picture_questions = ['🍎 Apple', '🐶 Dog', '🚗 Car', '🎈 Balloon']
shape_types = ['Triangle', 'Circle', 'Square']

def get_quiz_state():
    """Fetch current quiz state from Flask server"""
    try:
        response = requests.get('http://localhost:5000/get_state', timeout=1)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {'game_type': 'home', 'question_num': 0}

# Head pose detection
def get_head_pose(face_landmarks, img_w, img_h):
    nose_tip = face_landmarks.landmark[1]
    left_side = face_landmarks.landmark[234]
    right_side = face_landmarks.landmark[454]

    nose_x = int(nose_tip.x * img_w)
    left_x = int(left_side.x * img_w)
    right_x = int(right_side.x * img_w)

    dist_left = abs(nose_x - left_x)
    dist_right = abs(right_x - nose_x)

    if dist_left == 0 or dist_right == 0:
        return "Unknown"

    ratio = dist_left / dist_right

    if ratio < 0.4:
        return "Left"
    elif ratio > 2.5:
        return "Right"

    top_head = face_landmarks.landmark[10]
    bottom_chin = face_landmarks.landmark[152]

    top_y = int(top_head.y * img_h)
    bottom_y = int(bottom_chin.y * img_h)
    nose_y = int(nose_tip.y * img_h)

    vert_dist_top = abs(nose_y - top_y)
    vert_dist_bottom = abs(bottom_y - nose_y)

    if vert_dist_bottom > 0:
        vert_ratio = vert_dist_top / vert_dist_bottom
        if vert_ratio < 0.4:
            return "Up"
        elif vert_ratio > 1.8:
            return "Down"

    return "Forward"

def get_quiz_description(game_type, question_num):
    """Get human-readable quiz part description"""
    if game_type == 'home':
        return "Home Menu"
    elif game_type == 'picture':
        if 1 <= question_num <= len(picture_questions):
            return f"Picture Game - Q{question_num}: {picture_questions[question_num-1]}"
        return f"Picture Game - Q{question_num}"
    elif game_type == 'shape':
        return f"Shape Game - Matching shapes"
    return "Unknown"

def generate_csv_report(session_start):
    """Generate detailed CSV report with distraction breakdown"""
    session_end = datetime.now()
    total_session_time = (session_end - session_start).total_seconds()

    total_distraction_time = sum([d[2] for d in distractions])
    focused_time = total_session_time - total_distraction_time
    focus_percentage = (focused_time / total_session_time) * 100 if total_session_time > 0 else 0

    report_filename = "distraction_report.csv"
    
    with open(report_filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        # Header
        writer.writerow([
            'Session Start', 'Session End', 'Total Time (s)', 'Focus %', 
            'Total Distractions', 'Total Distraction Time (s)'
        ])
        
        # Summary row
        writer.writerow([
            session_start.strftime("%Y-%m-%d %H:%M:%S"),
            session_end.strftime("%Y-%m-%d %H:%M:%S"),
            f"{total_session_time:.1f}",
            f"{focus_percentage:.1f}%",
            len(distractions),
            f"{total_distraction_time:.1f}"
        ])
        
        writer.writerow([])  # Blank line
        writer.writerow(["DETAILED DISTRACTION BREAKDOWN"])
        writer.writerow(["Distraction #", "Start Time", "Duration (s)", "Quiz Part"])
        
        # Detailed distraction rows
        for i, (start, end, duration, game, question) in enumerate(distractions, 1):
            quiz_desc = get_quiz_description(game, question)
            writer.writerow([
                i,
                datetime.fromtimestamp(start).strftime("%H:%M:%S"),
                f"{duration:.1f}",
                quiz_desc
            ])

def generate_html_report(session_start):
    """Generate interactive HTML report with visualization"""
    session_end = datetime.now()
    total_session_time = (session_end - session_start).total_seconds()

    total_distraction_time = sum([d[2] for d in distractions])
    focused_time = total_session_time - total_distraction_time
    focus_percentage = (focused_time / total_session_time) * 100 if total_session_time > 0 else 0

    # Group distractions by quiz part
    distractions_by_part = defaultdict(list)
    for start, end, duration, game, question in distractions:
        part = get_quiz_description(game, question)
        distractions_by_part[part].append(duration)

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Quiz Distraction Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 20px;
                min-height: 100vh;
            }}
            .container {{
                max-width: 1000px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                padding: 30px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            }}
            h1 {{
                color: #333;
                text-align: center;
                margin-bottom: 10px;
            }}
            .summary {{
                display: grid;
                grid-template-columns: 1fr 1fr 1fr;
                gap: 20px;
                margin: 30px 0;
            }}
            .stat-box {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
            }}
            .stat-box .number {{
                font-size: 36px;
                font-weight: bold;
                margin: 10px 0;
            }}
            .stat-box .label {{
                font-size: 14px;
                opacity: 0.9;
            }}
            .breakdown {{
                margin-top: 30px;
            }}
            .breakdown h2 {{
                color: #333;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
            }}
            .part-item {{
                background: #f9f9f9;
                padding: 15px;
                margin: 10px 0;
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }}
            .part-item .part-name {{
                font-weight: bold;
                color: #333;
                margin-bottom: 8px;
            }}
            .part-item .part-stats {{
                display: flex;
                gap: 30px;
                color: #666;
                font-size: 14px;
            }}
            .progress-bar {{
                width: 100%;
                height: 20px;
                background: #e0e0e0;
                border-radius: 10px;
                overflow: hidden;
                margin: 15px 0;
            }}
            .progress-fill {{
                height: 100%;
                background: linear-gradient(90deg, #667eea, #764ba2);
                transition: width 0.3s;
            }}
            .good {{ background: linear-gradient(90deg, #43e97b, #38f9d7); }}
            .warning {{ background: linear-gradient(90deg, #fa709a, #fee140); }}
            .critical {{ background: linear-gradient(90deg, #ff6b6b, #ff5252); }}
            .footer {{
                text-align: center;
                margin-top: 30px;
                color: #999;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📊 Quiz Attention Analysis Report</h1>
            <p style="text-align: center; color: #666;">
                Session: {session_start.strftime("%Y-%m-%d %H:%M:%S")} to {session_end.strftime("%H:%M:%S")}
            </p>
            
            <div class="summary">
                <div class="stat-box">
                    <div class="label">Focus Percentage</div>
                    <div class="number">{focus_percentage:.1f}%</div>
                    <div class="progress-bar">
                        <div class="progress-fill {"good" if focus_percentage >= 80 else "warning" if focus_percentage >= 60 else "critical"}" 
                             style="width: {focus_percentage}%"></div>
                    </div>
                </div>
                <div class="stat-box">
                    <div class="label">Total Session Time</div>
                    <div class="number">{int(total_session_time)}s</div>
                    <div style="font-size: 12px;">({total_session_time/60:.1f} minutes)</div>
                </div>
                <div class="stat-box">
                    <div class="label">Distraction Events</div>
                    <div class="number">{len(distractions)}</div>
                    <div style="font-size: 12px;">({total_distraction_time:.1f}s total)</div>
                </div>
            </div>
            
            <div class="breakdown">
                <h2>📍 Distraction Breakdown by Quiz Part</h2>
    """
    
    # Add breakdown for each quiz part
    for part, durations in sorted(distractions_by_part.items()):
        num_events = len(durations)
        total_duration = sum(durations)
        avg_duration = total_duration / num_events if num_events > 0 else 0
        
        html_content += f"""
                <div class="part-item">
                    <div class="part-name">🎮 {part}</div>
                    <div class="part-stats">
                        <div>Events: <strong>{num_events}</strong></div>
                        <div>Total Time: <strong>{total_duration:.1f}s</strong></div>
                        <div>Avg per Event: <strong>{avg_duration:.1f}s</strong></div>
                    </div>
                </div>
        """
    
    html_content += """
            </div>
            
            <div class="footer">
                <p>This report was generated automatically by the Quiz Attention Monitor</p>
                <p>Generated on: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    with open("distraction_report.html", "w", encoding='utf-8') as f:
        f.write(html_content)

def generate_report(session_start):
    """Generate both CSV and HTML reports"""
    generate_csv_report(session_start)
    generate_html_report(session_start)
    print("\n✅ Reports saved successfully!")
    print("   📄 distraction_report.csv (detailed data)")
    print("   📊 distraction_report.html (visual report - open in browser)")

def main():
    global is_distracted, distraction_start_time, distractions, current_quiz_state

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Cannot access webcam")
        return

    session_start = datetime.now()
    print("🎮 Quiz Attention Monitor Started")
    print("📱 Make sure quiz app is running in browser")
    print("⏹️  Press 'q' to stop...\n")

    # ✅ Use context manager (important fix)
    with mp_face_mesh.FaceMesh(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as face_mesh:

        frame_count = 0
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                continue

            image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
            results = face_mesh.process(image)

            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            h, w, _ = image.shape

            face_detected = False
            direction = "Forward"

            if results.multi_face_landmarks:
                face_detected = True
                for face_landmarks in results.multi_face_landmarks:
                    direction = get_head_pose(face_landmarks, w, h)
                    break

            currently_distracted = (not face_detected) or (direction != "Forward")
            current_time = time.time()

            # Update quiz state periodically
            if frame_count % 30 == 0:  # Every 30 frames
                current_quiz_state = get_quiz_state()

            if currently_distracted and not is_distracted:
                is_distracted = True
                distraction_start_time = current_time

            elif not currently_distracted and is_distracted:
                duration = current_time - distraction_start_time
                if duration > 1.5:
                    distractions.append((
                        distraction_start_time, 
                        current_time, 
                        duration,
                        current_quiz_state['game_type'],
                        current_quiz_state['question_num']
                    ))
                is_distracted = False

            # UI
            status_text = "❌ Distracted" if is_distracted else "✅ Focused"
            status_color = (0, 0, 255) if is_distracted else (0, 255, 0)
            quiz_text = get_quiz_description(current_quiz_state['game_type'], current_quiz_state['question_num'])

            cv2.putText(image, status_text, (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)

            cv2.putText(image, f"Pose: {direction}", (20, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.putText(image, f"Current: {quiz_text}", (20, 130),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

            cv2.imshow("Attention Monitor", image)
            frame_count += 1

            if cv2.waitKey(5) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    generate_report(session_start)


if __name__ == "__main__":
    main()


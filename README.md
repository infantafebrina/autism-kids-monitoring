# Quiz App with Automatic Attention Monitoring & Report Generation

A fun educational quiz game for children with autism spectrum disorder, featuring **automatic background attention tracking** and detailed distraction reports.

## Features

- **Two Interactive Games:**
  - 🍎 Picture Identification Game
  - ⭐ Shape Matching Game
  
- **Automatic Background Monitoring:**
  - Real-time head pose detection via webcam
  - Starts automatically when quiz begins
  - Runs **invisibly in the background** (no window shown to user)
  - Tracks when user is looking away or not focused
  
- **Automatic Report Generation:**
  - Generates reports automatically when quiz ends
  - Opens interactive HTML report in browser
  - Shows which quiz parts had the most distractions

## Quick Start (Recommended)

### Option 1: One-Click Start (Batch File - Windows)
```powershell
start_app.bat
```
This will:
1. Install dependencies
2. Start the Flask server
3. Open the quiz in your browser
4. Handle everything automatically

### Option 2: PowerShell
```powershell
powershell -ExecutionPolicy Bypass -File start_app.ps1
```

### Option 3: Manual Setup

**Step 1: Install Dependencies**
```powershell
pip install -r requirements.txt
```

**Step 2: Start the Flask Server**
Open a terminal and run:
```powershell
python quiz_server.py
```

**Step 3: Open the Quiz App**
- Option A: Double-click `index.html` 
- Option B: Run `python -m http.server 8000` and visit `http://localhost:8000`

That's it! The monitoring will start automatically when you begin the quiz.

## How It Works

### Automatic Workflow:
1. **User opens quiz app** → Server waiting
2. **User clicks "Start Game"** → Monitor starts automatically in background
3. **User plays quiz** → Attention tracked invisibly via webcam
4. **User finishes quiz** → Monitor stops automatically
5. **Report appears** → Browser opens HTML report with results

### Technical Architecture:

**Flask Server** (`quiz_server.py`)
- Runs on `http://localhost:5000`
- Manages quiz state tracking
- Controls monitor startup/shutdown
- No visible window

**Headless Monitor** (`monitor_headless.py`)
- Runs as background process
- Uses webcam and face detection
- Reads quiz state from server
- No window shown to user
- Tracks head movement and attention

**Quiz App** (`index.html` + `app.js`)
- Calls `/start_quiz` when game begins
- Calls `/end_quiz` when game ends
- Reports auto-open in browser

## Reports Generated

### distraction_report.csv
Detailed numerical data:
- Session start/end times
- Total focus percentage
- All distraction events with timestamps

### distraction_report.html
Interactive visual report showing:
- **Focus Percentage** - Overall attention score
- **Distraction Count** - Number of events
- **By Quiz Section Breakdown:**
  - Picture Game - Q1: Apple (2 events, 4.5s total)
  - Picture Game - Q2: Dog (1 event, 2.1s total)
  - Shape Game (3 events, 5.2s total)

Color indicators:
- 🟢 Green (80%+): Excellent focus
- 🟡 Yellow (60-80%): Good focus
- 🔴 Red (<60%): Needs improvement

## Files

- `index.html` - Quiz game interface
- `app.js` - Game logic with auto-monitor triggers
- `style.css` - UI styling
- `quiz_server.py` - Flask server for quiz control & state
- `monitor_headless.py` - Invisible attention monitor
- `start_app.bat` - One-click Windows startup
- `start_app.ps1` - One-click PowerShell startup
- `distraction_report.csv` - Raw data (auto-generated)
- `distraction_report.html` - Visual report (auto-generated)

## Troubleshooting

**"Cannot access webcam"**
- Check camera permissions
- Ensure no other app is using the webcam
- Try restarting the app

**Port 5000 already in use**
- Close other Flask applications
- Or modify `quiz_server.py` line: `app.run(port=5001, debug=False)`

**Reports not generated**
- Make sure quiz_server.py finished completely
- Check that both apps were running simultaneously
- Reports appear in the app directory

**CORS errors in console**
- This is normal if server not running - ignore it
- Reports still generate correctly

## System Requirements

- Python 3.7+
- Webcam (for monitoring)
- Windows/Mac/Linux

## Privacy

- Monitoring only tracks **head position**, not face images
- No recording or storage of video
- Only timestamps and attention data saved
- Reports are local files (not uploaded anywhere)

## Tips for Best Results

- Position webcam at eye level
- Ensure good lighting
- Keep face visible to camera
- Monitor tracks head movement, not blinking
- Only distractions >1.5s are recorded (ignores brief glances)

## Customization

To change quiz timeout before auto-report:
- Edit `app.js` line: `setTimeout(() => { ... }, 2000);`

To adjust distraction sensitivity:
- Edit `monitor_headless.py` line: `if duration > 1.5:` (change 1.5 to different value)

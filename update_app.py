import sys
import os

app_js_path = r"c:\Users\Infanta Febrina\autism-quiz-app\app.js"

with open(app_js_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update Picture Game
content = content.replace(
    "function loadPictureQuestion() {",
    "function loadPictureQuestion() {\n    localGameStats.startTime = Date.now();\n    localGameStats.attempts = 0;\n    speakInstruction('What is this?');"
)

content = content.replace(
    "function checkPictureAnswer(selected, correct) {",
    "function checkPictureAnswer(selected, correct) {\n    localGameStats.attempts++;"
)

content = content.replace(
    "feedback.textContent = 'Great Job! ⭐';",
    "localGameStats.correctAnswers++;\n        localGameStats.totalQuestions++;\n        localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);\n        rewardSound.play().catch(e=>{});\n        feedback.textContent = 'Great Job! ⭐';"
)

content = content.replace(
    "feedback.textContent = 'Try Again! 🤔';",
    "localGameStats.mistakes++;\n        feedback.textContent = 'Try Again! 🤔';"
)

# 2. Update Shape Game
content = content.replace(
    "function initShapeGame() {",
    "function initShapeGame() {\n    localGameStats.startTime = Date.now();"
)

content = content.replace(
    "document.getElementById('shape-feedback').textContent = 'Perfect! ⭐';",
    "rewardSound.play().catch(e=>{});\n                document.getElementById('shape-feedback').textContent = 'Perfect! ⭐';"
)

content = content.replace(
    "if (matchedCount === totalShapes) {",
    "if (matchedCount === totalShapes) {\n                     localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);\n                     localGameStats.correctAnswers += totalShapes;\n                     localGameStats.totalQuestions += totalShapes;"
)

content = content.replace(
    "document.getElementById('shape-feedback').textContent = 'Try a different spot! 🤔';",
    "localGameStats.mistakes++;\n                document.getElementById('shape-feedback').textContent = 'Try a different spot! 🤔';"
)

with open(app_js_path, "w", encoding="utf-8") as f:
    f.write(content)

# 3. Append New Games Logic
new_games = """

// --- Color Game Logic ---
const colorQuestions = [
    { target: 'blue', instruction: 'Select Blue', answerCode: '#4facfe', options: [{code: '#4facfe', name: 'blue'}, {code: '#a1c4fd', name: 'light blue'}, {code: '#43e97b', name: 'green'}] },
    { target: 'red', instruction: 'Select Red', answerCode: '#ff758c', options: [{code: '#ff758c', name: 'red'}, {code: '#ffb199', name: 'orange'}, {code: '#fda085', name: 'peach'}] },
    { target: 'yellow', instruction: 'Select Yellow', answerCode: '#f6d365', options: [{code: '#f6d365', name: 'yellow'}, {code: '#ffcc00', name: 'gold'}, {code: '#4caf50', name: 'light green'}] }
];

let currentColQuestion = 0;

function initColorGame() {
    currentColQuestion = 0;
    loadColorQuestion();
}

function loadColorQuestion() {
    const q = colorQuestions[currentColQuestion];
    updateQuizState('color', currentColQuestion + 1);
    
    localGameStats.startTime = Date.now();
    speakInstruction(q.instruction);
    document.getElementById('color-question').textContent = q.instruction;
    
    const optionsContainer = document.getElementById('color-options');
    optionsContainer.innerHTML = '';
    const feedback = document.getElementById('color-feedback');
    feedback.textContent = '';
    feedback.className = 'feedback';
    
    // Shuffle options
    const shuffled = [...q.options].sort(() => Math.random() - 0.5);
    
    shuffled.forEach(opt => {
        const btn = document.createElement('div');
        btn.className = 'color-option-btn';
        btn.style.backgroundColor = opt.code;
        btn.onclick = () => checkColorAnswer(opt.code, q.answerCode);
        optionsContainer.appendChild(btn);
    });
}

function checkColorAnswer(selected, correct) {
    const feedback = document.getElementById('color-feedback');
    if (selected === correct) {
        localGameStats.correctAnswers++;
        localGameStats.totalQuestions++;
        localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);
        
        feedback.textContent = 'Beautiful! ⭐';
        feedback.className = 'feedback success';
        rewardSound.play().catch(e=>{});
        triggerReward();
        
        setTimeout(() => {
            currentColQuestion++;
            if (currentColQuestion < colorQuestions.length) {
                loadColorQuestion();
            } else {
                feedback.textContent = 'All colors matched! 🎉';
                setTimeout(() => {
                    endMonitor().then(() => goHome());
                }, 1500);
            }
        }, 2000);
    } else {
        localGameStats.mistakes++;
        feedback.textContent = 'Try another color! 🤔';
        feedback.className = 'feedback error';
        if (navigator.vibrate) navigator.vibrate(200);
    }
}

// --- Sound Game Logic ---
// We simulate sounds via speech synthesis or simple Audio URLs
const soundQuestions = [
    { animal: 'Cat', emoji: '🐱', soundUrl: 'https://actions.google.com/sounds/v1/animals/cat_meow_2.ogg', options: ['🐶', '🐱', '🐴'] },
    { animal: 'Dog', emoji: '🐶', soundUrl: 'https://actions.google.com/sounds/v1/animals/dog_barking.ogg', options: ['🐶', '🐱', '🐮'] },
    { animal: 'Cow', emoji: '🐮', soundUrl: 'https://actions.google.com/sounds/v1/animals/cow_moo_1.ogg', options: ['🐮', '🐴', '🐷'] }
];

let currentSoundQuestion = 0;
let currentAudio = null;

function initSoundGame() {
    currentSoundQuestion = 0;
    loadSoundQuestion();
}

function playCurrentSound() {
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
    }
    const q = soundQuestions[currentSoundQuestion];
    currentAudio = new Audio(q.soundUrl);
    currentAudio.play().catch(e => {
        // Fallback to speech if audio blocked
        speakInstruction("The " + q.animal + " sound");
    });
}

// Ensure replayInstruction uses this for sound game
window.replayInstruction = function(gameType) {
    if (gameType === 'picture') speakInstruction('What is this?');
    else if (gameType === 'color') speakInstruction(colorQuestions[currentColQuestion].instruction);
    else if (gameType === 'sound') playCurrentSound();
    else if (gameType === 'number') speakInstruction(numberQuestions[currentNumQuestion].instruction);
}

function loadSoundQuestion() {
    const q = soundQuestions[currentSoundQuestion];
    updateQuizState('sound', currentSoundQuestion + 1);
    
    localGameStats.startTime = Date.now();
    playCurrentSound();
    
    const optionsContainer = document.getElementById('sound-options');
    optionsContainer.innerHTML = '';
    const feedback = document.getElementById('sound-feedback');
    feedback.textContent = '';
    feedback.className = 'feedback';
    
    const shuffled = [...q.options].sort(() => Math.random() - 0.5);
    
    shuffled.forEach(opt => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = opt;
        btn.onclick = () => checkSoundAnswer(opt, q.emoji);
        optionsContainer.appendChild(btn);
    });
}

function checkSoundAnswer(selected, correct) {
    const feedback = document.getElementById('sound-feedback');
    if (selected === correct) {
        localGameStats.correctAnswers++;
        localGameStats.totalQuestions++;
        localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);
        
        feedback.textContent = 'You got it! 🎵';
        feedback.className = 'feedback success';
        rewardSound.play().catch(e=>{});
        triggerReward();
        
        setTimeout(() => {
            currentSoundQuestion++;
            if (currentSoundQuestion < soundQuestions.length) {
                loadSoundQuestion();
            } else {
                feedback.textContent = 'Great listening skills! 🎉';
                setTimeout(() => {
                    endMonitor().then(() => goHome());
                }, 1500);
            }
        }, 2000);
    } else {
        localGameStats.mistakes++;
        feedback.textContent = 'Listen again! 🤔';
        feedback.className = 'feedback error';
        if (navigator.vibrate) navigator.vibrate(200);
    }
}

// --- Number Game Logic ---
const numberQuestions = [
    { target: 7, instruction: 'Tap number 7', options: [6, 7, 8] },
    { target: 4, instruction: 'Tap number 4', options: [3, 4, 5] },
    { target: 9, instruction: 'Tap number 9', options: [8, 9, 10] }
];

let currentNumQuestion = 0;

function initNumberGame() {
    currentNumQuestion = 0;
    loadNumberQuestion();
}

function loadNumberQuestion() {
    const q = numberQuestions[currentNumQuestion];
    updateQuizState('number', currentNumQuestion + 1);
    
    localGameStats.startTime = Date.now();
    speakInstruction(q.instruction);
    document.getElementById('number-question').textContent = q.instruction;
    
    const optionsContainer = document.getElementById('number-options');
    optionsContainer.innerHTML = '';
    const feedback = document.getElementById('number-feedback');
    feedback.textContent = '';
    feedback.className = 'feedback';
    
    const shuffled = [...q.options].sort(() => Math.random() - 0.5);
    
    shuffled.forEach(opt => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = opt;
        btn.onclick = () => checkNumberAnswer(opt, q.target);
        optionsContainer.appendChild(btn);
    });
}

function checkNumberAnswer(selected, correct) {
    const feedback = document.getElementById('number-feedback');
    if (selected === correct) {
        localGameStats.correctAnswers++;
        localGameStats.totalQuestions++;
        localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);
        
        feedback.textContent = 'Spot on! ⭐';
        feedback.className = 'feedback success';
        rewardSound.play().catch(e=>{});
        triggerReward();
        
        setTimeout(() => {
            currentNumQuestion++;
            if (currentNumQuestion < numberQuestions.length) {
                loadNumberQuestion();
            } else {
                feedback.textContent = 'You know your numbers! 🎉';
                setTimeout(() => {
                    endMonitor().then(() => goHome());
                }, 1500);
            }
        }, 2000);
    } else {
        localGameStats.mistakes++;
        feedback.textContent = 'Close, try again! 🤔';
        feedback.className = 'feedback error';
        if (navigator.vibrate) navigator.vibrate(200);
    }
}
"""

with open(app_js_path, "a", encoding="utf-8") as f:
    f.write(new_games)

print("Games fully integrated!")

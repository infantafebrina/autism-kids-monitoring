// --- Global State ---
let currentScreen = 'home-screen';
let quizSessionActive = false;

// --- Local Tracking State ---
let localGameStats = {
    attempts: 0,
    startTime: 0,
    totalResponseTime: 0,
    correctAnswers: 0,
    totalQuestions: 0,
    mistakes: 0 // for shape/color
};

function resetLocalStats() {
    localGameStats = {
        attempts: 0,
        startTime: Date.now(),
        totalResponseTime: 0,
        correctAnswers: 0,
        totalQuestions: 0,
        mistakes: 0
    };
}

// --- Voice & Sound ---
function speakInstruction(text) {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 0.9;
        window.speechSynthesis.speak(utterance);
    }
}

function replayInstruction(gameType) {
    if (gameType === 'picture') speakInstruction('What is this?');
    else if (gameType === 'color') speakInstruction('Select Blue');
    else if (gameType === 'number') speakInstruction('Tap number 7');
}

const rewardSound = new Audio('https://actions.google.com/sounds/v1/cartoon/cartoon_boing.ogg');

// --- Quiz State Tracking for Monitor ---
let quizState = {
    game_type: 'home',
    question_num: 0,
    timestamp: new Date().toISOString()
};

function updateQuizState(gameType, questionNum = 0) {
    quizState = {
        game_type: gameType,
        question_num: questionNum,
        timestamp: new Date().toISOString()
    };
    
    // Send to server so monitor.py can read it
    fetch('http://localhost:5000/update_state', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(quizState)
    }).catch(e => console.log('Monitor server not running'));
}

async function startMonitor() {
    // Start the monitoring system
    try {
        const response = await fetch('http://localhost:5000/start_quiz', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        console.log('✅ Monitor started:', data);
        quizSessionActive = true;
    } catch (e) {
        console.log('⚠️ Could not start monitor (server may not be running)');
    }
}

async function endMonitor() {
    // Stop the monitoring system - report shows immediately
    try {
        const response = await fetch('http://localhost:5000/end_quiz', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        console.log('✅ Monitor stopped:', data);
        quizSessionActive = false;
        
        // Show report immediately
        displayReport();
    } catch (e) {
        console.error('❌ Error stopping monitor:', e);
        displayReport();
    }
}

function openReport() {
    // Display report modal immediately
    displayReport();
}

async function displayReport() {
    // Fetch report data from server
    try {
        const response = await fetch('http://localhost:5000/get_report_data');
        const data = await response.json();
        
        if (data.status === 'success' && data.report) {
            const report = data.report;
            
            // Update modal with report data
            document.getElementById('modal-focus').textContent = report.focus_percentage.toFixed(1) + '%';
            document.getElementById('modal-time').textContent = Math.round(report.total_time) + 's';
            document.getElementById('modal-distractions').textContent = report.distraction_count;
            
            let accuracy = 0;
            if (localGameStats.totalQuestions > 0) {
                accuracy = (localGameStats.correctAnswers / localGameStats.totalQuestions) * 100;
            } else if (localGameStats.correctAnswers > 0 || localGameStats.mistakes > 0) {
                accuracy = Math.max(0, 100 - (localGameStats.mistakes * 10));
                if (localGameStats.correctAnswers === 0) accuracy = 0;
            }
            
            document.getElementById('modal-accuracy').textContent = accuracy.toFixed(0) + '%';
            document.getElementById('modal-game-time').textContent = (localGameStats.totalResponseTime / 1000).toFixed(1) + 's';
            
            // Show appropriate message based on focus percentage
            const messageEl = document.getElementById('modal-message');
            let message = '';
            let messageClass = '';
            
            if (report.focus_percentage >= 80) {
                message = '🎉 Excellent Focus! You did great!';
                messageClass = 'excellent';
            } else if (report.focus_percentage >= 60) {
                message = '👍 Good Job! You stayed mostly focused.';
                messageClass = 'good';
            } else if (report.focus_percentage >= 40) {
                message = '⚠️ Fair effort. Try to stay more focused next time.';
                messageClass = 'fair';
            } else {
                message = '💪 Keep trying! Work on staying focused longer.';
                messageClass = 'needs-improvement';
            }
            
            messageEl.textContent = message;
            messageEl.className = 'report-message ' + messageClass;
        } else {
            document.getElementById('modal-message').textContent = '✅ Quiz completed!';
            document.getElementById('modal-message').className = 'report-message good';
        }
        
        // Show report modal
        document.getElementById('report-modal').style.display = 'flex';
    } catch (e) {
        console.error('Error displaying report:', e);
        document.getElementById('modal-message').textContent = '✅ Quiz completed!';
        document.getElementById('modal-message').className = 'report-message good';
        document.getElementById('report-modal').style.display = 'flex';
    }
}

function closeReportModal() {
    document.getElementById('report-modal').style.display = 'none';
    goHome();
}

// --- Screen Management ---
function showScreen(screenId) {
    document.getElementById(currentScreen).classList.remove('active');
    document.getElementById(screenId).classList.add('active');
    currentScreen = screenId;
}

function startGame(type) {
    startMonitor();  // Start monitor in background
    resetLocalStats();
    
    if (type === 'picture') {
        updateQuizState('picture', 0);
        initPictureGame();
        showScreen('picture-screen');
    } else if (type === 'shape') {
        updateQuizState('shape', 0);
        initShapeGame();
        showScreen('shape-screen');
    } else if (type === 'color') {
        updateQuizState('color', 0);
        initColorGame();
        showScreen('color-screen');
    } else if (type === 'sound') {
        updateQuizState('sound', 0);
        initSoundGame();
        showScreen('sound-screen');
    } else if (type === 'number') {
        updateQuizState('number', 0);
        initNumberGame();
        showScreen('number-screen');
    }
}

function goHome() {
    updateQuizState('home', 0);
    showScreen('home-screen');
    // Clear feedback
    document.getElementById('picture-feedback').textContent = '';
    document.getElementById('shape-feedback').textContent = '';
}

// --- Confetti Reward ---
function triggerReward() {
    confetti({
        particleCount: 150,
        spread: 70,
        origin: { y: 0.6 },
        colors: ['#ffb199', '#4facfe', '#43e97b', '#ffcc00']
    });
}

// --- Picture Game Logic ---
const pictureQuestions = [
    { image: '<img src="images/apple.jpg" class="game-image" alt="Apple">', answer: 'Apple', options: ['Banana', 'Apple', 'Car', 'Dog'] },
    { image: '<img src="images/dog.jpg" class="game-image" alt="Dog">', answer: 'Dog', options: ['Cat', 'Bird', 'Dog', 'Fish'] },
    { image: '<img src="images/car.jpg" class="game-image" alt="Car">', answer: 'Car', options: ['Train', 'Bus', 'Car', 'Bike'] },
    { image: '<img src="images/balloon.jpg" class="game-image" alt="Balloon">', answer: 'Balloon', options: ['Ball', 'Balloon', 'Kite', 'Sun'] },
    { image: '<img src="images/banana.jpg" class="game-image" alt="Banana">', answer: 'Banana', options: ['Banana', 'Apple', 'Grapes', 'Car'] },
    { image: '<img src="images/cat.jpg" class="game-image" alt="Cat">', answer: 'Cat', options: ['Dog', 'Cat', 'Horse', 'Fish'] },
    { image: '<img src="images/sun.jpg" class="game-image" alt="Sun">', answer: 'Sun', options: ['Moon', 'Sun', 'Cloud', 'Star'] }
];

let currentPicQuestion = 0;

function initPictureGame() {
    currentPicQuestion = 0;
    loadPictureQuestion();
}

function loadPictureQuestion() {
    const q = pictureQuestions[currentPicQuestion];
    updateQuizState('picture', currentPicQuestion + 1);
    
    localGameStats.startTime = Date.now();
    localGameStats.attempts = 0;
    speakInstruction('Question ' + (currentPicQuestion + 1) + '. What is this?');
    document.getElementById('picture-question').textContent = 'What is this?';
    
    document.getElementById('picture-display').innerHTML = q.image;
    
    const optionsContainer = document.getElementById('picture-options');
    optionsContainer.innerHTML = ''; // Clear previous
    document.getElementById('picture-feedback').textContent = '';
    document.getElementById('picture-feedback').className = 'feedback';
    
    // Shuffle options
    const shuffledOptions = [...q.options].sort(() => Math.random() - 0.5);
    
    shuffledOptions.forEach(opt => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = opt;
        btn.onclick = () => checkPictureAnswer(opt, q.answer);
        optionsContainer.appendChild(btn);
    });
}

function checkPictureAnswer(selected, correct) {
    localGameStats.attempts++;
    const feedback = document.getElementById('picture-feedback');
    if (selected === correct) {
        localGameStats.correctAnswers++;
        localGameStats.totalQuestions++;
        localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);
        
        feedback.textContent = 'Great Job! ⭐';
        feedback.className = 'feedback success';
        rewardSound.play().catch(e => {});
        triggerReward();
        
        // Move to next question after delay
        setTimeout(() => {
            currentPicQuestion++;
            if (currentPicQuestion < pictureQuestions.length) {
                loadPictureQuestion();
            } else {
                feedback.textContent = 'You finished all pictures! 🎉';
                setTimeout(() => {
                    endMonitor().then(() => goHome());
                }, 1500);
            }
        }, 2000);
    } else {
        localGameStats.mistakes++;
        feedback.textContent = 'Try Again! 🤔';
        feedback.className = 'feedback error';
        
        // Vibrate if supported (mobile/touch friendly feedback)
        if (navigator.vibrate) navigator.vibrate(200);
    }
}


// --- Shape Game Logic ---
function initShapeGame() {
    localGameStats.startTime = Date.now();
    setupDragAndDrop();
}

function setupDragAndDrop() {
    const draggableContainer = document.querySelector('.draggable-container');
    const dropContainer = document.querySelector('.drop-container');
    const feedback = document.getElementById('shape-feedback');
    const shapeQuestion = document.getElementById('shape-question');
    const shapeTypes = ['square', 'circle', 'triangle'];
    const totalShapes = 7;
    let matchedCount = 0;

    draggableContainer.innerHTML = '';
    dropContainer.innerHTML = '';
    feedback.textContent = '';
    feedback.className = 'feedback';
    shapeQuestion.textContent = 'Match each shape! (0/' + totalShapes + ')';

    for (let i = 0; i < totalShapes; i++) {
        const shapeType = shapeTypes[i % shapeTypes.length];

        const drag = document.createElement('div');
        drag.className = 'shape draggable ' + shapeType;
        drag.draggable = true;
        drag.dataset.shape = shapeType;
        drag.dataset.index = String(i);
        draggableContainer.appendChild(drag);

        const target = document.createElement('div');
        target.className = 'shape outline target-' + shapeType;
        target.dataset.shape = shapeType;
        target.dataset.index = String(i);
        dropContainer.appendChild(target);
    }

    const draggables = document.querySelectorAll('.draggable');
    const outlines = document.querySelectorAll('.outline');

    draggables.forEach(draggable => {
        draggable.addEventListener('dragstart', (e) => {
            e.dataTransfer.setData('text/plain', draggable.dataset.shape);
            draggable.classList.add('dragging');
        });

        draggable.addEventListener('dragend', () => {
            draggable.classList.remove('dragging');
        });
    });

    outlines.forEach(outline => {
        // Prevent multiple listeners if init called multiple times
        // A simple way is to clone and replace, but we'll assume a clean reset for now.
        outline.addEventListener('dragover', (e) => {
            e.preventDefault(); // allow drop
            if (!outline.classList.contains('filled')) {
                outline.classList.add('drag-over');
            }
        });

        outline.addEventListener('dragleave', () => {
            outline.classList.remove('drag-over');
        });

        outline.addEventListener('drop', (e) => {
            e.preventDefault();
            outline.classList.remove('drag-over');
            
            if (outline.classList.contains('filled')) return;

            const shapeType = e.dataTransfer.getData('text/plain');
            const targetType = outline.dataset.shape;

            if (shapeType === targetType) {
                // Success
                outline.classList.add('filled');
                
                // visually hide original draggable
                const original = document.querySelector(`.draggable[data-shape="${shapeType}"]`);
                original.style.visibility = 'hidden';
                
                // visually fill outline (simplified approach)
                if (shapeType === 'triangle') {
                     outline.style.borderBottomColor = '#ffcc00';
                     outline.style.background = 'transparent';
                } else if (shapeType === 'circle') {
                    outline.style.backgroundColor = 'var(--btn-green)';
                    outline.style.borderColor = 'transparent';
                } else {
                    outline.style.backgroundColor = 'var(--btn-blue)';
                    outline.style.borderColor = 'transparent';
                }

                // Show mini reward
                confetti({
                    particleCount: 50,
                    spread: 30,
                    origin: { y: 0.7 }
                });

                matchedCount++;
                updateQuizState('shape', matchedCount);
                rewardSound.play().catch(e => {});
                document.getElementById('shape-feedback').textContent = 'Perfect! ⭐';
                document.getElementById('shape-feedback').className = 'feedback success';
                shapeQuestion.textContent = 'Match each shape! (' + matchedCount + '/' + totalShapes + ')';

                if (matchedCount === totalShapes) {
                     localGameStats.totalResponseTime += (Date.now() - localGameStats.startTime);
                     localGameStats.correctAnswers += totalShapes;
                     localGameStats.totalQuestions += totalShapes;
                     setTimeout(() => {
                         document.getElementById('shape-feedback').textContent = 'All shapes matched! 🎉';
                         triggerReward();
                         setTimeout(() => {
                             endMonitor().then(() => goHome());
                         }, 1500);
                     }, 1000);
                }

            } else {
                // Fail
                localGameStats.mistakes++;
                document.getElementById('shape-feedback').textContent = 'Try a different spot! 🤔';
                document.getElementById('shape-feedback').className = 'feedback error';
                if (navigator.vibrate) navigator.vibrate(200);
            }
        });
    });
}

// --- Color Game Logic ---
const colorQuestions = [
    { target: 'green', instruction: 'Find the Green object', answer: '<img src="images/leaf.jpg" class="mini-game-image" alt="Leaf">', options: ['<img src="images/leaf.jpg" class="mini-game-image" alt="Leaf">', '<img src="images/apple.jpg" class="mini-game-image" alt="Apple">', '<img src="images/sun.jpg" class="mini-game-image" alt="Sun">'] },
    { target: 'red', instruction: 'Find the Red object', answer: '<img src="images/apple.jpg" class="mini-game-image" alt="Apple">', options: ['<img src="images/apple.jpg" class="mini-game-image" alt="Apple">', '<img src="images/water_drop.jpg" class="mini-game-image" alt="Water Drop">', '<img src="images/banana.jpg" class="mini-game-image" alt="Banana">'] },
    { target: 'yellow', instruction: 'Find the Yellow object', answer: '<img src="images/sun.jpg" class="mini-game-image" alt="Sun">', options: ['<img src="images/sun.jpg" class="mini-game-image" alt="Sun">', '<img src="images/grapes.jpg" class="mini-game-image" alt="Grapes">', '<img src="images/leaf.jpg" class="mini-game-image" alt="Leaf">'] },
    { target: 'blue', instruction: 'Find the Blue object', answer: '<img src="images/water_drop.jpg" class="mini-game-image" alt="Water Drop">', options: ['<img src="images/water_drop.jpg" class="mini-game-image" alt="Water Drop">', '<img src="images/orange.jpg" class="mini-game-image" alt="Orange">', '<img src="images/apple.jpg" class="mini-game-image" alt="Apple">'] },
    { target: 'orange', instruction: 'Find the Orange object', answer: '<img src="images/orange.jpg" class="mini-game-image" alt="Orange">', options: ['<img src="images/orange.jpg" class="mini-game-image" alt="Orange">', '<img src="images/leaf.jpg" class="mini-game-image" alt="Leaf">', '<img src="images/water_drop.jpg" class="mini-game-image" alt="Water Drop">'] },
    { target: 'purple', instruction: 'Find the Purple object', answer: '<img src="images/grapes.jpg" class="mini-game-image" alt="Grapes">', options: ['<img src="images/grapes.jpg" class="mini-game-image" alt="Grapes">', '<img src="images/apple.jpg" class="mini-game-image" alt="Apple">', '<img src="images/sun.jpg" class="mini-game-image" alt="Sun">'] }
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
    speakInstruction('Question ' + (currentColQuestion + 1) + '. ' + q.instruction);
    document.getElementById('color-question').textContent = q.instruction;
    
    const optionsContainer = document.getElementById('color-options');
    optionsContainer.innerHTML = '';
    optionsContainer.className = 'options-container options-image-container';
    
    const feedback = document.getElementById('color-feedback');
    feedback.textContent = '';
    feedback.className = 'feedback';
    
    // Shuffle options
    const shuffled = [...q.options].sort(() => Math.random() - 0.5);
    
    shuffled.forEach(opt => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.innerHTML = opt;
        btn.onclick = () => checkColorAnswer(opt, q.answer);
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
const soundQuestions = [
    { animal: 'Cat', emoji: '<img src="images/cat.jpg" class="mini-game-image" alt="Cat">', audioUrl: 'audio/cat.ogg', options: ['<img src="images/dog.jpg" class="mini-game-image" alt="Dog">', '<img src="images/cat.jpg" class="mini-game-image" alt="Cat">', '<img src="images/horse.jpg" class="mini-game-image" alt="Horse">'] },
    { animal: 'Dog', emoji: '<img src="images/dog.jpg" class="mini-game-image" alt="Dog">', audioUrl: 'audio/dog.ogg', options: ['<img src="images/dog.jpg" class="mini-game-image" alt="Dog">', '<img src="images/cat.jpg" class="mini-game-image" alt="Cat">', '<img src="images/cow.jpg" class="mini-game-image" alt="Cow">'] },
    { animal: 'Cow', emoji: '<img src="images/cow.jpg" class="mini-game-image" alt="Cow">', audioUrl: 'audio/cow.ogg', options: ['<img src="images/cow.jpg" class="mini-game-image" alt="Cow">', '<img src="images/horse.jpg" class="mini-game-image" alt="Horse">', '<img src="images/pig.jpg" class="mini-game-image" alt="Pig">'] },
    { animal: 'Horse', emoji: '<img src="images/horse.jpg" class="mini-game-image" alt="Horse">', audioUrl: 'audio/horse.ogg', options: ['<img src="images/cat.jpg" class="mini-game-image" alt="Cat">', '<img src="images/horse.jpg" class="mini-game-image" alt="Horse">', '<img src="images/cow.jpg" class="mini-game-image" alt="Cow">'] },
    { animal: 'Pig', emoji: '<img src="images/pig.jpg" class="mini-game-image" alt="Pig">', audioUrl: 'audio/pig.ogg', options: ['<img src="images/pig.jpg" class="mini-game-image" alt="Pig">', '<img src="images/rooster.jpg" class="mini-game-image" alt="Rooster">', '<img src="images/dog.jpg" class="mini-game-image" alt="Dog">'] },
    { animal: 'Rooster', emoji: '<img src="images/rooster.jpg" class="mini-game-image" alt="Rooster">', audioUrl: 'audio/rooster.ogg', options: ['<img src="images/rooster.jpg" class="mini-game-image" alt="Rooster">', '<img src="images/frog.jpg" class="mini-game-image" alt="Frog">', '<img src="images/cat.jpg" class="mini-game-image" alt="Cat">'] },
    { animal: 'Frog', emoji: '<img src="images/frog.jpg" class="mini-game-image" alt="Frog">', audioUrl: 'audio/frog.ogg', options: ['<img src="images/frog.jpg" class="mini-game-image" alt="Frog">', '<img src="images/cow.jpg" class="mini-game-image" alt="Cow">', '<img src="images/rooster.jpg" class="mini-game-image" alt="Rooster">'] }
];

let currentSoundQuestion = 0;
let currentAudio = null;

function initSoundGame() {
    currentSoundQuestion = 0;
    loadSoundQuestion();
}

function playAnimalFallbackSound(question) {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance("The " + question.animal + " sound");
    utterance.rate = 0.9;
    window.speechSynthesis.speak(utterance);
}

function playCurrentSound() {
    if (currentAudio) {
        currentAudio.pause();
        currentAudio.currentTime = 0;
    }
    const q = soundQuestions[currentSoundQuestion];
    
    document.getElementById('sound-feedback').textContent = 'Listening to the animal sound...';
    document.getElementById('sound-feedback').className = 'feedback';
    
    currentAudio = new Audio(q.audioUrl);
    currentAudio.play().catch(e => {
        playAnimalFallbackSound(q);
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
    document.getElementById('sound-question').textContent = 'Which animal makes this sound?';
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
        btn.innerHTML = opt;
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
    { target: 'Five', instruction: 'How many flowers are there?', image: '<div class="number-image-grid">' + '<img src="images/flower.jpg" class="mini-game-image">'.repeat(5) + '</div>', options: ['Four', 'Five', 'Six'] },
    { target: 'Three', instruction: 'How many apples are there?', image: '<div class="number-image-grid">' + '<img src="images/apple.jpg" class="mini-game-image">'.repeat(3) + '</div>', options: ['Two', 'Three', 'Four'] },
    { target: 'Seven', instruction: 'How many stars are there?', image: '<div class="number-image-grid">' + '<img src="images/star.jpg" class="mini-game-image">'.repeat(7) + '</div>', options: ['Six', 'Seven', 'Eight'] },
    { target: 'Two', instruction: 'How many dogs are there?', image: '<div class="number-image-grid">' + '<img src="images/dog.jpg" class="mini-game-image">'.repeat(2) + '</div>', options: ['One', 'Two', 'Three'] },
    { target: 'Four', instruction: 'How many cars are there?', image: '<div class="number-image-grid">' + '<img src="images/car.jpg" class="mini-game-image">'.repeat(4) + '</div>', options: ['Three', 'Four', 'Five'] },
    { target: 'Six', instruction: 'How many leaves are there?', image: '<div class="number-image-grid">' + '<img src="images/leaf.jpg" class="mini-game-image">'.repeat(6) + '</div>', options: ['Five', 'Six', 'Seven'] }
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
    speakInstruction('Question ' + (currentNumQuestion + 1) + '. ' + q.instruction);
    document.getElementById('number-question').textContent = q.instruction;
    
    const display = document.getElementById('number-display');
    if(display) display.innerHTML = q.image;
    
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

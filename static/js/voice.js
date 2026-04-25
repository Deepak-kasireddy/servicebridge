document.addEventListener('DOMContentLoaded', () => {
    const voiceBtn = document.getElementById('voiceBtn');
    
    if (!voiceBtn) return;

    // Check if browser supports Web Speech API
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (SpeechRecognition) {
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.lang = 'en-US';
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;

        voiceBtn.addEventListener('click', () => {
            if (voiceBtn.classList.contains('listening')) {
                recognition.stop();
            } else {
                recognition.start();
            }
        });

        recognition.onstart = () => {
            voiceBtn.classList.add('listening');
            voiceBtn.setAttribute('title', 'Listening...');
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript.toLowerCase();
            console.log('Voice input: ', transcript);
            
            // Check for keywords
            if (transcript.includes('clean') || transcript.includes('cleaning')) {
                window.location.href = '/services';
                setTimeout(() => highlightService('cleaning'), 500);
            } else if (transcript.includes('cook') || transcript.includes('food')) {
                window.location.href = '/services';
                setTimeout(() => highlightService('cook'), 500);
            } else if (transcript.includes('electrician') || transcript.includes('electric')) {
                window.location.href = '/services';
                setTimeout(() => highlightService('electrician'), 500);
            } else if (transcript.includes('plumb') || transcript.includes('water')) {
                window.location.href = '/services';
                setTimeout(() => highlightService('plumber'), 500);
            } else if (transcript.includes('login') || transcript.includes('sign in')) {
                window.location.href = '/login';
            } else if (transcript.includes('register') || transcript.includes('sign up')) {
                window.location.href = '/register';
            } else if (transcript.includes('home')) {
                window.location.href = '/';
            } else if (transcript.includes('dashboard')) {
                window.location.href = '/dashboard';
            } else {
                alert(`I heard: "${transcript}". Please ask for a service like "plumber", "electrician", "cleaning", or "cook".`);
            }
        };

        recognition.onspeechend = () => {
            recognition.stop();
        };

        recognition.onend = () => {
            voiceBtn.classList.remove('listening');
            voiceBtn.setAttribute('title', 'Voice Search');
        };

        recognition.onerror = (event) => {
            console.error('Speech recognition error: ', event.error);
            voiceBtn.classList.remove('listening');
            voiceBtn.setAttribute('title', 'Voice Search');
            if (event.error !== 'no-speech') {
                alert('Voice recognition error. Please try again.');
            }
        };
    } else {
        voiceBtn.addEventListener('click', () => {
            alert('Your browser does not support Voice Recognition. Please try using Google Chrome.');
        });
    }

    // Function to highlight a service on the services page
    function highlightService(serviceName) {
        if (window.location.pathname === '/services') {
            const cards = document.querySelectorAll('.service-card');
            cards.forEach(card => {
                if (card.dataset.serviceName === serviceName) {
                    card.style.transform = 'scale(1.05)';
                    card.style.boxShadow = '0 0 20px rgba(79, 70, 229, 0.5)';
                    card.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    setTimeout(() => {
                        card.style.transform = '';
                        card.style.boxShadow = '';
                    }, 3000);
                }
            });
        }
    }

    // Check URL parameters for highlighting when coming from voice search
    const urlParams = new URLSearchParams(window.location.search);
    const highlight = urlParams.get('highlight');
    if (highlight) {
        setTimeout(() => highlightService(highlight), 500);
    }
});

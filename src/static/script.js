// Variables globales
let currentPage = 'home-page';
let userData = {};
let testResults = {};
let viralLinkCode = '';

// Initialisation
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Vérifier si on arrive via un lien viral
    const path = window.location.pathname;
    if (path.startsWith('/test/') && path.length > 6) {
        const linkCode = path.substring(6);
        userData.referrer_link = linkCode;
        console.log('Lien viral détecté:', linkCode);
        
        // Vérifier les statistiques du lien viral
        checkViralLinkStats(linkCode);
    }
    
    // Event listeners
    setupEventListeners();
    
    // Démarrer l'animation de scanning
    startScanningAnimation();
}

function setupEventListeners() {
    // Bouton de démarrage du test
    document.getElementById('start-test-btn').addEventListener('click', function() {
        showPage('step1-page');
    });
    
    // Formulaire étape 1
    document.getElementById('personal-info-form').addEventListener('submit', function(e) {
        e.preventDefault();
        handleStep1Submit();
    });
    
    // Boutons de genre
    document.querySelectorAll('.gender-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            selectGender(this.dataset.gender);
        });
    });
    
    // Formulaire étape 2
    document.getElementById('names-form').addEventListener('submit', function(e) {
        e.preventDefault();
        handleStep2Submit();
    });
    
    // Bouton révélation
    document.getElementById('reveal-btn').addEventListener('click', function() {
        showRevealPage();
    });
    
    // Bouton copier lien
    document.getElementById('copy-link-btn').addEventListener('click', function() {
        copyViralLink();
    });
    
    // Boutons de partage
    document.getElementById('share-whatsapp').addEventListener('click', function() {
        shareOnWhatsApp();
    });
    
    document.getElementById('share-facebook').addEventListener('click', function() {
        shareOnFacebook();
    });
    
    document.getElementById('share-twitter').addEventListener('click', function() {
        shareOnTwitter();
    });
    
    // Bouton actualiser stats
    document.getElementById('refresh-stats-btn').addEventListener('click', function() {
        refreshStats();
    });
    
    // Bouton recommencer
    document.getElementById('restart-btn').addEventListener('click', function() {
        restartTest();
    });
}

function startScanningAnimation() {
    const scanningElement = document.getElementById('scanning-animation');
    setInterval(() => {
        scanningElement.style.opacity = scanningElement.style.opacity === '0.5' ? '1' : '0.5';
    }, 1500);
}

function showPage(pageId) {
    // Cacher toutes les pages
    document.querySelectorAll('.page').forEach(page => {
        page.classList.remove('active');
    });
    
    // Afficher la page demandée
    document.getElementById(pageId).classList.add('active');
    currentPage = pageId;
    
    // Scroll vers le haut
    window.scrollTo(0, 0);
}

function selectGender(gender) {
    // Retirer la classe active de tous les boutons
    document.querySelectorAll('.gender-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Ajouter la classe active au bouton sélectionné
    document.querySelector(`[data-gender="${gender}"]`).classList.add('active');
    
    // Mettre à jour le champ caché
    document.getElementById('gender').value = gender;
    
    // Mettre à jour le titre de l'étape 2
    updateStep2Title(gender);
}

function updateStep2Title(gender) {
    const title = document.getElementById('step2-title');
    const subtitle = document.getElementById('step2-subtitle');
    
    if (gender === 'male') {
        subtitle.textContent = 'Saisis 3 prénoms de filles qui t\'attirent :';
    } else {
        subtitle.textContent = 'Saisis 3 prénoms de garçons qui t\'attirent :';
    }
}

function handleStep1Submit() {
    // Récupérer les données du formulaire
    const formData = new FormData(document.getElementById('personal-info-form'));
    
    userData.name = formData.get('name');
    userData.lastname = formData.get('lastname');
    userData.gender = formData.get('gender');
    userData.birthdate = formData.get('birthdate');
    
    // Validation
    if (!userData.name || !userData.lastname || !userData.gender || !userData.birthdate) {
        alert('Veuillez remplir tous les champs');
        return;
    }
    
    console.log('Données étape 1:', userData);
    
    // Passer à l'étape 2
    showPage('step2-page');
}

function handleStep2Submit() {
    // Récupérer les noms
    const name1 = document.getElementById('name1').value.trim();
    const name2 = document.getElementById('name2').value.trim();
    const name3 = document.getElementById('name3').value.trim();
    
    // Validation
    if (!name1 || !name2 || !name3) {
        alert('Veuillez saisir les 3 prénoms');
        return;
    }
    
    userData.target_names = [name1, name2, name3];
    
    console.log('Données complètes:', userData);
    
    // Afficher la page de calcul
    showPage('calculating-page');
    
    // Démarrer l'animation de calcul
    startCalculatingAnimation();
    
    // Soumettre les données après 4 secondes
    setTimeout(() => {
        submitTestData();
    }, 4000);
}

function startCalculatingAnimation() {
    const steps = document.querySelectorAll('.calculating-steps .step');
    let currentStep = 0;
    
    const interval = setInterval(() => {
        if (currentStep < steps.length) {
            steps[currentStep].classList.remove('active');
            steps[currentStep].innerHTML = steps[currentStep].innerHTML.replace('⏳', '✓');
            currentStep++;
            
            if (currentStep < steps.length) {
                steps[currentStep].classList.add('active');
            }
        } else {
            clearInterval(interval);
        }
    }, 1000);
}

async function submitTestData() {
    try {
        const response = await fetch('/api/submit-test', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(userData)
        });
        
        if (!response.ok) {
            throw new Error('Erreur lors de la soumission');
        }
        
        const result = await response.json();
        console.log('Résultat du test:', result);
        
        testResults = result.results;
        viralLinkCode = result.viral_link;
        
        // Afficher les résultats
        displayResults();
        showPage('results-page');
        
    } catch (error) {
        console.error('Erreur:', error);
        alert('Une erreur est survenue. Veuillez réessayer.');
    }
}

function displayResults() {
    const resultsGrid = document.getElementById('results-grid');
    const targetNames = userData.target_names;
    const percentages = [
        testResults.percentage_1,
        testResults.percentage_2,
        testResults.percentage_3
    ];
    
    resultsGrid.innerHTML = '';
    
    for (let i = 0; i < 3; i++) {
        const resultItem = document.createElement('div');
        resultItem.className = 'result-item';
        resultItem.style.animationDelay = `${i * 0.2}s`;
        
        const message = getResultMessage(percentages[i]);
        
        resultItem.innerHTML = `
            <div class="result-percentage">${percentages[i]}%</div>
            <div class="result-name">avec ${targetNames[i]}</div>
            <div class="result-message">${message}</div>
        `;
        
        resultsGrid.appendChild(resultItem);
    }
}

function getResultMessage(percentage) {
    if (percentage >= 80) {
        return "💘 Votre destin est scellé !";
    } else if (percentage >= 60) {
        return "❤️ Une belle histoire vous attend !";
    } else if (percentage >= 40) {
        return "💕 Il y a du potentiel !";
    } else if (percentage >= 20) {
        return "😊 Peut-être en amitié ?";
    } else {
        return "😅 C'était juste un fantasme.";
    }
}

function showRevealPage() {
    showPage('reveal-page');
    
    // Préparer le lien viral
    const viralLink = `${window.location.origin}/test/${viralLinkCode}`;
    document.getElementById('viral-link').value = viralLink;
    
    // Charger les statistiques après un délai
    setTimeout(() => {
        loadStats();
    }, 2000);
}

function copyViralLink() {
    const linkInput = document.getElementById('viral-link');
    linkInput.select();
    linkInput.setSelectionRange(0, 99999); // Pour mobile
    
    try {
        document.execCommand('copy');
        
        // Feedback visuel
        const button = document.getElementById('copy-link-btn');
        const originalText = button.textContent;
        button.textContent = 'Copié !';
        button.style.background = '#4CAF50';
        
        setTimeout(() => {
            button.textContent = originalText;
            button.style.background = '';
        }, 2000);
        
    } catch (err) {
        console.error('Erreur lors de la copie:', err);
        alert('Impossible de copier automatiquement. Veuillez copier manuellement.');
    }
}

function shareOnWhatsApp() {
    const link = document.getElementById('viral-link').value;
    const message = `🔥 J'ai fait le test LoveScanner et les résultats sont DINGUES ! 😱 Fais-le aussi pour voir si tu penses à moi 😏 ${link}`;
    const whatsappUrl = `https://wa.me/?text=${encodeURIComponent(message)}`;
    window.open(whatsappUrl, '_blank');
}

function shareOnFacebook() {
    const link = document.getElementById('viral-link').value;
    const facebookUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(link)}`;
    window.open(facebookUrl, '_blank');
}

function shareOnTwitter() {
    const link = document.getElementById('viral-link').value;
    const message = `J'ai fait le test LoveScanner et c'est fou ! 😱 Fais-le aussi 👇`;
    const twitterUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(message)}&url=${encodeURIComponent(link)}`;
    window.open(twitterUrl, '_blank');
}

async function loadStats() {
    try {
        const response = await fetch(`/api/stats/${viralLinkCode}`);
        
        if (!response.ok) {
            throw new Error('Erreur lors du chargement des stats');
        }
        
        const stats = await response.json();
        console.log('Statistiques:', stats);
        
        // Afficher les statistiques
        document.getElementById('total-clicks').textContent = stats.clicks;
        document.getElementById('mentions-count').textContent = stats.mentions_in_top3;
        
        // Afficher la section des stats
        document.getElementById('stats-section').style.display = 'block';
        
    } catch (error) {
        console.error('Erreur lors du chargement des stats:', error);
    }
}

function refreshStats() {
    loadStats();
    
    // Feedback visuel
    const button = document.getElementById('refresh-stats-btn');
    const originalText = button.textContent;
    button.textContent = '🔄 Actualisation...';
    button.disabled = true;
    
    setTimeout(() => {
        button.textContent = originalText;
        button.disabled = false;
    }, 1000);
}

function restartTest() {
    // Réinitialiser les données
    userData = {};
    testResults = {};
    viralLinkCode = '';
    
    // Réinitialiser les formulaires
    document.getElementById('personal-info-form').reset();
    document.getElementById('names-form').reset();
    
    // Retirer les classes actives des boutons de genre
    document.querySelectorAll('.gender-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Cacher la section des stats
    document.getElementById('stats-section').style.display = 'none';
    
    // Retourner à la page d'accueil
    showPage('home-page');
}

// Gestion des erreurs globales
window.addEventListener('error', function(e) {
    console.error('Erreur JavaScript:', e.error);
});

// Gestion du retour en arrière du navigateur
window.addEventListener('popstate', function(e) {
    // Empêcher le retour en arrière pendant le test
    if (currentPage !== 'home-page') {
        history.pushState(null, null, window.location.href);
    }
});

// Empêcher le retour en arrière initial
history.pushState(null, null, window.location.href);

// Fonctions utilitaires
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR');
}

function generateRandomPercentage(min = 5, max = 98) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
}

// Animation au scroll (pour les témoignages)
function observeElements() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
            }
        });
    });
    
    document.querySelectorAll('.testimonial').forEach(el => {
        observer.observe(el);
    });
}

// Initialiser l'observation au chargement
document.addEventListener('DOMContentLoaded', observeElements);


// Fonction pour vérifier les statistiques d'un lien viral
async function checkViralLinkStats(linkCode) {
    try {
        const response = await fetch(`/api/check-viral-link/${linkCode}`);
        const data = await response.json();
        
        if (data.exists && data.total_participants > 0) {
            // Afficher un bouton pour voir les statistiques
            showStatsButton(linkCode, data);
        }
    } catch (error) {
        console.error('Erreur lors de la vérification du lien viral:', error);
    }
}

// Fonction pour afficher le bouton des statistiques
function showStatsButton(linkCode, statsData) {
    // Créer un bouton flottant pour voir les statistiques
    const statsButton = document.createElement('div');
    statsButton.className = 'stats-button-container';
    statsButton.innerHTML = `
        <div class="stats-notification">
            <div class="stats-icon">📊</div>
            <div class="stats-text">
                <strong>${statsData.total_participants}</strong> personnes ont utilisé ton lien !
                <br><small>Clique pour voir les détails</small>
            </div>
        </div>
    `;
    
    statsButton.addEventListener('click', () => {
        showViralLinkStats(linkCode);
    });
    
    // Ajouter le bouton à la page
    document.body.appendChild(statsButton);
    
    // Animation d'apparition
    setTimeout(() => {
        statsButton.classList.add('show');
    }, 2000);
}

// Fonction pour afficher les statistiques complètes
async function showViralLinkStats(linkCode) {
    try {
        const response = await fetch(`/api/check-viral-link/${linkCode}`);
        const data = await response.json();
        
        if (!data.exists) {
            alert('Lien viral non trouvé');
            return;
        }
        
        // Créer la page des statistiques
        const statsPage = document.createElement('div');
        statsPage.className = 'stats-page-overlay';
        statsPage.innerHTML = `
            <div class="stats-page-content">
                <div class="stats-header">
                    <h2>📊 Statistiques de ton lien</h2>
                    <button class="close-stats-btn">✕</button>
                </div>
                
                <div class="stats-summary">
                    <div class="stat-card">
                        <div class="stat-number">${data.total_clicks}</div>
                        <div class="stat-label">Clics totaux</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">${data.total_participants}</div>
                        <div class="stat-label">Participants</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">${data.mentions_in_top3}</div>
                        <div class="stat-label">T'ont mis dans leur top 3 💕</div>
                    </div>
                </div>
                
                <div class="participants-section">
                    <h3>🎯 Participants récents</h3>
                    <div class="participants-list">
                        ${data.recent_participants.map(participant => `
                            <div class="participant-item ${participant.mentioned_creator ? 'mentioned-you' : ''}">
                                <div class="participant-header">
                                    <div class="participant-info">
                                        <span class="participant-name">${participant.name}</span>
                                        <span class="participant-gender">${participant.gender === 'male' ? '👨' : '👩'}</span>
                                        ${participant.mentioned_creator ? '<span class="heart-icon">💕</span>' : ''}
                                    </div>
                                    <div class="participant-date">${participant.created_at}</div>
                                </div>
                                ${participant.chosen_names && participant.chosen_names.length > 0 ? `
                                    <div class="participant-choices">
                                        <div class="choices-label">💭 A choisi :</div>
                                        <div class="choices-list">
                                            ${participant.chosen_names.map(choice => `
                                                <div class="choice-item">
                                                    <span class="choice-name">${choice.name}</span>
                                                    <span class="choice-percentage">${choice.percentage}%</span>
                                                </div>
                                            `).join('')}
                                        </div>
                                    </div>
                                ` : ''}
                            </div>
                        `).join('')}
                    </div>
                </div>
                
                <div class="stats-footer">
                    <p>🔗 Partage encore plus ton lien pour avoir plus de statistiques !</p>
                </div>
            </div>
        `;
        
        // Ajouter la page à l'écran
        document.body.appendChild(statsPage);
        
        // Animation d'apparition
        setTimeout(() => {
            statsPage.classList.add('show');
        }, 100);
        
        // Gérer la fermeture
        statsPage.querySelector('.close-stats-btn').addEventListener('click', () => {
            statsPage.classList.remove('show');
            setTimeout(() => {
                document.body.removeChild(statsPage);
            }, 300);
        });
        
        // Fermer en cliquant à l'extérieur
        statsPage.addEventListener('click', (e) => {
            if (e.target === statsPage) {
                statsPage.querySelector('.close-stats-btn').click();
            }
        });
        
    } catch (error) {
        console.error('Erreur lors de la récupération des statistiques:', error);
        alert('Erreur lors du chargement des statistiques');
    }
}


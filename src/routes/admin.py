from flask import Blueprint, render_template_string, request, jsonify
from src.models.user import User, TestResult, ViralLink, db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
def admin_dashboard():
    """Interface admin simple"""
    admin_html = """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>LoveScanner™ - Admin</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
                background: linear-gradient(135deg, #FFB6C1, #191970);
                min-height: 100vh;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            h1 {
                color: #191970;
                text-align: center;
                margin-bottom: 30px;
            }
            .stats {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }
            .stat-card {
                background: linear-gradient(135deg, #FFB6C1, #FFC0CB);
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                color: #191970;
            }
            .stat-number {
                font-size: 2em;
                font-weight: bold;
                margin-bottom: 5px;
            }
            .controls {
                margin-bottom: 20px;
                text-align: center;
            }
            button {
                background: #191970;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 25px;
                cursor: pointer;
                margin: 0 10px;
                font-size: 16px;
                transition: all 0.3s ease;
            }
            button:hover {
                background: #FFB6C1;
                color: #191970;
                transform: translateY(-2px);
            }
            #password-modal {
                display: none;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                z-index: 1000;
            }
            .modal-content {
                position: absolute;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                background: white;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
            }
            input {
                padding: 10px;
                border: 2px solid #FFB6C1;
                border-radius: 5px;
                margin: 10px;
                font-size: 16px;
            }
            .users-table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }
            .users-table th, .users-table td {
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }
            .users-table th {
                background: #FFB6C1;
                color: #191970;
            }
            .users-table tr:nth-child(even) {
                background: #f9f9f9;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔧 LoveScanner™ Admin Dashboard</h1>
            
            <div class="stats" id="stats">
                <div class="stat-card">
                    <div class="stat-number" id="total-users">-</div>
                    <div>Utilisateurs totaux</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number" id="total-tests">-</div>
                    <div>Tests effectués</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number" id="total-links">-</div>
                    <div>Liens viraux créés</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number" id="total-clicks">-</div>
                    <div>Clics totaux</div>
                </div>
            </div>
            
            <div class="controls">
                <button onclick="loadUsers()">📊 Charger les données</button>
                <button onclick="exportCSV()">📥 Exporter CSV</button>
                <button onclick="refreshStats()">🔄 Actualiser</button>
            </div>
            
            <div id="users-container"></div>
        </div>
        
        <div id="password-modal">
            <div class="modal-content">
                <h3>Mot de passe admin requis</h3>
                <input type="password" id="admin-password" placeholder="Mot de passe">
                <br>
                <button onclick="authenticate()">Se connecter</button>
                <button onclick="closeModal()">Annuler</button>
            </div>
        </div>
        
        <script>
            let authToken = null;
            
            function showPasswordModal() {
                document.getElementById('password-modal').style.display = 'block';
            }
            
            function closeModal() {
                document.getElementById('password-modal').style.display = 'none';
            }
            
            function authenticate() {
                const password = document.getElementById('admin-password').value;
                if (password === 'dazbot123') {
                    authToken = 'Bearer dazbot123';
                    closeModal();
                    loadUsers();
                    refreshStats();
                } else {
                    alert('Mot de passe incorrect');
                }
            }
            
            function requireAuth(callback) {
                if (!authToken) {
                    showPasswordModal();
                    return false;
                }
                callback();
                return true;
            }
            
            function loadUsers() {
                requireAuth(() => {
                    fetch('/api/admin/users', {
                        headers: { 'Authorization': authToken }
                    })
                    .then(response => response.json())
                    .then(users => {
                        displayUsers(users);
                    })
                    .catch(error => {
                        console.error('Erreur:', error);
                        alert('Erreur lors du chargement des données');
                    });
                });
            }
            
            function displayUsers(users) {
                const container = document.getElementById('users-container');
                let html = '<table class="users-table"><thead><tr>';
                html += '<th>ID</th><th>Nom</th><th>Sexe</th><th>Date</th><th>Noms saisis</th><th>Pourcentages</th><th>Lien référent</th>';
                html += '</tr></thead><tbody>';
                
                users.forEach(user => {
                    html += '<tr>';
                    html += `<td>${user.id}</td>`;
                    html += `<td>${user.name} ${user.lastname}</td>`;
                    html += `<td>${user.gender}</td>`;
                    html += `<td>${new Date(user.created_at).toLocaleDateString()}</td>`;
                    
                    if (user.test_result) {
                        html += `<td>${user.test_result.target_name_1}, ${user.test_result.target_name_2}, ${user.test_result.target_name_3}</td>`;
                        html += `<td>${user.test_result.percentage_1}%, ${user.test_result.percentage_2}%, ${user.test_result.percentage_3}%</td>`;
                    } else {
                        html += '<td>-</td><td>-</td>';
                    }
                    
                    html += `<td>${user.referrer_link || '-'}</td>`;
                    html += '</tr>';
                });
                
                html += '</tbody></table>';
                container.innerHTML = html;
            }
            
            function exportCSV() {
                requireAuth(() => {
                    window.open('/api/admin/export', '_blank');
                });
            }
            
            function refreshStats() {
                requireAuth(() => {
                    fetch('/api/admin/users', {
                        headers: { 'Authorization': authToken }
                    })
                    .then(response => response.json())
                    .then(users => {
                        document.getElementById('total-users').textContent = users.length;
                        document.getElementById('total-tests').textContent = users.filter(u => u.test_result).length;
                        // Ces stats nécessiteraient des endpoints supplémentaires
                        document.getElementById('total-links').textContent = '?';
                        document.getElementById('total-clicks').textContent = '?';
                    });
                });
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(admin_html)


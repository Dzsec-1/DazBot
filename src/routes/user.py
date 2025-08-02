from flask import Blueprint, jsonify, request, render_template_string
from src.models.user import User, TestResult, ViralLink, LinkClick, db
import random
import csv
import io
from datetime import datetime

user_bp = Blueprint('user', __name__)

# Route pour soumettre un test
@user_bp.route('/submit-test', methods=['POST'])
def submit_test():
    try:
        data = request.json
        print(f"Données reçues: {data}")  # Debug
        
        # Créer l'utilisateur
        user = User(
            name=data['name'],
            lastname=data['lastname'],
            gender=data['gender'],
            birthdate=data['birthdate'],
            referrer_link=data.get('referrer_link')
        )
        db.session.add(user)
        db.session.flush()  # Pour obtenir l'ID
        
        # Générer des pourcentages "aléatoires" mais cohérents
        percentages = generate_love_percentages()
        
        # Créer le résultat du test
        test_result = TestResult(
            user_id=user.id,
            target_name_1=data['target_names'][0],
            target_name_2=data['target_names'][1],
            target_name_3=data['target_names'][2],
            percentage_1=percentages[0],
            percentage_2=percentages[1],
            percentage_3=percentages[2]
        )
        db.session.add(test_result)
        
        # Créer un lien viral pour cet utilisateur
        viral_link = ViralLink(
            creator_user_id=user.id,
            unique_code=ViralLink.generate_unique_code()
        )
        db.session.add(viral_link)
        
        # Si l'utilisateur vient d'un lien viral, incrémenter les clics
        if data.get('referrer_link'):
            referrer_link = ViralLink.query.filter_by(unique_code=data['referrer_link']).first()
            if referrer_link:
                referrer_link.clicks += 1
                # Enregistrer le clic
                link_click = LinkClick(
                    viral_link_id=referrer_link.id,
                    visitor_user_id=user.id
                )
                db.session.add(link_click)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'user_id': user.id,
            'results': test_result.to_dict(),
            'viral_link': viral_link.unique_code
        }), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Erreur dans submit_test: {str(e)}")  # Debug
        import traceback
        traceback.print_exc()  # Debug
        return jsonify({'error': str(e)}), 400

# Route pour obtenir les statistiques d'un lien viral
@user_bp.route('/stats/<link_code>', methods=['GET'])
def get_link_stats(link_code):
    viral_link = ViralLink.query.filter_by(unique_code=link_code).first_or_404()
    
    # Compter les personnes qui ont mis le créateur dans leur top 3
    creator = User.query.get(viral_link.creator_user_id)
    creator_name = creator.name
    
    # Chercher dans tous les résultats de test où le nom du créateur apparaît
    mentions = TestResult.query.filter(
        (TestResult.target_name_1.ilike(f'%{creator_name}%')) |
        (TestResult.target_name_2.ilike(f'%{creator_name}%')) |
        (TestResult.target_name_3.ilike(f'%{creator_name}%'))
    ).count()
    
    return jsonify({
        'clicks': viral_link.clicks,
        'mentions_in_top3': mentions,
        'creator_name': creator_name
    })

# Route admin - liste des utilisateurs
@user_bp.route('/admin/users', methods=['GET'])
def admin_get_users():
    # Simple protection par mot de passe
    auth_header = request.headers.get('Authorization')
    if not auth_header or auth_header != 'Bearer dazbot123':
        return jsonify({'error': 'Unauthorized'}), 401
    
    users = User.query.order_by(User.created_at.desc()).all()
    users_data = []
    
    for user in users:
        user_data = user.to_dict()
        # Ajouter les résultats du test
        test_result = TestResult.query.filter_by(user_id=user.id).first()
        if test_result:
            user_data['test_result'] = test_result.to_dict()
        users_data.append(user_data)
    
    return jsonify(users_data)

# Route admin - export CSV
@user_bp.route('/admin/export', methods=['GET'])
def admin_export_csv():
    # Simple protection par mot de passe
    auth_header = request.headers.get('Authorization')
    if not auth_header or auth_header != 'Bearer dazbot123':
        return jsonify({'error': 'Unauthorized'}), 401
    
    users = User.query.order_by(User.created_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # En-têtes
    writer.writerow([
        'ID', 'Prénom', 'Nom', 'Sexe', 'Date de naissance', 
        'Date création', 'Lien référent', 'Nom 1', 'Nom 2', 'Nom 3',
        'Pourcentage 1', 'Pourcentage 2', 'Pourcentage 3'
    ])
    
    # Données
    for user in users:
        test_result = TestResult.query.filter_by(user_id=user.id).first()
        writer.writerow([
            user.id, user.name, user.lastname, user.gender, user.birthdate,
            user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else '',
            user.referrer_link or '',
            test_result.target_name_1 if test_result else '',
            test_result.target_name_2 if test_result else '',
            test_result.target_name_3 if test_result else '',
            test_result.percentage_1 if test_result else '',
            test_result.percentage_2 if test_result else '',
            test_result.percentage_3 if test_result else ''
        ])
    
    output.seek(0)
    return output.getvalue(), 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': 'attachment; filename=lovescanner_export.csv'
    }

def generate_love_percentages():
    """Génère des pourcentages de compatibilité amoureuse 'réalistes'"""
    # Assurer qu'il y a toujours un score élevé, un moyen et un faible
    high = random.randint(75, 98)
    medium = random.randint(35, 74)
    low = random.randint(5, 34)
    
    percentages = [high, medium, low]
    random.shuffle(percentages)  # Mélanger l'ordre
    
    return percentages


# Route pour vérifier les informations d'un lien viral
@user_bp.route('/check-viral-link/<link_code>', methods=['GET'])
def check_viral_link(link_code):
    """
    Vérifie les informations d'un lien viral et retourne les statistiques
    si c'est le créateur qui accède au lien
    """
    try:
        # Vérifier si le lien viral existe
        viral_link = ViralLink.query.filter_by(unique_code=link_code).first()
        if not viral_link:
            return jsonify({'exists': False}), 404
        
        # Incrémenter le compteur de clics
        viral_link.clicks += 1
        db.session.commit()
        
        # Récupérer les informations du créateur
        creator = User.query.get(viral_link.creator_user_id)
        if not creator:
            return jsonify({'exists': False}), 404
        
        # Compter les personnes qui ont utilisé ce lien
        users_from_link = User.query.filter_by(referrer_link=link_code).count()
        
        # Compter les personnes qui ont mis le créateur dans leur top 3
        creator_name = creator.name
        mentions = TestResult.query.filter(
            (TestResult.target_name_1.ilike(f'%{creator_name}%')) |
            (TestResult.target_name_2.ilike(f'%{creator_name}%')) |
            (TestResult.target_name_3.ilike(f'%{creator_name}%'))
        ).count()
        
        # Récupérer la liste des participants récents
        recent_participants = User.query.filter_by(referrer_link=link_code)\
                                       .order_by(User.created_at.desc())\
                                       .limit(10)\
                                       .all()
        
        participants_list = []
        for participant in recent_participants:
            test_result = TestResult.query.filter_by(user_id=participant.id).first()
            participant_data = {
                'name': participant.name,
                'gender': participant.gender,
                'created_at': participant.created_at.strftime('%d/%m/%Y %H:%M') if participant.created_at else '',
                'mentioned_creator': False,
                'chosen_names': [],
                'percentages': []
            }
            
            # Ajouter les noms choisis et les pourcentages
            if test_result:
                target_names = [test_result.target_name_1, test_result.target_name_2, test_result.target_name_3]
                percentages = [test_result.percentage_1, test_result.percentage_2, test_result.percentage_3]
                
                # Filtrer les noms non vides
                for i, name in enumerate(target_names):
                    if name and name.strip():
                        participant_data['chosen_names'].append({
                            'name': name.strip(),
                            'percentage': percentages[i] if i < len(percentages) else 0
                        })
                        
                        # Vérifier si ce participant a mentionné le créateur
                        if creator_name.lower() in name.lower():
                            participant_data['mentioned_creator'] = True
            
            participants_list.append(participant_data)
        
        return jsonify({
            'exists': True,
            'creator_name': creator_name,
            'total_clicks': viral_link.clicks,
            'total_participants': users_from_link,
            'mentions_in_top3': mentions,
            'recent_participants': participants_list
        })
        
    except Exception as e:
        print(f"Erreur dans check_viral_link: {str(e)}")
        return jsonify({'error': str(e)}), 500


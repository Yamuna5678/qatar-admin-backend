from flask import Blueprint, request, jsonify
from models import db, Admin
from werkzeug.security import generate_password_hash

main = Blueprint('main', __name__)

@main.route('/')
def home():
    return "Backend running"

@main.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()

    name = data.get('full_name')
    email = data.get('email')
    password = data.get('password')
    confirm = data.get('confirm_password')

    if not name or not email or not password or not confirm:
        return jsonify({"error": "All fields required"}), 400

    if password != confirm:
        return jsonify({"error": "Passwords do not match"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if Admin.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 400

    hashed = generate_password_hash(password)

    user = Admin(full_name=name, email=email, password_hash=hashed)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Signup successful"}), 201

from flask_login import login_user
from werkzeug.security import check_password_hash

@main.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')
    remember = data.get('remember', False)

    user = Admin.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    login_user(user, remember=remember)

    return jsonify({"message": "Login successful"}), 200

from flask_login import login_required, current_user
from models import Opportunity

@main.route('/opportunities', methods=['POST'])
@login_required
def add_opportunity():
    data = request.get_json()

    # required fields
    required_fields = ['name', 'duration', 'start_date', 'description', 'skills', 'category', 'future_opportunities']

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    # category validation
    valid_categories = ["Technology", "Business", "Design", "Marketing", "Data Science", "Other"]
    if data['category'] not in valid_categories:
        return jsonify({"error": "Invalid category"}), 400

    op = Opportunity(
        name=data['name'],
        duration=data['duration'],
        start_date=data['start_date'],
        description=data['description'],
        skills=data['skills'],
        category=data['category'],
        future_opportunities=data['future_opportunities'],
        max_applicants=data.get('max_applicants'),
        admin_id=current_user.id
    )

    db.session.add(op)
    db.session.commit()

    return jsonify({"message": "Opportunity created"}), 201
@main.route('/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    ops = Opportunity.query.filter_by(admin_id=current_user.id).all()

    result = []
    for op in ops:
        result.append({
            "id": op.id,
            "name": op.name,
            "category": op.category,
            "duration": op.duration,
            "start_date": op.start_date,
            "description": op.description
        })

    return jsonify(result)

@main.route('/opportunities/<int:id>', methods=['GET'])
@login_required
def get_single_opportunity(id):
    op = Opportunity.query.get(id)

    if not op or op.admin_id != current_user.id:
        return jsonify({"error": "Not found"}), 404

    return jsonify({
        "id": op.id,
        "name": op.name,
        "duration": op.duration,
        "start_date": op.start_date,
        "description": op.description,
        "skills": op.skills,
        "category": op.category,
        "future_opportunities": op.future_opportunities,
        "max_applicants": op.max_applicants
    })
    @main.route('/opportunities/<int:id>', methods=['PUT'])
@login_required
def edit_opportunity(id):
    op = Opportunity.query.get(id)

    if not op or op.admin_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()

    op.name = data.get('name', op.name)
    op.duration = data.get('duration', op.duration)
    op.start_date = data.get('start_date', op.start_date)
    op.description = data.get('description', op.description)
    op.skills = data.get('skills', op.skills)
    op.category = data.get('category', op.category)
    op.future_opportunities = data.get('future_opportunities', op.future_opportunities)
    op.max_applicants = data.get('max_applicants', op.max_applicants)

    db.session.commit()

    return jsonify({"message": "Updated successfully"})
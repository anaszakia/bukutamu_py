from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename
import base64

from config import Config
from database import Database
from models import Guest, Visit
from face_service import FaceRecognitionService

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize services
db = Database()
face_service = FaceRecognitionService()

# Create upload folders
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(Config.FACE_ENCODINGS_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """API home endpoint"""
    return jsonify({
        'message': 'Buku Tamu API with Face Recognition',
        'version': '1.0',
        'endpoints': {
            'POST /api/recognize': 'Recognize guest from face image',
            'POST /api/guest/register': 'Register new guest',
            'GET /api/guests': 'Get all guests',
            'GET /api/guest/<id>': 'Get guest by ID',
            'PUT /api/guest/<id>': 'Update guest information',
            'DELETE /api/guest/<id>': 'Delete guest',
            'GET /api/visits': 'Get all visits',
            'GET /api/visits/guest/<id>': 'Get visits by guest ID',
            'POST /api/visit': 'Record a visit'
        }
    })


@app.route('/api/recognize', methods=['POST'])
def recognize_face():
    """
    Recognize a guest from face image
    If recognized: return guest data and record visit
    If not recognized: return indication to register
    """
    try:
        print("\n=== RECOGNIZE REQUEST ===")
        # Check if image is provided
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Use PNG, JPG, or JPEG'}), 400
        
        # Read image data
        image_data = file.read()
        print(f"Image size: {len(image_data)} bytes")
        
        # Encode face
        face_encoding, error = face_service.encode_face(image_data)
        
        if error:
            print(f"Encoding error: {error}")
            return jsonify({'error': error}), 400
        
        print(f"Face encoded successfully, length: {len(face_encoding)}")
        
        # Try to find matching guest
        guest_id, guest_data, confidence = face_service.find_matching_guest(face_encoding)
        
        print(f"Match result - Guest ID: {guest_id}, Confidence: {confidence}")
        
        if guest_id:
            # Guest found! Get full guest details
            guest_model = Guest()
            guest_info = guest_model.get_by_id(guest_id)
            
            # Record visit
            visit_model = Visit()
            visit_id = visit_model.create(guest_id)
            
            return jsonify({
                'recognized': True,
                'guest': {
                    'id': guest_info['id'],
                    'name': guest_info['name'],
                    'email': guest_info['email'],
                    'phone': guest_info['phone'],
                    'address': guest_info['address'],
                    'photo_path': guest_info['photo_path'],
                    'created_at': guest_info['created_at'].isoformat() if guest_info['created_at'] else None
                },
                'confidence': round(confidence, 2),
                'visit_id': visit_id,
                'message': f'Selamat datang kembali, {guest_info["name"]}!'
            }), 200
        else:
            # Guest not found - new visitor
            return jsonify({
                'recognized': False,
                'message': 'Wajah tidak dikenali. Silakan daftar sebagai tamu baru.',
                'face_encoding': face_encoding  # Send encoding for registration
            }), 200
            
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/api/guest/register', methods=['POST'])
def register_guest():
    """
    Register a new guest with face encoding
    Required: name, image
    Optional: email, phone, address, face_encoding
    """
    try:
        print("\n=== REGISTER REQUEST ===")
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email', '')
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')
        
        print(f"Registering guest: {name}")
        
        # Validate required fields
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        # Get face encoding (either from form or process image)
        face_encoding_str = request.form.get('face_encoding')
        
        if face_encoding_str:
            # Use provided encoding
            face_encoding = json.loads(face_encoding_str)
            print(f"Using provided encoding, length: {len(face_encoding)}")
        elif 'image' in request.files:
            # Process image
            file = request.files['image']
            
            if file.filename == '' or not allowed_file(file.filename):
                return jsonify({'error': 'Invalid image file'}), 400
            
            # Read image data (don't save yet, process first)
            image_data = file.read()
            print(f"Image size: {len(image_data)} bytes")
            
            # Encode face
            face_encoding, error = face_service.encode_face(image_data)
            
            if error:
                print(f"Encoding error: {error}")
                return jsonify({'error': error}), 400
            
            print(f"Face encoded successfully, length: {len(face_encoding)}")
        else:
            return jsonify({'error': 'Either image or face_encoding is required'}), 400
        
        # Save photo if provided
        photo_path = None
        if 'image' in request.files and face_encoding:
            file = request.files['image']
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
            file.save(filepath)
            photo_path = filepath
        
        # Create guest
        guest_model = Guest()
        guest_id = guest_model.create(
            name=name,
            email=email,
            phone=phone,
            address=address,
            face_encoding=json.dumps(face_encoding),
            photo_path=photo_path
        )
        
        # Record first visit
        visit_model = Visit()
        visit_id = visit_model.create(guest_id, "First visit - registration")
        
        return jsonify({
            'success': True,
            'message': 'Guest registered successfully',
            'guest_id': guest_id,
            'visit_id': visit_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500


@app.route('/api/guests', methods=['GET'])
def get_all_guests():
    """Get all guests"""
    try:
        guest_model = Guest()
        guests = guest_model.get_all()
        
        # Format response
        formatted_guests = []
        for guest in guests:
            formatted_guests.append({
                'id': guest['id'],
                'name': guest['name'],
                'email': guest['email'],
                'phone': guest['phone'],
                'address': guest['address'],
                'photo_path': guest['photo_path'],
                'created_at': guest['created_at'].isoformat() if guest['created_at'] else None,
                'updated_at': guest['updated_at'].isoformat() if guest['updated_at'] else None
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_guests),
            'guests': formatted_guests
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch guests: {str(e)}'}), 500


@app.route('/api/guest/<int:guest_id>', methods=['GET'])
def get_guest(guest_id):
    """Get guest by ID"""
    try:
        guest_model = Guest()
        guest = guest_model.get_by_id(guest_id)
        
        if not guest:
            return jsonify({'error': 'Guest not found'}), 404
        
        return jsonify({
            'success': True,
            'guest': {
                'id': guest['id'],
                'name': guest['name'],
                'email': guest['email'],
                'phone': guest['phone'],
                'address': guest['address'],
                'photo_path': guest['photo_path'],
                'created_at': guest['created_at'].isoformat() if guest['created_at'] else None,
                'updated_at': guest['updated_at'].isoformat() if guest['updated_at'] else None
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch guest: {str(e)}'}), 500


@app.route('/api/guest/<int:guest_id>', methods=['PUT'])
def update_guest(guest_id):
    """Update guest information"""
    try:
        data = request.get_json()
        
        guest_model = Guest()
        success = guest_model.update(
            guest_id,
            name=data.get('name'),
            email=data.get('email'),
            phone=data.get('phone'),
            address=data.get('address')
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Guest updated successfully'
            }), 200
        else:
            return jsonify({'error': 'No fields to update'}), 400
            
    except Exception as e:
        return jsonify({'error': f'Failed to update guest: {str(e)}'}), 500


@app.route('/api/guest/<int:guest_id>', methods=['DELETE'])
def delete_guest(guest_id):
    """Delete a guest"""
    try:
        guest_model = Guest()
        guest_model.delete(guest_id)
        
        return jsonify({
            'success': True,
            'message': 'Guest deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to delete guest: {str(e)}'}), 500


@app.route('/api/visits', methods=['GET'])
def get_all_visits():
    """Get all visits"""
    try:
        limit = request.args.get('limit', 100, type=int)
        
        visit_model = Visit()
        visits = visit_model.get_all(limit)
        
        # Format response
        formatted_visits = []
        for visit in visits:
            formatted_visits.append({
                'id': visit['id'],
                'guest_id': visit['guest_id'],
                'guest_name': visit['guest_name'],
                'guest_email': visit['email'],
                'guest_phone': visit['phone'],
                'visit_date': visit['visit_date'].isoformat() if visit['visit_date'] else None,
                'notes': visit['notes']
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_visits),
            'visits': formatted_visits
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch visits: {str(e)}'}), 500


@app.route('/api/visits/guest/<int:guest_id>', methods=['GET'])
def get_visits_by_guest(guest_id):
    """Get all visits for a specific guest"""
    try:
        visit_model = Visit()
        visits = visit_model.get_by_guest_id(guest_id)
        
        # Format response
        formatted_visits = []
        for visit in visits:
            formatted_visits.append({
                'id': visit['id'],
                'guest_id': visit['guest_id'],
                'guest_name': visit['guest_name'],
                'visit_date': visit['visit_date'].isoformat() if visit['visit_date'] else None,
                'notes': visit['notes']
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_visits),
            'visits': formatted_visits
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch visits: {str(e)}'}), 500


@app.route('/api/visit', methods=['POST'])
def record_visit():
    """Manually record a visit"""
    try:
        data = request.get_json()
        guest_id = data.get('guest_id')
        notes = data.get('notes', '')
        
        if not guest_id:
            return jsonify({'error': 'guest_id is required'}), 400
        
        visit_model = Visit()
        visit_id = visit_model.create(guest_id, notes)
        
        return jsonify({
            'success': True,
            'message': 'Visit recorded successfully',
            'visit_id': visit_id
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Failed to record visit: {str(e)}'}), 500


@app.route('/api/search', methods=['GET'])
def search_guests():
    """Search guests by keyword"""
    try:
        keyword = request.args.get('q', '')
        
        if not keyword:
            return jsonify({'error': 'Search keyword is required'}), 400
        
        guest_model = Guest()
        guests = guest_model.search(keyword)
        
        # Format response
        formatted_guests = []
        for guest in guests:
            formatted_guests.append({
                'id': guest['id'],
                'name': guest['name'],
                'email': guest['email'],
                'phone': guest['phone'],
                'address': guest['address'],
                'photo_path': guest['photo_path'],
                'created_at': guest['created_at'].isoformat() if guest['created_at'] else None
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_guests),
            'guests': formatted_guests
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Search failed: {str(e)}'}), 500


if __name__ == '__main__':
    # Initialize database
    print("Initializing database...")
    db.create_database()
    db.connect()
    db.create_tables()
    
    print(f"\nStarting Flask server on port {Config.FLASK_PORT}...")
    print(f"API documentation available at http://localhost:{Config.FLASK_PORT}/")
    
    app.run(
        host='0.0.0.0',
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG
    )

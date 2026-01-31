import cv2
import numpy as np
from PIL import Image
import io
import json
import os
from models import Guest
import hashlib

class FaceRecognitionService:
    def __init__(self):
        self.tolerance = 0.68  # Similarity threshold (0-1, higher = more similar) - Reduced for better detection
        # Load OpenCV's pre-trained face detector
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
    
    def encode_face(self, image_data):
        """
        Encode face from image data using OpenCV
        Args:
            image_data: bytes or file path
        Returns:
            face_encoding as list or None if no face found
        """
        try:
            # Load image
            if isinstance(image_data, bytes):
                nparr = np.frombuffer(image_data, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            else:
                image = cv2.imread(image_data)
            
            if image is None:
                return None, "Could not load image"
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces with balanced parameters
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.08,  # Balanced detection sensitivity
                minNeighbors=5,     # Standard neighbor requirement
                minSize=(40, 40)    # Reasonable minimum size
            )
            
            if len(faces) == 0:
                return None, "No face detected in the image"
            
            if len(faces) > 1:
                return None, "Multiple faces detected. Please use an image with only one face"
            
            # Get the face region with some padding for better feature extraction
            (x, y, w, h) = faces[0]
            
            # Add padding (10% on each side)
            padding = int(w * 0.1)
            x = max(0, x - padding)
            y = max(0, y - padding)
            w = min(gray.shape[1] - x, w + 2*padding)
            h = min(gray.shape[0] - y, h + 2*padding)
            
            face_img = gray[y:y+h, x:x+w]
            
            # Resize to larger standard size for better features (was 100x100)
            face_img = cv2.resize(face_img, (150, 150))
            
            # Apply histogram equalization for better contrast
            face_img = cv2.equalizeHist(face_img)
            
            # Create feature vector using histogram with more bins
            hist = cv2.calcHist([face_img], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            
            # Add more features - LBP (Local Binary Patterns)
            lbp_features = self._compute_lbp(face_img)
            
            # Combine features
            features = np.concatenate([hist, lbp_features])
            
            return features.tolist(), None
                
        except Exception as e:
            return None, f"Error encoding face: {str(e)}"
    
    def _compute_lbp(self, image):
        """Compute Local Binary Pattern features"""
        lbp = np.zeros_like(image)
        for i in range(1, image.shape[0]-1):
            for j in range(1, image.shape[1]-1):
                center = image[i, j]
                code = 0
                code |= (image[i-1, j-1] > center) << 7
                code |= (image[i-1, j] > center) << 6
                code |= (image[i-1, j+1] > center) << 5
                code |= (image[i, j+1] > center) << 4
                code |= (image[i+1, j+1] > center) << 3
                code |= (image[i+1, j] > center) << 2
                code |= (image[i+1, j-1] > center) << 1
                code |= (image[i, j-1] > center) << 0
                lbp[i, j] = code
        
        # Compute LBP histogram
        lbp_hist = cv2.calcHist([lbp], [0], None, [256], [0, 256])
        lbp_hist = cv2.normalize(lbp_hist, lbp_hist).flatten()
        
        return lbp_hist
    
    def compare_faces(self, known_encoding, unknown_encoding):
        """
        Compare two face encodings using multiple metrics for higher accuracy
        Args:
            known_encoding: list or numpy array
            unknown_encoding: list or numpy array
        Returns:
            (is_match: bool, similarity: float)
        """
        try:
            # Convert to numpy arrays if they're lists
            if isinstance(known_encoding, list):
                known_encoding = np.array(known_encoding)
            if isinstance(unknown_encoding, list):
                unknown_encoding = np.array(unknown_encoding)
            
            # Normalize vectors
            known_norm = known_encoding / (np.linalg.norm(known_encoding) + 1e-10)
            unknown_norm = unknown_encoding / (np.linalg.norm(unknown_encoding) + 1e-10)
            
            # 1. Calculate correlation coefficient (weight: 40%)
            correlation = np.corrcoef(known_norm, unknown_norm)[0, 1]
            correlation_score = (correlation + 1) / 2
            
            # 2. Calculate cosine similarity (weight: 40%)
            cosine_sim = np.dot(known_norm, unknown_norm)
            cosine_score = (cosine_sim + 1) / 2
            
            # 3. Calculate euclidean distance (weight: 20%)
            euclidean_dist = np.linalg.norm(known_norm - unknown_norm)
            # Normalize distance to [0,1] range, then invert (smaller distance = higher similarity)
            max_dist = np.sqrt(2)  # Maximum possible distance between normalized vectors
            euclidean_score = 1 - (euclidean_dist / max_dist)
            
            # Weighted combination of metrics
            similarity = (0.4 * correlation_score + 0.4 * cosine_score + 0.2 * euclidean_score)
            
            # Check if match with stricter threshold
            is_match = similarity >= self.tolerance
            
            return is_match, float(similarity)
            
        except Exception as e:
            print(f"Error comparing faces: {e}")
            return False, 0.0
    
    def find_matching_guest(self, face_encoding_to_check):
        """
        Find a matching guest in the database
        Args:
            face_encoding_to_check: face encoding as list
        Returns:
            (guest_id, guest_data, confidence) or (None, None, None) if no match
        """
        guest_model = Guest()
        all_guests = guest_model.get_all_face_encodings()
        
        if not all_guests:
            print("No guests in database to compare")
            return None, None, None
        
        print(f"\nComparing with {len(all_guests)} guests in database")
        
        best_match_id = None
        best_match_data = None
        best_similarity = 0.0
        
        for guest in all_guests:
            try:
                # Parse the stored face encoding
                stored_encoding = json.loads(guest['face_encoding'])
                
                # Compare faces
                is_match, similarity = self.compare_faces(stored_encoding, face_encoding_to_check)
                
                print(f"  Guest {guest['id']} ({guest['name']}): {similarity*100:.2f}% - Match: {is_match}")
                
                if is_match and similarity > best_similarity:
                    best_similarity = similarity
                    best_match_id = guest['id']
                    best_match_data = guest
                    
            except Exception as e:
                print(f"Error processing guest {guest['id']}: {e}")
                continue
        
        if best_match_id:
            confidence = best_similarity * 100  # Convert to percentage
            print(f"\n✓ Best match: Guest {best_match_id} with {confidence:.2f}% confidence")
            return best_match_id, best_match_data, confidence
        
        print(f"\n✗ No match found (best similarity: {best_similarity*100:.2f}%, threshold: {self.tolerance*100:.2f}%)")
        return None, None, None
    
    def detect_face_from_camera(self, frame):
        """
        Detect and encode face from camera frame
        Args:
            frame: OpenCV frame (numpy array)
        Returns:
            (face_encoding, face_location) or (None, None)
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            if len(faces) == 0:
                return None, None
            
            # Get the first face
            (x, y, w, h) = faces[0]
            face_img = gray[y:y+h, x:x+w]
            
            # Resize to standard size
            face_img = cv2.resize(face_img, (100, 100))
            
            # Create feature vector
            hist = cv2.calcHist([face_img], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            
            lbp_features = self._compute_lbp(face_img)
            features = np.concatenate([hist, lbp_features])
            
            # Convert to (top, right, bottom, left) format
            face_location = (y, x + w, y + h, x)
            
            return features.tolist(), face_location
            
        except Exception as e:
            print(f"Error detecting face: {e}")
            return None, None
    
    def draw_face_box(self, frame, face_location, name="Unknown", color=(0, 255, 0)):
        """
        Draw a box around the face with name
        Args:
            frame: OpenCV frame
            face_location: tuple (top, right, bottom, left)
            name: name to display
            color: BGR color tuple
        """
        top, right, bottom, left = face_location
        
        # Draw rectangle
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw name label
        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
        cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        
        return frame

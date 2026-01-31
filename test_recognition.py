from face_service import FaceRecognitionService
from models import Guest
import json

print("\n=== TESTING FACE RECOGNITION ===")

# Initialize service
face_service = FaceRecognitionService()
print(f"Tolerance: {face_service.tolerance}")

# Get a guest encoding from database
guest_model = Guest()
guests = guest_model.get_all_face_encodings()

if len(guests) > 0:
    test_guest = guests[0]
    print(f"\nTesting with Guest ID: {test_guest['id']} - {test_guest['name']}")
    
    # Get the stored encoding
    stored_encoding = json.loads(test_guest['face_encoding'])
    print(f"Stored encoding length: {len(stored_encoding)}")
    
    # Test comparing the same encoding with itself (should be 100% match)
    print("\n--- Test 1: Compare encoding with itself ---")
    is_match, similarity = face_service.compare_faces(stored_encoding, stored_encoding)
    print(f"Is Match: {is_match}")
    print(f"Similarity: {similarity:.4f} ({similarity*100:.2f}%)")
    print(f"Threshold: {face_service.tolerance} ({face_service.tolerance*100:.2f}%)")
    
    # Test find_matching_guest with the same encoding
    print("\n--- Test 2: Find matching guest with same encoding ---")
    guest_id, guest_data, confidence = face_service.find_matching_guest(stored_encoding)
    
    if guest_id:
        print(f"✓ Guest FOUND!")
        print(f"  Matched ID: {guest_id}")
        print(f"  Matched Name: {guest_data['name']}")
        print(f"  Confidence: {confidence:.2f}%")
    else:
        print(f"✗ Guest NOT FOUND")
        print(f"  This is a problem - the encoding should match itself!")
        
        # Check all comparisons
        print("\n--- Detailed comparison with all guests ---")
        for guest in guests:
            guest_encoding = json.loads(guest['face_encoding'])
            is_match, sim = face_service.compare_faces(guest_encoding, stored_encoding)
            print(f"  Guest {guest['id']} ({guest['name']}): {sim*100:.2f}% - Match: {is_match}")
    
else:
    print("No guests with face encodings found in database!")

print("\n=== CHECKING ENCODING CONSISTENCY ===")
# Test if encoding from same image is consistent
import cv2
import numpy as np

# Create a simple test image
test_img = np.ones((200, 200, 3), dtype=np.uint8) * 128
cv2.imwrite('test_temp.jpg', test_img)

print("\nTrying to encode a test image...")
encoding1, error1 = face_service.encode_face('test_temp.jpg')
if error1:
    print(f"Error: {error1}")
else:
    print(f"Success! Encoding length: {len(encoding1)}")

import os
os.remove('test_temp.jpg')

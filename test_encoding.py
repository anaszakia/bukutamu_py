from database import Database
from models import Guest
import json

db = Database()
db.connect()

guest_model = Guest()
guests = guest_model.get_all()

print(f"\n=== CHECKING DATABASE ===")
print(f"Total guests in database: {len(guests)}")

if len(guests) > 0:
    print("\n=== GUEST DATA ===")
    for guest in guests[:3]:  # Show first 3 guests
        print(f"\nGuest ID: {guest['id']}")
        print(f"Name: {guest['name']}")
        print(f"Email: {guest['email']}")
        print(f"Has face_encoding: {guest['face_encoding'] is not None}")
        
        if guest['face_encoding']:
            try:
                encoding = json.loads(guest['face_encoding'])
                print(f"Encoding length: {len(encoding)}")
                print(f"Encoding sample (first 5 values): {encoding[:5]}")
            except Exception as e:
                print(f"Error parsing encoding: {e}")
else:
    print("No guests found in database!")

print("\n=== CHECKING FACE ENCODINGS ===")
guests_with_encoding = guest_model.get_all_face_encodings()
print(f"Guests with face encodings: {len(guests_with_encoding)}")

for guest in guests_with_encoding[:3]:
    print(f"\nGuest ID {guest['id']} - {guest['name']}")
    try:
        encoding = json.loads(guest['face_encoding'])
        print(f"  Encoding type: {type(encoding)}")
        print(f"  Encoding length: {len(encoding)}")
    except Exception as e:
        print(f"  Error: {e}")

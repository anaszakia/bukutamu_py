"""
Script untuk testing API endpoints
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_home():
    """Test home endpoint"""
    print("\n" + "="*50)
    print("Testing Home Endpoint")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/")
    print(f"Status Code: {response.status_code}")
    print(json.dumps(response.json(), indent=2))


def test_register_guest():
    """Test guest registration"""
    print("\n" + "="*50)
    print("Testing Guest Registration")
    print("="*50)
    
    # Prepare data
    data = {
        'name': 'Test User',
        'email': 'test@example.com',
        'phone': '08123456789',
        'address': 'Jalan Test No. 123'
    }
    
    # You need to provide an actual image file
    # files = {'image': open('path/to/test_image.jpg', 'rb')}
    
    print("⚠️  Untuk test registrasi, Anda perlu menyediakan file foto")
    print("   Uncomment dan sesuaikan path foto di script ini")
    
    # response = requests.post(f"{BASE_URL}/api/guest/register", data=data, files=files)
    # print(f"Status Code: {response.status_code}")
    # print(json.dumps(response.json(), indent=2))


def test_get_guests():
    """Test get all guests"""
    print("\n" + "="*50)
    print("Testing Get All Guests")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/api/guests")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Guests: {data['count']}")
        print(json.dumps(data, indent=2))
    else:
        print(response.text)


def test_get_visits():
    """Test get all visits"""
    print("\n" + "="*50)
    print("Testing Get All Visits")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/api/visits")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Visits: {data['count']}")
        print(json.dumps(data, indent=2))
    else:
        print(response.text)


def test_search():
    """Test search guests"""
    print("\n" + "="*50)
    print("Testing Search Guests")
    print("="*50)
    
    keyword = "test"
    response = requests.get(f"{BASE_URL}/api/search?q={keyword}")
    print(f"Status Code: {response.status_code}")
    print(f"Search keyword: {keyword}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Results found: {data['count']}")
        print(json.dumps(data, indent=2))
    else:
        print(response.text)


if __name__ == "__main__":
    print("\n🧪 TESTING BUKU TAMU API")
    print("Pastikan server Flask sudah berjalan di http://localhost:5000\n")
    
    try:
        # Run tests
        test_home()
        test_get_guests()
        test_get_visits()
        test_search()
        # test_register_guest()  # Uncomment when you have test image
        
        print("\n" + "="*50)
        print("✅ Testing selesai!")
        print("="*50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Tidak dapat terhubung ke server")
        print("Pastikan Flask server sudah berjalan dengan: python app.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

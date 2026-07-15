import os
import json
import sys

# Ensure project root is in the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import init_db, add_user, get_user, save_trip, get_user_trips, delete_trip
from src.auth import hash_password, verify_password, register_user, authenticate_user
from src.ai_service import generate_travel_plan
from src.pdf_service import generate_pdf_itinerary

def test_database_and_auth():
    print("Testing database initialization...")
    init_db()
    
    print("Testing password hashing...")
    pwd = "secretpassword"
    hashed = hash_password(pwd)
    assert verify_password(pwd, hashed), "Password verification failed"
    assert not verify_password("wrongpassword", hashed), "Verification passed wrong password"
    print("  Password hashing verified successfully.")
    
    print("Testing user registration...")
    username = "test_user_unique"
    # Ensure fresh state (delete db file or try adding different usernames)
    # Since we might run multiple times, register with a dynamic timestamp or just catch result
    reg_success = register_user(username, pwd)
    print(f"  Register user '{username}': {reg_success}")
    
    print("Testing user authentication...")
    user_record = authenticate_user(username, pwd)
    assert user_record is not None, "Authentication failed"
    assert user_record['username'] == username, "Username mismatch"
    print("  Authentication verified successfully.")
    return user_record

def test_ai_planner_and_pdf(user):
    print("Testing AI planner (generating fallback itinerary)...")
    destination = "Rome, Italy"
    budget = 1200.0
    days = 4
    interests = "history, art, food"
    
    plan = generate_travel_plan(destination, budget, days, interests)
    assert plan is not None, "Failed to generate travel plan"
    assert plan['destination'] == destination, "Destination mismatch"
    assert 'cost_breakdown' in plan, "Cost breakdown missing"
    assert 'itinerary' in plan, "Itinerary missing"
    print("  AI travel planner generated plan successfully.")
    
    print("Testing trip saving to database...")
    save_success = save_trip(
        user['id'],
        destination,
        budget,
        days,
        interests,
        json.dumps(plan)
    )
    assert save_success, "Failed to save trip to database"
    
    trips = get_user_trips(user['id'])
    assert len(trips) > 0, "No trips returned in history"
    print(f"  Trip successfully saved and retrieved from DB (found {len(trips)} trips).")
    
    print("Testing PDF Generation...")
    pdf_bytes = generate_pdf_itinerary(plan, budget, days, interests)
    assert len(pdf_bytes) > 0, "Generated empty PDF"
    print(f"  PDF itinerary generated successfully ({len(pdf_bytes)} bytes).")
    
    # Cleanup trip
    trip_id = trips[0]['id']
    del_success = delete_trip(trip_id, user['id'])
    assert del_success, "Failed to delete test trip"
    print("  Cleanup of test trip successful.")

if __name__ == "__main__":
    print("=== STARTING SETUP VERIFICATION FOR TRAVEL PLANNER SYSTEM ===")
    try:
        user = test_database_and_auth()
        test_ai_planner_and_pdf(user)
        print("=== ALL COMPONENT TESTS PASSED SUCCESSFULLY! ===")
    except Exception as e:
        print(f"=== TEST RUN ENCOUNTERED AN ERROR ===")
        import traceback
        traceback.print_exc()
        sys.exit(1)

import os
import json
import google.generativeai as genai

def generate_travel_plan(destination: str, budget: float, days: int, interests: str, api_key: str = None) -> dict:
    """
    Generate a day-wise travel plan including itinerary, cost estimates, places to visit, and tips.
    Uses Google's Gemini 1.5 Flash if api_key is provided or found in environment.
    Otherwise, falls back to a realistic mock plan generator.
    """
    
    # Try to find API key
    final_key = api_key or os.environ.get("GEMINI_API_KEY")
    
    if final_key:
        try:
            return generate_with_gemini(destination, budget, days, interests, final_key)
        except Exception as e:
            print(f"Gemini API Error (falling back to Mock data): {e}")
            return generate_mock_plan(destination, budget, days, interests, error_msg=str(e))
    else:
        return generate_mock_plan(destination, budget, days, interests)

def generate_with_gemini(destination: str, budget: float, days: int, interests: str, api_key: str) -> dict:
    genai.configure(api_key=api_key)
    
    # System instructions and user prompt
    prompt = f"""
    You are an expert AI Travel Agent. Create a highly customized, realistic, and budget-friendly day-wise travel itinerary for:
    - Destination: {destination}
    - Budget: ${budget}
    - Duration: {days} days
    - Interests: {interests}

    Your response must be valid JSON ONLY matching the following schema structure. Do not include markdown code block styling like ```json.
    Ensure values are realistic for the specified destination and budget.
    
    Expected JSON format:
    {{
      "destination": "Destination Name",
      "total_budget_estimated": 950.0,
      "currency": "USD",
      "cost_breakdown": {{
        "hotel": 400.0,
        "food": 250.0,
        "transport": 150.0,
        "activities": 150.0
      }},
      "travel_tips": [
        "Tip 1...",
        "Tip 2..."
      ],
      "places_to_visit": [
        {{
          "name": "Place Name",
          "description": "Short description of why it fits the user interests."
        }}
      ],
      "itinerary": [
        {{
          "day": 1,
          "theme": "Theme of the day",
          "activities": [
            {{
              "time": "09:00 AM",
              "activity": "Detailed activity description",
              "cost": 15.0,
              "tips": "Tips for visiting this place at this time."
            }}
          ]
        }}
      ]
    }}
    """
    
    model = genai.GenerativeModel('gemini-1.5-flash')
    response = model.generate_content(
        prompt,
        generation_config={"response_mime_type": "application/json"}
    )
    
    # Parse and validate the response
    plan_data = json.loads(response.text.strip())
    return plan_data

def generate_mock_plan(destination: str, budget: float, days: int, interests: str, error_msg: str = None) -> dict:
    """Fallback generator that builds realistic and highly customizable trip plans."""
    
    # Distribute the budget into reasonable estimates
    hotel_pct = 0.40
    food_pct = 0.25
    transport_pct = 0.15
    activities_pct = 0.20
    
    hotel_cost = round(budget * hotel_pct, 2)
    food_cost = round(budget * food_pct, 2)
    transport_cost = round(budget * transport_pct, 2)
    activities_cost = round(budget * activities_pct, 2)
    total_est = round(hotel_cost + food_cost + transport_cost + activities_cost, 2)
    
    # Generic mock tips
    tips = [
        f"Buy a local transport card to save money on moving around {destination}.",
        "Eat at local street markets or smaller family-owned cafes instead of tourist traps.",
        f"Many attractions in {destination} offer discounted tickets if booked online in advance.",
        f"Keep small amounts of cash with you, as some smaller vendors might not accept cards.",
        f"Adjust your daily schedule to avoid heavy mid-day crowds and high temperatures."
    ]
    
    # Generic interest-based places
    places = []
    interest_list = [i.strip().lower() for i in interests.split(",")]
    
    if any(keyword in interest_list for keyword in ["art", "history", "culture", "museum"]):
        places.append({"name": "National History & Art Museum", "description": "Explore rich local heritage and incredible visual exhibitions."})
        places.append({"name": "Old Town Quarter", "description": "Walk through ancient architecture and historical streetscapes."})
    if any(keyword in interest_list for keyword in ["nature", "adventure", "hiking", "outdoors"]):
        places.append({"name": "Scenic Mountain Trail / National Park", "description": "Take a hike or enjoy standard nature walks with beautiful scenery."})
        places.append({"name": "Botanical Gardens", "description": "Beautiful green space with exotic plant species."})
    if any(keyword in interest_list for keyword in ["food", "culinary", "shopping"]):
        places.append({"name": "Central Market Place", "description": "Taste local cuisines and buy hand-crafted souvenirs directly from artisans."})
        places.append({"name": "Famous Food Street", "description": "Perfect spot to explore traditional street food stalls."})
        
    # If no matches, add generic ones
    if not places:
        places.append({"name": f"{destination} Landmark Plaza", "description": "The central hub showcasing local street vibes, shopping, and landmarks."})
        places.append({"name": "City View Point", "description": "An excellent vantage point to view the city skyline."})

    # Generate day-wise activities
    itinerary = []
    themes = [
        "Exploring Landmarks & Architecture",
        "Deep Dive into Local Culture & Cuisine",
        "Nature Walks & Scenic View Points",
        "Shopping & Local Neighborhood Discovery",
        "Relaxation, Souvenir Hunting & Departure"
    ]
    
    activities_pool = [
        [
            {"time": "09:00 AM", "activity": f"Morning walk at the central square and city park.", "cost": 0.0, "tips": "Great for morning photography."},
            {"time": "02:00 PM", "activity": f"Visit the local historic landmark.", "cost": round(activities_cost / days * 0.4, 2), "tips": "Audio guides are highly recommended."},
            {"time": "07:00 PM", "activity": f"Dinner at a traditional restaurant trying local dishes.", "cost": round(food_cost / days * 0.5, 2), "tips": "Ask for the daily special."}
        ],
        [
            {"time": "10:00 AM", "activity": f"Explore the local market and shopping center.", "cost": 0.0, "tips": "Bargaining is common here."},
            {"time": "03:00 PM", "activity": f"Guided tour of art galleries and artisan workshops.", "cost": round(activities_cost / days * 0.4, 2), "tips": "Ask artists about their work."},
            {"time": "08:00 PM", "activity": f"Sunset viewing from a rooftop terrace or hill.", "cost": round(transport_cost / days * 0.3, 2), "tips": "Arrive 30 minutes before sunset."}
        ],
        [
            {"time": "09:30 AM", "activity": f"Hiking or nature walk outside the city center.", "cost": round(transport_cost / days * 0.5, 2), "tips": "Bring a water bottle and wear comfortable shoes."},
            {"time": "02:00 PM", "activity": f"Lunch at a cafe near the green park.", "cost": round(food_cost / days * 0.4, 2), "tips": "Try local desserts."},
            {"time": "06:00 PM", "activity": f"Attend a local musical performance or cultural show.", "cost": round(activities_cost / days * 0.2, 2), "tips": "Book tickets in advance."}
        ]
    ]
    
    for d in range(1, days + 1):
        theme = themes[(d - 1) % len(themes)]
        # Pick activities based on pool, or dynamically craft
        acts = []
        pool_idx = (d - 1) % len(activities_pool)
        for act in activities_pool[pool_idx]:
            acts.append(act.copy())
            
        itinerary.append({
            "day": d,
            "theme": theme,
            "activities": acts
        })
        
    mock_plan = {
        "destination": destination,
        "total_budget_estimated": total_est,
        "currency": "USD",
        "cost_breakdown": {
            "hotel": hotel_cost,
            "food": food_cost,
            "transport": transport_cost,
            "activities": activities_cost
        },
        "travel_tips": tips,
        "places_to_visit": places,
        "itinerary": itinerary
    }
    
    if error_msg:
        mock_plan["debug_note"] = f"Using local generation fallback. (API Error: {error_msg})"
    else:
        mock_plan["debug_note"] = "Using offline smart planner generator (Enter a Gemini API key in the sidebar for personalized live AI itineraries)."
        
    return mock_plan

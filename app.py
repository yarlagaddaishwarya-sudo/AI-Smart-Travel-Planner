import streamlit as st
import json
import plotly.express as px
from datetime import datetime
from src.database import init_db, save_trip, get_user_trips, delete_trip
from src.auth import register_user, authenticate_user
from src.ai_service import generate_travel_plan
from src.pdf_service import generate_pdf_itinerary

# Initialize the Database
init_db()

# Page configuration
st.set_page_config(
    page_title="AI-Powered Smart Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS Injection
st.markdown("""
<style>
    /* Styling headers and fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Input formatting */
    div[data-baseweb="input"] {
        border-radius: 8px !important;
    }
    
    /* Primary buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Table headers customization */
    th {
        background-color: #1E88E5 !important;
        color: white !important;
    }
    
    .gradient-header {
        background: linear-gradient(135deg, #1E88E5 0%, #1565C0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# Session State Initialization
if "user" not in st.session_state:
    st.session_state.user = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"
if "last_generated_plan" not in st.session_state:
    st.session_state.last_generated_plan = None

# App Title & Navigation (Authenticated Users)
if st.session_state.user:
    # Custom Authenticated Pages UI Enhancements (Background Image & Glassmorphism)
    st.markdown("""
    <style>
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(rgba(240, 244, 248, 0.88), rgba(240, 244, 248, 0.88)), 
                        url("https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&q=80&w=1920") no-repeat center center fixed;
            background-size: cover;
        }
        .travel-card {
            background: rgba(255, 255, 255, 0.94) !important;
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.5) !important;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06) !important;
            padding: 24px;
            border-radius: 16px;
            margin-bottom: 20px;
        }
        [data-testid="stSidebar"] {
            background-color: rgba(255, 255, 255, 0.95) !important;
            border-right: 1px solid rgba(0, 0, 0, 0.08);
            box-shadow: 2px 0 10px rgba(0,0,0,0.02);
        }
    </style>
    """, unsafe_allow_html=True)

    st.sidebar.markdown(f"""
    <div style="text-align: center; padding: 10px 0;">
        <h3 style="margin-bottom: 5px;">✈️ Smart Travel</h3>
        <p style="color: #64748B; font-size: 0.9rem;">Welcome, <b>{st.session_state.user['username'].capitalize()}</b></p>
    </div>
    <hr style="margin-top: 0; margin-bottom: 15px;"/>
    """, unsafe_allow_html=True)
    
    # Navigation menu
    page = st.sidebar.radio("Navigation", ["🏠 Home Dashboard", "🗺️ Plan a New Trip", "📜 Saved Itineraries"])
    st.session_state.current_page = page
    
    st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
    
    # API key configuration in sidebar
    st.sidebar.subheader("🔑 Gemini API Settings")
    api_key_input = st.sidebar.text_input("Enter Gemini API Key", type="password", help="Leave blank to use the offline smart planner mock generator.")
    if api_key_input:
        st.session_state.api_key = api_key_input
    else:
        st.session_state.api_key = None
        
    st.sidebar.markdown("<br/><br/>", unsafe_allow_html=True)
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.current_page = "Home"
        st.session_state.last_generated_plan = None
        st.rerun()

# --- PAGE: LOGIN / REGISTER ---
if not st.session_state.user:
    # Custom Login Page UI Enhancements (Background Image & Glassmorphism)
    st.markdown("""
    <style>
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(rgba(10, 25, 47, 0.65), rgba(10, 25, 47, 0.65)), 
                        url("https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&q=80&w=1920") no-repeat center center fixed;
            background-size: cover;
        }
        .travel-card {
            background: rgba(255, 255, 255, 0.95) !important;
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.25) !important;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
            border-radius: 16px;
        }
        h1.login-title {
            background: linear-gradient(135deg, #FFFFFF 0%, #E0F2FE 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
            font-size: 3rem;
            text-align: center;
            text-shadow: 0 2px 8px rgba(0,0,0,0.5);
            margin-top: 20px;
            margin-bottom: 5px;
        }
        p.login-subtitle {
            color: #E2E8F0 !important;
            text-align: center;
            font-size: 1.2rem;
            text-shadow: 0 1px 4px rgba(0,0,0,0.4);
            margin-bottom: 25px;
        }
        /* Style tab labels to be white/high contrast */
        .stTabs [data-baseweb="tab"] {
            color: #E2E8F0 !important;
        }
        .stTabs [aria-selected="true"] {
            color: #FFFFFF !important;
            border-bottom-color: #1E88E5 !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Header Banner
    st.markdown("""
    <div style="text-align: center; padding: 40px 0 10px 0;">
        <h1 class="login-title">AI-Powered Smart Travel Planner</h1>
        <p class="login-subtitle">Generate highly optimized, day-wise itineraries and budget plans in seconds.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register New Account"])
        
        with tab_login:
            st.markdown('<div class="travel-card">', unsafe_allow_html=True)
            login_username = st.text_input("Username", key="login_user_input").strip()
            login_password = st.text_input("Password", type="password", key="login_pass_input").strip()
            
            if st.button("Sign In", type="primary", use_container_width=True):
                user = authenticate_user(login_username, login_password)
                if user:
                    st.session_state.user = user
                    st.success("Successfully logged in!")
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
            st.markdown('</div>', unsafe_allow_html=True)
            
        with tab_register:
            st.markdown('<div class="travel-card">', unsafe_allow_html=True)
            reg_username = st.text_input("Choose Username", key="reg_user_input").strip()
            reg_password = st.text_input("Choose Password", type="password", key="reg_pass_input").strip()
            reg_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm_input").strip()
            
            if st.button("Create Account", type="primary", use_container_width=True):
                if not reg_username or not reg_password:
                    st.error("Fields cannot be empty.")
                elif reg_password != reg_confirm:
                    st.error("Passwords do not match.")
                elif len(reg_password) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    success = register_user(reg_username, reg_password)
                    if success:
                        st.success("Account created successfully! You can now log in.")
                    else:
                        st.error("Username is already taken.")
            st.markdown('</div>', unsafe_allow_html=True)

# --- PAGE: HOME DASHBOARD ---
elif st.session_state.current_page == "🏠 Home Dashboard":
    st.markdown("""
    <div style="padding-top: 10px;">
        <h1 class="gradient-header">Dashboard</h1>
        <p style="color: #64748B;">Overview of your planned trips and travel summary.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Get user trips for statistics
    trips = get_user_trips(st.session_state.user['id'])
    num_trips = len(trips)
    
    # Display Stats cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="travel-card" style="text-align: center;">
            <p style="color: #64748B; font-size: 0.9rem; font-weight: 600; margin:0;">Trips Planned</p>
            <h2 style="color: #1E88E5; font-size: 2.5rem; margin: 10px 0;">{num_trips}</h2>
            <p style="color: #A0AEC0; font-size: 0.8rem; margin:0;">Total itineraries saved</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        total_budget = sum([t['budget'] for t in trips])
        st.markdown(f"""
        <div class="travel-card" style="text-align: center;">
            <p style="color: #64748B; font-size: 0.9rem; font-weight: 600; margin:0;">Total Allocated Budget</p>
            <h2 style="color: #2ECC71; font-size: 2.5rem; margin: 10px 0;">${total_budget:,.2f}</h2>
            <p style="color: #A0AEC0; font-size: 0.8rem; margin:0;">Across all saved trips</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        avg_days = sum([t['days'] for t in trips]) / num_trips if num_trips > 0 else 0
        st.markdown(f"""
        <div class="travel-card" style="text-align: center;">
            <p style="color: #64748B; font-size: 0.9rem; font-weight: 600; margin:0;">Average Trip Length</p>
            <h2 style="color: #E67E22; font-size: 2.5rem; margin: 10px 0;">{avg_days:.1f}</h2>
            <p style="color: #A0AEC0; font-size: 0.8rem; margin:0;">Days per itinerary</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        fav_dest = trips[0]['destination'].capitalize() if num_trips > 0 else "N/A"
        st.markdown(f"""
        <div class="travel-card" style="text-align: center;">
            <p style="color: #64748B; font-size: 0.9rem; font-weight: 600; margin:0;">Latest Destination</p>
            <h2 style="color: #9B59B6; font-size: 2.2rem; margin: 10px 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">{fav_dest}</h2>
            <p style="color: #A0AEC0; font-size: 0.8rem; margin:0;">Most recently generated</p>
        </div>
        """, unsafe_allow_html=True)

    # Core Options
    st.markdown('<div class="travel-card">', unsafe_allow_html=True)
    st.subheader("💡 Welcome to Your Intelligent Travel Dashboard")
    st.write("""
    This B.Tech Mini Project incorporates cutting-edge AI orchestration to make trip planning absolute breeze. 
    Using standard structured travel profiles (such as days, travel interests, and budget limits), our system designs:
    """)
    st.markdown("""
    - 🗓️ **Optimized Day-Wise Schedule**: Complete plan from morning to night.
    - 📊 **Interactive Expense Charts**: Visual breakdown of hotel, food, transit, and sightseeing costs.
    - 📝 **AI Travel Tips**: Local guidance, bargaining advice, safety flags.
    - 🖨️ **Instantly Downloadable PDFs**: Clean PDF generation supporting offline travel checkouts.
    """)
    if st.button("Start Planning Your Next Trip Now ➔", type="primary"):
        st.session_state.current_page = "🗺️ Plan a New Trip"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# --- PAGE: PLAN A NEW TRIP ---
elif st.session_state.current_page == "🗺️ Plan a New Trip":
    st.markdown("""
    <div style="padding-top: 10px;">
        <h1 class="gradient-header">Create Custom Travel Plan</h1>
        <p style="color: #64748B;">Enter your preferences below to let our AI build your ideal trip itinerary.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.2])
    
    with col1:
        st.markdown('<div class="travel-card">', unsafe_allow_html=True)
        st.subheader("📝 Travel Preferences Form")
        
        dest = st.text_input("Target Destination", placeholder="e.g. Paris, Tokyo, Bali, New York").strip()
        
        # Budget input
        budget = st.number_input("Total Trip Budget ($)", min_value=100.0, max_value=50000.0, value=1000.0, step=100.0)
        
        # Days
        days = st.slider("Trip Duration (Days)", min_value=1, max_value=15, value=3)
        
        # Interests
        interests = st.text_area("Travel Interests / Style", placeholder="e.g. History, Art, Food, Hiking, Adventure, Shopping, Budget-friendly").strip()
        
        generate_btn = st.button("Generate Travel Itinerary ⚡", type="primary", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col2:
        if generate_btn:
            if not dest:
                st.error("Please enter a destination.")
            elif not interests:
                st.error("Please enter some interests to personalize the itinerary.")
            else:
                with st.spinner("🧠 AI Travel Agent is mapping destinations and budgeting costs... Please wait."):
                    api_key = st.session_state.get('api_key')
                    plan = generate_travel_plan(dest, budget, days, interests, api_key)
                    st.session_state.last_generated_plan = plan
                    st.session_state.form_inputs = {
                        "destination": dest,
                        "budget": budget,
                        "days": days,
                        "interests": interests
                    }
                    
        # If a plan exists in session state, display it
        if st.session_state.last_generated_plan:
            plan = st.session_state.last_generated_plan
            inputs = st.session_state.form_inputs
            
            st.markdown('<div class="travel-card">', unsafe_allow_html=True)
            st.subheader(f"🗺️ Generated Plan: {plan.get('destination', inputs['destination'])}")
            
            if "debug_note" in plan:
                st.info(plan["debug_note"])
                
            # Budget breakdown summary & chart
            col_b1, col_b2 = st.columns([1, 1.2])
            with col_b1:
                st.markdown("##### 💵 Budget Split:")
                cb = plan.get('cost_breakdown', {})
                for cat, cost in cb.items():
                    st.write(f"- **{cat.capitalize()}**: ${cost:,.2f}")
                st.markdown(f"**Total Estimate**: ${plan.get('total_budget_estimated', inputs['budget']):,.2f}")
            
            with col_b2:
                # Plotly pie chart
                categories = [cat.capitalize() for cat in cb.keys()]
                costs = list(cb.values())
                fig = px.pie(names=categories, values=costs, hole=0.3, title="Expense Allocation", color_discrete_sequence=px.colors.sequential.RdBu)
                fig.update_layout(margin=dict(t=30, b=0, l=0, r=0), height=200)
                st.plotly_chart(fig, use_container_width=True)
                
            # Save button & PDF download
            st.markdown("<hr/>", unsafe_allow_html=True)
            
            col_act1, col_act2 = st.columns(2)
            with col_act1:
                if st.button("💾 Save Trip to History", type="secondary", use_container_width=True):
                    success = save_trip(
                        st.session_state.user['id'],
                        inputs['destination'],
                        inputs['budget'],
                        inputs['days'],
                        inputs['interests'],
                        json.dumps(plan)
                    )
                    if success:
                        st.success("Trip itinerary saved successfully in database!")
                    else:
                        st.error("Failed to save trip itinerary.")
                        
            with col_act2:
                # Generate PDF Bytes
                try:
                    pdf_bytes = generate_pdf_itinerary(plan, inputs['budget'], inputs['days'], inputs['interests'])
                    st.download_button(
                        label="📥 Download PDF Itinerary",
                        data=pdf_bytes,
                        file_name=f"{inputs['destination'].replace(' ', '_')}_itinerary.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as pdf_err:
                    st.error(f"Error creating PDF: {pdf_err}")
                    
            st.markdown('</div>', unsafe_allow_html=True)
            
    # Full itinerary listing below forms if plan is generated
    if st.session_state.last_generated_plan:
        plan = st.session_state.last_generated_plan
        st.markdown('<div class="travel-card">', unsafe_allow_html=True)
        
        tab_schedule, tab_places, tab_tips = st.tabs(["🗓️ Day-wise Schedule", "📍 Places to Visit", "💡 Travel Tips"])
        
        with tab_schedule:
            itinerary = plan.get('itinerary', [])
            for day in itinerary:
                with st.expander(f"Day {day.get('day', 1)}: {day.get('theme', 'Explore')}", expanded=True):
                    for act in day.get('activities', []):
                        cost_lbl = f" (${act.get('cost', 0)})" if act.get('cost', 0) > 0 else " (Free)"
                        st.markdown(f"**🕒 {act.get('time', '')}** - {act.get('activity', '')} <span style='color:green;'>{cost_lbl}</span>", unsafe_allow_html=True)
                        if act.get('tips'):
                            st.info(f"💡 Tip: {act.get('tips')}")
                            
        with tab_places:
            places = plan.get('places_to_visit', [])
            for place in places:
                st.markdown(f"##### 📍 {place.get('name')}")
                st.write(place.get('description'))
                st.markdown("<hr style='margin: 10px 0;'/>", unsafe_allow_html=True)
                
        with tab_tips:
            tips = plan.get('travel_tips', [])
            for tip in tips:
                st.markdown(f"- {tip}")
                
        st.markdown('</div>', unsafe_allow_html=True)

# --- PAGE: SAVED ITINERARIES ---
elif st.session_state.current_page == "📜 Saved Itineraries":
    st.markdown("""
    <div style="padding-top: 10px;">
        <h1 class="gradient-header">Saved Itineraries & History</h1>
        <p style="color: #64748B;">Revisit, download, or manage your previously saved trips.</p>
    </div>
    """, unsafe_allow_html=True)
    
    trips = get_user_trips(st.session_state.user['id'])
    
    if not trips:
        st.info("No saved itineraries found. Head over to 'Plan a New Trip' to create one!")
    else:
        for trip in trips:
            trip_id = trip['id']
            dest = trip['destination']
            budget_val = trip['budget']
            days_val = trip['days']
            interests_val = trip['interests']
            created = datetime.strptime(trip['created_at'], "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y at %I:%M %p")
            
            try:
                plan_data = json.loads(trip['itinerary_json'])
            except Exception:
                plan_data = {}
                
            with st.expander(f"✈️ {dest.upper()} — {days_val} Days (${budget_val:.0f}) | Saved on {created}"):
                col_d1, col_d2 = st.columns([1, 1.2])
                with col_d1:
                    st.write(f"**Trip interests:** {interests_val}")
                    st.write(f"**Saved budget target:** ${budget_val:,.2f}")
                    st.write(f"**Estimated total cost:** ${plan_data.get('total_budget_estimated', budget_val):,.2f}")
                    
                    # Delete action
                    if st.button("🗑️ Delete Trip", key=f"del_{trip_id}", type="secondary"):
                        if delete_trip(trip_id, st.session_state.user['id']):
                            st.success(f"Trip to {dest} deleted.")
                            st.rerun()
                        else:
                            st.error("Failed to delete trip.")
                            
                with col_d2:
                    cb = plan_data.get('cost_breakdown', {})
                    if cb:
                        categories = [cat.capitalize() for cat in cb.keys()]
                        costs = list(cb.values())
                        fig = px.pie(names=categories, values=costs, hole=0.3, title="Expense Allocation", color_discrete_sequence=px.colors.sequential.RdBu)
                        fig.update_layout(margin=dict(t=30, b=0, l=0, r=0), height=180)
                        st.plotly_chart(fig, use_container_width=True)
                        
                # Download pdf itinerary
                try:
                    pdf_bytes = generate_pdf_itinerary(plan_data, budget_val, days_val, interests_val)
                    st.download_button(
                        label="📥 Re-download PDF Itinerary",
                        data=pdf_bytes,
                        file_name=f"{dest.replace(' ', '_')}_itinerary.pdf",
                        mime="application/pdf",
                        key=f"dl_{trip_id}"
                    )
                except Exception as pdf_err:
                    st.error(f"Error creating PDF: {pdf_err}")
                
                # Show itinerary details
                st.markdown("#### Detailed Schedule:")
                itinerary = plan_data.get('itinerary', [])
                for day in itinerary:
                    st.markdown(f"**Day {day.get('day', 1)}: {day.get('theme', '')}**")
                    for act in day.get('activities', []):
                        cost_lbl = f" (${act.get('cost', 0)})" if act.get('cost', 0) > 0 else " (Free)"
                        st.write(f"- {act.get('time', '')}: {act.get('activity', '')} {cost_lbl}")
                    st.write("")

from fpdf import FPDF
import json

class TravelItineraryPDF(FPDF):
    def header(self):
        # Draw header banner background
        self.set_fill_color(30, 136, 229) # Primary blue
        self.rect(0, 0, 210, 30, 'F')
        
        # Header text
        self.set_font('Helvetica', 'B', 16)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, 'AI-POWERED SMART TRAVEL PLANNER', ln=1, align='C')
        self.set_font('Helvetica', 'I', 10)
        self.cell(0, 5, 'Your Intelligent Day-by-Day Travel Companion', ln=1, align='C')
        self.ln(12)

    def footer(self):
        # Go to 1.5 cm from bottom
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def clean_txt(text):
    if not isinstance(text, str):
        return str(text)
    # Map common non-latin-1 or unicode characters to clean equivalents to prevent FPDF crash
    replacements = {
        '\u2013': '-', # en dash
        '\u2014': '-', # em dash
        '\u2018': "'", 
        '\u2019': "'", 
        '\u201c': '"', 
        '\u201d': '"', 
        '\u2022': '*', 
        '\u20ac': 'EUR ', 
        '\xa3': 'GBP ', 
        '\u20b9': 'INR ',
        '$': '$',
    }
    for orig, rep in replacements.items():
        text = text.replace(orig, rep)
    # Ensure it is encoded safely to latin-1
    return text.encode('latin-1', 'replace').decode('latin-1')

def generate_pdf_itinerary(plan_data: dict, budget_input: float, days_input: int, interests_input: str) -> bytes:
    """
    Generate a formatted PDF itinerary and return it as bytes.
    """
    pdf = TravelItineraryPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # 1. Title section
    destination = plan_data.get('destination', 'Your Trip')
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(10, 25, 47) # Deep Navy
    pdf.cell(0, 10, clean_txt(f"Itinerary for {destination}"), ln=1)
    
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(100, 110, 120)
    pdf.cell(0, 5, clean_txt(f"Planned Trip Duration: {days_input} Days  |  Target Budget: ${budget_input}"), ln=1)
    pdf.cell(0, 5, clean_txt(f"Interests: {interests_input}"), ln=1)
    pdf.ln(5)
    
    # Draw separator line
    pdf.set_draw_color(220, 224, 230)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    # 2. Budget Breakdown Table
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(30, 136, 229)
    pdf.cell(0, 8, 'Estimated Cost Breakdown', ln=1)
    
    # Table headers
    pdf.set_font('Helvetica', 'B', 9)
    pdf.set_fill_color(245, 247, 250)
    pdf.set_text_color(10, 25, 47)
    pdf.cell(90, 7, '  Expense Category', 1, 0, 'L', fill=True)
    pdf.cell(50, 7, 'Estimated Cost', 1, 0, 'R', fill=True)
    pdf.cell(50, 7, 'Percentage', 1, 1, 'R', fill=True)
    
    cost_breakdown = plan_data.get('cost_breakdown', {})
    total_est = plan_data.get('total_budget_estimated', budget_input)
    if total_est <= 0:
        total_est = sum(cost_breakdown.values()) or 1.0
        
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(50, 50, 50)
    for category, cost in cost_breakdown.items():
        pct = (cost / total_est) * 100 if total_est > 0 else 0
        pdf.cell(90, 7, clean_txt(f"  {category.capitalize()}"), 1, 0, 'L')
        pdf.cell(50, 7, clean_txt(f"${cost:,.2f}"), 1, 0, 'R')
        pdf.cell(50, 7, clean_txt(f"{pct:.1f}%"), 1, 1, 'R')
        
    # Total Row
    pdf.set_font('Helvetica', 'B', 9)
    pdf.cell(90, 7, '  Total Estimated Budget', 1, 0, 'L', fill=True)
    pdf.cell(50, 7, clean_txt(f"${total_est:,.2f}"), 1, 0, 'R', fill=True)
    pdf.cell(50, 7, '100.0%', 1, 1, 'R', fill=True)
    pdf.ln(8)
    
    # 3. Places to Visit
    places = plan_data.get('places_to_visit', [])
    if places:
        pdf.set_font('Helvetica', 'B', 12)
        pdf.set_text_color(30, 136, 229)
        pdf.cell(0, 8, 'Key Places Recommended to Visit', ln=1)
        pdf.ln(2)
        
        for idx, place in enumerate(places, start=1):
            name = place.get('name', 'Recommended Place')
            desc = place.get('description', '')
            
            pdf.set_font('Helvetica', 'B', 10)
            pdf.set_text_color(10, 25, 47)
            pdf.cell(0, 5, clean_txt(f"{idx}. {name}"), ln=1)
            
            pdf.set_font('Helvetica', '', 9)
            pdf.set_text_color(80, 80, 80)
            pdf.multi_cell(0, 4.5, clean_txt(f"   {desc}"))
            pdf.ln(3)
        pdf.ln(5)

    # 4. Itinerary Day-by-Day (Each day details)
    itinerary = plan_data.get('itinerary', [])
    if itinerary:
        pdf.add_page() # Start Day-wise itinerary on a new page
        pdf.set_font('Helvetica', 'B', 14)
        pdf.set_text_color(30, 136, 229)
        pdf.cell(0, 8, 'Day-by-Day Travel Schedule', ln=1)
        pdf.ln(3)
        
        for day in itinerary:
            day_num = day.get('day', 1)
            theme = day.get('theme', '')
            activities = day.get('activities', [])
            
            # Day header
            pdf.set_font('Helvetica', 'B', 11)
            pdf.set_fill_color(30, 136, 229)
            pdf.set_text_color(255, 255, 255)
            pdf.cell(0, 7, clean_txt(f"  Day {day_num}: {theme}"), ln=1, fill=True)
            pdf.ln(2)
            
            for act in activities:
                time_str = act.get('time', '')
                act_desc = act.get('activity', '')
                cost_val = act.get('cost', 0)
                tip = act.get('tips', '')
                
                # Activity title
                pdf.set_font('Helvetica', 'B', 9.5)
                pdf.set_text_color(10, 25, 47)
                cost_label = f" (Est. Cost: ${cost_val})" if cost_val > 0 else " (Free)"
                pdf.cell(0, 5, clean_txt(f"  * {time_str} - {act_desc}{cost_label}"), ln=1)
                
                # Activity tip
                if tip:
                    pdf.set_font('Helvetica', 'I', 8.5)
                    pdf.set_text_color(100, 110, 120)
                    pdf.multi_cell(0, 4, clean_txt(f"     Tip: {tip}"))
                pdf.ln(1.5)
            pdf.ln(4)
            
    # 5. Travel Tips
    tips = plan_data.get('travel_tips', [])
    if tips:
        pdf.ln(4)
        pdf.set_font('Helvetica', 'B', 12)
        pdf.set_text_color(30, 136, 229)
        pdf.cell(0, 8, 'Important Travel Tips & Warnings', ln=1)
        pdf.ln(2)
        
        pdf.set_font('Helvetica', '', 9.5)
        pdf.set_text_color(50, 50, 50)
        for tip in tips:
            pdf.multi_cell(0, 4.5, clean_txt(f"- {tip}"))
            pdf.ln(2)

    return pdf.output()

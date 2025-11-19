import os
import google.generativeai as genai
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AlertAnalyzer:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def analyze_alerts(self, alerts, commute_info, time_window):
        """
        Analyzes a list of alert texts using Gemini to see if they impact the commute.
        
        Args:
            alerts (list): List of strings, each containing an alert description.
            commute_info (str): Description of the user's commute (e.g., "NB from San Jose to SF").
            time_window (str): The specific time window of interest (e.g., "2023-10-27 08:00 to 10:00").
            
        Returns:
            tuple: (bool, str) - (True if impacted, Summary message)
        """
        if not alerts:
            return False, "No active alerts found."

        # Construct the prompt
        alerts_text = "\n\n".join([f"Alert {i+1}:\n{alert}" for i, alert in enumerate(alerts)])
        
        prompt = f"""
        You are a smart transit assistant for a commuter.
        
        **User's Commute:**
        - Route: {commute_info}
        - Time Window: {time_window}
        - Train Types: Limited or Express trains (numbers 4xx or 5xx) ONLY.
            - This includes general service-wide outages, but not problems only affecting local trains (numbers 1xx).
        
        **Current Caltrain Service Alerts:**
        {alerts_text}
        
        **Task:**
        1. Analyze the alerts to determine if there is a **high probability** of disruption to the user's specific commute during the specified time window.
        2. IGNORE alerts that:
           - Are for the wrong direction (e.g., Southbound).
           - Are for the wrong location (e.g., stations far south of Hillsdale like Gilroy, unless it causes system-wide delays).
           - Are for Local trains only (if specified in the alert).
           - Happened hours ago and are resolved (if timestamps are present).
        3. If there is a relevant disruption, answer YES and provide a concise, speech-friendly summary (max 160 chars).
        4. If NO relevant disruption, answer NO.
        
        **Response Format:**
        - If Impacted: "⚠️ [Summary of issue]"
        - If Not Impacted: "NO"
        """
        
        try:
            logger.info("Sending alerts to Gemini for analysis...")
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            logger.info(f"Gemini response: {response_text}")
            
            if response_text.upper().startswith("NO"):
                return False, "No relevant alerts for your commute."
            else:
                return True, response_text

        except Exception as e:
            logger.error(f"Error analyzing alerts with Gemini: {e}")
            # Fallback: If analysis fails but there are alerts, notify the user just in case.
            return True, f"⚠️ Error analyzing alerts, but {len(alerts)} alerts are active. Please check Caltrain app."

if __name__ == "__main__":
    # For testing purposes
    from dotenv import load_dotenv
    load_dotenv()
    
    GEMINI_KEY = os.getenv("GEMINI_API_KEY")
    if GEMINI_KEY:
        analyzer = AlertAnalyzer(GEMINI_KEY)
        test_alerts = [
            "Header: SB Train 123 delayed 15 mins.\nDescription: Mechanical issue at Millbrae.",
            "Header: Elevator out at San Jose Diridon.\nDescription: Elevator 2 is out of service."
        ]
        commute = "Northbound from San Jose Diridon to San Francisco at 7:00 AM"
        is_impacted, msg = analyzer.analyze_alerts(test_alerts, commute)
        print(f"Impacted: {is_impacted}")
        print(f"Message: {msg}")
    else:
        print("Please set GEMINI_API_KEY environment variable.")

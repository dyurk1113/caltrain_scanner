import os
import logging
import functions_framework
from flask import jsonify
try:
    from dotenv import load_dotenv
    load_dotenv()  # Load env vars for local testing
except ImportError:
    pass  # In Cloud Functions, env vars are already set
from fetcher import CaltrainFetcher
from analyzer import AlertAnalyzer
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@functions_framework.http
def caltrain_check(request):
    """
    HTTP Cloud Function to check Caltrain alerts.
    Returns a JSON response with the text to speak.
    """
    logger.info("Received request to check Caltrain status.")
    
    # Configuration
    API_KEY_511 = os.getenv("API_KEY_511")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    # Allow overriding commute info via query param
    request_json = request.get_json(silent=True)
    request_args = request.args
    
    if request_json and 'commute' in request_json:
        commute_info = request_json['commute']
    elif request_args and 'commute' in request_args:
        commute_info = request_args['commute']
    else:
        commute_info = os.getenv("COMMUTE_INFO", "Northbound from Hillsdale to San Francisco")

    # Validation
    if not all([API_KEY_511, GEMINI_API_KEY]):
        logger.error("Missing API keys.")
        return jsonify({"text": "I'm sorry, but the Caltrain scanner is missing API keys."}), 500

    # Calculate Time Window (Now + 2 hours)
    now = datetime.now()
    two_hours_later = now + timedelta(hours=2)
    time_window = f"{now.strftime('%I:%M %p')} to {two_hours_later.strftime('%I:%M %p')}"
    logger.info(f"Scanning for alerts affecting: {commute_info} during {time_window}")

    # 1. Fetch Alerts
    fetcher = CaltrainFetcher(API_KEY_511)
    alerts = fetcher.fetch_alerts()
    
    if not alerts:
        logger.info("No Caltrain alerts found.")
        return jsonify({"text": "There are no Caltrain alerts right now. Have a good trip!"})

    # 2. Analyze Alerts
    analyzer = AlertAnalyzer(GEMINI_API_KEY)
    is_impacted, message = analyzer.analyze_alerts(alerts, commute_info, time_window)

    # 3. Return Response
    if is_impacted:
        # Clean up message for speech (remove emojis if needed, though Assistant handles them well)
        speech_text = f"Attention. {message}"
        return jsonify({"text": speech_text})
    else:
        return jsonify({"text": "There are active Caltrain alerts, but none affect your commute. You're good to go."})


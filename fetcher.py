import os
import requests
from google.transit import gtfs_realtime_pb2
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CaltrainFetcher:
    def __init__(self, api_key):
        self.api_key = api_key
        # 511.org GTFS-Realtime Service Alerts endpoint
        # 'RG' is for Regional, which includes Caltrain
        self.url = f"https://api.511.org/transit/servicealerts?api_key={self.api_key}&agency=RG&format=json"

    def fetch_alerts(self):
        """
        Fetches alerts from both the 511.org GTFS-Realtime API and the Caltrain website.
        Returns a combined list of alert strings.
        """
        alerts = []
        # 1. Fetch 511.org alerts
        try:
            logger.info(f"Fetching 511 alerts from {self.url}...")
            response = requests.get(self.url)
            response.raise_for_status()
            response.encoding = 'utf-8-sig'
            data = response.json()
            for entity in data.get('Entity', []):
                if 'Alert' in entity:
                    alert = entity['Alert']
                    is_caltrain = any(
                        ie.get('AgencyId') == 'CT' for ie in alert.get('InformedEntity', [])
                    )
                    if is_caltrain:
                        header = alert.get('HeaderText', {}).get('Translation', [])
                        desc = alert.get('DescriptionText', {}).get('Translation', [])
                        text = ""
                        if header:
                            text += f"Header: {header[0].get('Text')}\n"
                        if desc:
                            text += f"Description: {desc[0].get('Text')}\n"
                        alerts.append(text)
        except Exception as e:
            logger.error(f"Error fetching 511 alerts: {e}")

        # 2. Fetch website alerts (with minimal preprocessing)
        try:
            website_url = "https://www.caltrain.com/alerts"
            logger.info(f"Fetching website alerts from {website_url}...")
            resp = requests.get(website_url)
            resp.raise_for_status()
            
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(resp.text, "html.parser")
            
            # Extract alert text from alert articles
            alert_articles = soup.select('article.node--type-alert .field__item')
            for item in alert_articles:
                text = item.get_text(strip=True)
                if text:
                    alerts.append(f"Website Alert: {text}")
                    
        except Exception as e:
            logger.error(f"Error fetching website alerts: {e}")

        logger.info(f"Total combined alerts fetched: {len(alerts)}")
        return alerts

if __name__ == "__main__":
    # For testing purposes
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    API_KEY = os.getenv("API_KEY_511")
    if API_KEY:
        fetcher = CaltrainFetcher(API_KEY)
        alerts = fetcher.fetch_alerts()
        for alert in alerts:
            print("--- ALERT ---")
            print(alert)
    else:
        print("Please set API_KEY_511 environment variable.")

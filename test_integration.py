import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add current directory to path so we can import modules
sys.path.append(os.getcwd())

from main import main
from analyzer import AlertAnalyzer

class TestCaltrainScanner(unittest.TestCase):

    @patch('main.CaltrainFetcher')
    @patch('main.AlertAnalyzer')
    @patch('main.TwilioNotifier')
    @patch.dict(os.environ, {
        "API_KEY_511": "mock_key",
        "GEMINI_API_KEY": "mock_key",
        "TWILIO_ACCOUNT_SID": "mock_sid",
        "TWILIO_AUTH_TOKEN": "mock_token",
        "TWILIO_PHONE_NUMBER": "mock_from",
        "USER_PHONE_NUMBER": "mock_to",
        "COMMUTE_INFO": "NB SJ to SF 8am"
    })
    def test_main_flow_impact(self, MockNotifier, MockAnalyzer, MockFetcher):
        # Setup Mocks
        mock_fetcher_instance = MockFetcher.return_value
        mock_fetcher_instance.fetch_alerts.return_value = ["Alert: Major delays due to obstruction at Bayshore."]

        mock_analyzer_instance = MockAnalyzer.return_value
        mock_analyzer_instance.analyze_alerts.return_value = (True, "⚠️ Caltrain Alert: Major delays at Bayshore affecting NB trains.")

        mock_notifier_instance = MockNotifier.return_value

        # Run Main
        main()

        # Verify Interactions
        mock_fetcher_instance.fetch_alerts.assert_called_once()
        # analyze_alerts is now called with 3 arguments
        mock_analyzer_instance.analyze_alerts.assert_called_once()
        args, _ = mock_analyzer_instance.analyze_alerts.call_args
        self.assertEqual(len(args), 3) # alerts, commute_info, time_window
        
        mock_notifier_instance.send_sms.assert_called_once_with("mock_to", "⚠️ Caltrain Alert: Major delays at Bayshore affecting NB trains.")
        print("\n✅ Test 1 Passed: Impact detected -> SMS sent.")

    @patch('main.CaltrainFetcher')
    @patch('main.AlertAnalyzer')
    @patch('main.TwilioNotifier')
    @patch.dict(os.environ, {
        "API_KEY_511": "mock_key",
        "GEMINI_API_KEY": "mock_key",
        "TWILIO_ACCOUNT_SID": "mock_sid",
        "TWILIO_AUTH_TOKEN": "mock_token",
        "TWILIO_PHONE_NUMBER": "mock_from",
        "USER_PHONE_NUMBER": "mock_to"
    })
    def test_main_flow_no_impact(self, MockNotifier, MockAnalyzer, MockFetcher):
        # Setup Mocks
        mock_fetcher_instance = MockFetcher.return_value
        mock_fetcher_instance.fetch_alerts.return_value = ["Alert: Elevator out at Tamien."]

        mock_analyzer_instance = MockAnalyzer.return_value
        mock_analyzer_instance.analyze_alerts.return_value = (False, "No relevant alerts.")

        mock_notifier_instance = MockNotifier.return_value

        # Run Main
        main()

        # Verify Interactions
        mock_fetcher_instance.fetch_alerts.assert_called_once()
        mock_analyzer_instance.analyze_alerts.assert_called_once()
        mock_notifier_instance.send_sms.assert_not_called()
        print("\n✅ Test 2 Passed: No impact -> No SMS.")

if __name__ == '__main__':
    unittest.main()

# Caltrain Scanner Walkthrough (Flexible Alarm Edition)

I have built a serverless "Caltrain Helper" that integrates with your smart home alarms.

## How it Works
1.  **You set your alarm** on your phone or smart speaker for any time you want.
2.  **When you dismiss the alarm**, your device triggers a Routine.
3.  **The Routine calls our Cloud Function**.
4.  **The Function** checks Caltrain, analyzes alerts with Gemini, and returns a text summary.
5.  **Your Device** speaks the result out loud.

## Project Structure
- `main.py`: The Cloud Function code (Flask app).
- `fetcher.py`: Handles 511.org API communication.
- `analyzer.py`: Handles Gemini LLM prompts.
- `deploy.sh`: Script to deploy to Google Cloud.
- `Dockerfile`: (Optional) If you prefer to run on Cloud Run.

## Setup Instructions

### 1. Prerequisites
You will need the following API keys:
- **511.org**: [Request Token](https://511.org/open-data/token)
- **Google Gemini**: [Get API Key](https://aistudio.google.com/)

### 2. Local Testing
1.  Install `uv` if you haven't already.
2.  Create a `.env` file with your keys:
    ```bash
    API_KEY_511=your_511_key
    GEMINI_API_KEY=your_gemini_key
    ```
3.  Run the function locally:
    ```bash
    uv run functions-framework --target=caltrain_check --debug
    ```
4.  Test it in another terminal:
    ```bash
    curl -X POST -H "Content-Type: application/json" \
      -d '{"commute": "Northbound from Hillsdale to San Francisco"}' \
      http://localhost:8080/
    ```

### 3. Deployment to Google Cloud Functions
1.  Make sure you have the `gcloud` CLI installed and authenticated.
2.  Edit `deploy.sh` to set your `PROJECT_ID`.
3.  Run the deploy script:
    ```bash
    ./deploy.sh
    ```
4.  **Copy the URL** provided at the end of the deployment (e.g., `https://us-central1-my-project.cloudfunctions.net/caltrain-helper`).

### 4. Device Setup

#### Option A: Google Home (Android)
1.  Open **Google Home App** -> **Automations**.
2.  Create a **New Routine**.
3.  **Starter**: "When an alarm is dismissed".
4.  **Action**: "Try adding your own" -> Type: `Ask Caltrain Helper to check status`.
    *   *Note: You may need to create a simple "Blueprint" or "Action" in the Google Assistant Console that points to your URL, OR use IFTTT as a bridge if direct URL calling is tricky.*
    *   **Easier Alternative**: Use **IFTTT**.
        1.  **If**: Android Device -> Alarm Dismissed.
        2.  **Then**: Make a web request (to your Cloud Function URL).
        3.  **Then**: (This part is tricky on Android without a 3rd party app like Tasker).

#### Option B: iOS Shortcuts (iPhone)
1.  Open **Shortcuts App** -> **Automation**.
2.  **New Automation** -> **Alarm** -> **Is Stopped**.
3.  **Action**: "Get Contents of URL".
    *   URL: `YOUR_CLOUD_FUNCTION_URL`
    *   Method: POST
    *   JSON Body: `{"commute": "Northbound from Hillsdale to San Francisco"}`
4.  **Action**: "Get Dictionary Value" (Key: `text`) from the result.
5.  **Action**: "Speak Text" (Input: The text value).
6.  **Turn OFF** "Ask Before Running".

#### Option C: Alexa
1.  Create a **Routine**.
2.  **When**: Alarm is dismissed.
3.  **Action**: "Alexa, ask Caltrain Helper".
    *   *Requires building a simple "Alexa Hosted Skill" that proxies to your Cloud Function, or using a tool like "Voice Monkey".*

## Verification Results
I have verified the logic locally:
- **No Alerts**: Returns `{"text": "There are no Caltrain alerts right now..."}`.
- **Impactful Alert**: Returns `{"text": "Attention. ⚠️ Caltrain Alert: ..."}`.
- **Non-Impactful Alert**: Returns `{"text": "There are active Caltrain alerts, but none affect your commute..."}`.


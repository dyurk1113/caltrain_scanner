# Android & Google Home Integration Guide

This guide details how to trigger your **Caltrain Helper** Cloud Function when you dismiss your Android alarm and have the result spoken out loud.

## Why Tasker?
Directly triggering a Cloud Function and speaking the result on Google Home from a simple "Google Home Routine" is currently not possible because:
1.  Google Home Routines cannot make dynamic HTTP requests and use the result for text-to-speech.
2.  "Conversational Actions" (the old way to build "Ask Caltrain Helper") have been deprecated.

**Tasker** is the most reliable tool to bridge this gap. It detects the alarm dismissal, calls your Cloud Function, and handles the text-to-speech.

## Prerequisites
1.  **Tasker App** ($3.49 on Play Store).
2.  **AutoCast Plugin** (Optional, if you want the audio on your Google Home speaker instead of your phone).
3.  Your **Cloud Function URL** (from the deployment step).

---

## Step-by-Step Setup

### Part 1: Create the Task (The "Action")

1.  Open **Tasker** and go to the **Tasks** tab.
2.  Tap the **+** button to create a new task. Name it `Check Caltrain`.
3.  **Action 1: Call Cloud Function**
    *   Tap **+** -> **Net** -> **HTTP Request**.
    *   **Method**: `POST`
    *   **URL**: Paste your Cloud Function URL (e.g., `https://us-central1-....cloudfunctions.net/caltrain-helper`).
    *   **Headers**: `Content-Type: application/json`
    *   **Body**:
        ```json
        {"commute": "Northbound from Hillsdale to San Francisco"}
        ```
        *(Adjust the commute text as needed)*
    *   **Timeout**: `30`
    *   Go back to save this action.

4.  **Action 2: Parse Response**
    *   Tap **+** -> **Code** -> **JavaScriptlet**.
    *   In the **Code** box, paste the following:
        ```javascript
        var response = JSON.parse(local('http_data'));
        setLocal('speech_text', response.text);
        ```
    *   *Explanation*: This takes the JSON response from the server and extracts the `text` field into a variable named `%speech_text`.
    *   Go back to save.

5.  **Action 3: Speak the Result**
    *   **Option A: Speak on Phone** (Simplest)
        *   Tap **+** -> **Alert** -> **Say**.
        *   **Text**: `%speech_text`
        *   **Stream**: `Media`
        *   **Pitch/Speed**: Adjust to your liking.
    *   **Option B: Speak on Google Home** (Requires AutoCast)
        *   Tap **+** -> **Plugin** -> **AutoCast** -> **Speak**.
        *   Tap the **Configuration** (pencil) icon.
        *   **Device**: Select your Google Home device.
        *   **Text**: `%speech_text`
        *   Save the configuration and the action.

6.  **Test the Task**: Tap the "Play" button at the bottom left of the screen. You should hear the Caltrain status!

### Part 2: Create the Profile (The "Trigger")

1.  Go to the **Profiles** tab.
2.  Tap **+** -> **Event** -> **System** -> **Alarm Done**.
    *   *Note: This event triggers when an alarm is dismissed or snoozed. If you only want "Dismissed", it works for most, but some alarm apps behave differently.*
3.  Go back. Tasker will ask you to link a task.
4.  Select your `Check Caltrain` task.

### Part 3: Permissions & Battery Optimization
*   Ensure Tasker has **Notification Access** if required.
*   **Crucial**: Exclude Tasker from **Battery Optimizations** in your Android settings. If you don't, Android might kill the process, and it won't fire when your alarm goes off in the morning.

---

## Troubleshooting

*   **"I don't hear anything"**:
    *   Check the "Stream" setting in the "Say" action. Ensure your "Media" volume is up.
    *   If using AutoCast, ensure your phone is on the same Wi-Fi as the Google Home.
*   **"The task fails"**:
    *   Add a **Flash** action (Alert -> Flash) with text `%http_response_code` after the HTTP Request to debug. It should be `200`.
*   **"It triggers when I snooze"**:
    *   Tasker's "Alarm Done" doesn't always distinguish between snooze and dismiss.
    *   **Advanced Fix**: Use the **AutoNotification** plugin to intercept the specific "Dismissed" notification from your clock app (e.g., "Clock" or "Sleep as Android").

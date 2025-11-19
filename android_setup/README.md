# Android Integration Guide

This guide explains how to trigger your **Caltrain Helper** Cloud Function directly from your Android phone when you dismiss your alarm.

## Option 1: Tasker (Recommended)
Tasker is the most powerful automation tool for Android. It can detect when an alarm is done, call your Cloud Function, and speak the result.

### Prerequisites
1.  Install **Tasker** from the Play Store.
2.  (Optional) Install **AutoNotification** if you want to trigger specifically on "Dismiss" vs "Snooze" (standard Tasker "Alarm Done" triggers on both).

### Step-by-Step Setup

#### 1. Create the Task
1.  Open Tasker and go to the **Tasks** tab.
2.  Tap **+** and name it `Check Caltrain`.
3.  **Action 1: HTTP Request**
    *   Tap **+** -> **Net** -> **HTTP Request**.
    *   **Method**: `POST`
    *   **URL**: `YOUR_CLOUD_FUNCTION_URL` (e.g., `https://us-central1-...cloudfunctions.net/caltrain-helper`)
    *   **Headers**: `Content-Type: application/json`
    *   **Body**: `{"commute": "Northbound from Hillsdale to San Francisco"}`
    *   **Timeout**: `30`
4.  **Action 2: JavaScriptlet (Parse JSON)**
    *   Tap **+** -> **Code** -> **JavaScriptlet**.
    *   Code:
        ```javascript
        var response = JSON.parse(http_data);
        var text_to_speak = response.text;
        setLocal('speech', text_to_speak);
        ```
5.  **Action 3: Say**
    *   Tap **+** -> **Alert** -> **Say**.
    *   **Text**: `%speech`
    *   **Stream**: `Media` (or `Alarm` if you want it loud)

#### 2. Create the Profile (Trigger)
1.  Go to the **Profiles** tab.
2.  Tap **+** -> **Event** -> **Date/Time** -> **Alarm Done**.
    *   *Note: This triggers on Snooze AND Dismiss. If you want Dismiss only, use the "AutoNotification" plugin to intercept the "Alarm" notification removal.*
3.  Back out of the event edit screen.
4.  Select the `Check Caltrain` task you just created.

---

## Option 2: Home Assistant (Advanced)
If you run Home Assistant, you can use the **Companion App** to detect the "Next Alarm" and trigger an automation.

1.  **Enable Sensor**: In the Android app, go to **Settings** -> **Manage Sensors** -> **Next Alarm** and enable it.
2.  **Create Automation** (in Home Assistant):
    *   **Trigger**: Time trigger using the sensor value (e.g., `sensor.pixel_next_alarm`).
    *   **Action**: Call your Cloud Function (via `rest_command` or `shell_command`).
    *   **Action**: Send TTS to your phone or Google Home.

## Option 3: Google Assistant Routine (No Code)
1.  Open **Google Home** app.
2.  **Automations** -> **+** -> **Personal**.
3.  **Starter**: "When an alarm is dismissed".
4.  **Action**: "Try adding your own" -> `Ask Caltrain Helper to check status`.
    *   *Note: This requires you to have "Caltrain Helper" set up as a shortcut or action, which can be tricky. Tasker is more reliable.*

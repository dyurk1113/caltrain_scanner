#!/bin/bash

# Load environment variables from .env
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

# Map .env variables to script variables
PROJECT_ID="${GOOGLE_PROJECT_NAME:-YOUR_PROJECT_ID}"
GEMINI_API_KEY="${API_KEY_GOOGLE_AI_STUDIO:-$GEMINI_API_KEY}"

REGION="us-central1"
FUNCTION_NAME="caltrain-helper"

echo "Deploying $FUNCTION_NAME to project $PROJECT_ID..."

gcloud functions deploy $FUNCTION_NAME \
    --project=$PROJECT_ID \
    --gen2 \
    --runtime=python311 \
    --region=$REGION \
    --source=. \
    --entry-point=caltrain_check \
    --trigger-http \
    --allow-unauthenticated \
    --set-env-vars API_KEY_511=$API_KEY_511,GEMINI_API_KEY=$GEMINI_API_KEY

echo "Deployment complete!"

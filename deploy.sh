#!/bin/bash

# Build and deploy the defect generator
echo "Building SAM application..."
sam build

echo "Deploying to AWS..."
sam deploy

# Get API endpoint
API_URL=$(aws cloudformation describe-stacks --stack-name defect-gen1 --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' --output text)

# Update index.html with API endpoint
sed -i.bak "s|/api/generate-defect|${API_URL}api/generate-defect|g" index.html

echo "Deployment complete!"
echo "API URL: ${API_URL}api/generate-defect"
echo "Open index.html in your browser to use the application."
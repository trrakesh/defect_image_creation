# Image Defect Generator

Generate realistic defects in images using AWS services.

## Features
- Web interface for image upload
- Interactive mask area selection
- AI-powered defect generation (scratches, spots, cracks)
- AWS Lambda backend processing

## Quick Setup

1. **Deploy to AWS:**
   ```bash
   sam build
   sam deploy --guided
   ```

2. **Update API endpoint in index.html:**
   Replace `/api/generate-defect` with your API Gateway URL

3. **Open index.html in browser**

## Usage
1. Upload an image
2. Draw mask area where you want defects
3. Click "Generate Defect"
4. View the result with realistic defects

## AWS Services Used
- Lambda: Image processing
- API Gateway: REST API
- S3: Image storage
- SAM: Infrastructure as Code
import io
import json
import base64
import random
import boto3
from PIL import Image, ImageDraw
    
def lambda_handler(event, context):
    try:
        body = json.loads(event['body'])
        image_data = body['image']
        mask_coords = body['mask']
        prompt = body.get('prompt', 'create realistic defects')
        
        # Decode base64 image
        image_data = image_data.split(',')[1]  # Remove data:image/jpeg;base64,
        image_bytes = base64.b64decode(image_data)
        
        # Process image and generate defect using Bedrock
        result_image = generate_defect_with_bedrock(image_bytes, mask_coords, prompt)
        
        # Convert result to base64
        buffered = io.BytesIO()
        result_image.save(buffered, format="JPEG")
        result_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Content-Type': 'application/json'
            },
            'body': json.dumps({
                'success': True,
                'defectImage': f'data:image/jpeg;base64,{result_base64}'
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Content-Type': 'application/json'
            },
            'body': json.dumps({
                'success': False,
                'error': str(e)
            })
        }

def generate_defect_with_bedrock(image_bytes, mask_coords, prompt):
    bedrock = boto3.client('bedrock-runtime')
    
    # Create mask image from coordinates
    original_image = Image.open(io.BytesIO(image_bytes))
    mask_image = create_mask_image(original_image.size, mask_coords)
    
    # Convert images to base64
    image_b64 = base64.b64encode(image_bytes).decode()
    
    mask_buffer = io.BytesIO()
    mask_image.save(mask_buffer, format='PNG')
    mask_b64 = base64.b64encode(mask_buffer.getvalue()).decode()
    
    # Prepare request for Stable Diffusion
    request_body = {
        "text_prompts": [
            {"text": prompt, "weight": 1.0}
        ],
        "init_image": image_b64,
        "mask_image": mask_b64,
        "cfg_scale": 7,
        "steps": 30,
        "seed": 42
    }
    
    try:
        # Call Bedrock with Stable Diffusion
        response = bedrock.invoke_model(
            modelId="stability.stable-diffusion-xl-v1",
            body=json.dumps(request_body)
        )
        
        # Parse response
        response_body = json.loads(response['body'].read())
        
        if 'artifacts' in response_body and len(response_body['artifacts']) > 0:
            # Get generated image
            generated_image_b64 = response_body['artifacts'][0]['base64']
            generated_image_bytes = base64.b64decode(generated_image_b64)
            return Image.open(io.BytesIO(generated_image_bytes))
        
        return create_simple_defect(image_bytes, mask_coords, prompt)
        
    except Exception as e:
        print(f"Bedrock error: {e}")
        return create_simple_defect(image_bytes, mask_coords, prompt)

def create_mask_image(size, mask_data):
    # Create white mask with black area to inpaint
    mask = Image.new('RGB', size, (255, 255, 255))
    draw = ImageDraw.Draw(mask)
    
    # Draw 512x512 black rectangle for inpainting
    if isinstance(mask_data, dict) and 'x' in mask_data:
        x, y = mask_data['x'], mask_data['y']
        w, h = mask_data.get('width', 512), mask_data.get('height', 512)
        draw.rectangle([x, y, x + w, y + h], fill=(0, 0, 0))
    
    return mask

def create_simple_defect(image_bytes, mask_data, prompt):
    image = Image.open(io.BytesIO(image_bytes))
    draw = ImageDraw.Draw(image)
    
    if isinstance(mask_data, dict) and 'x' in mask_data:
        x, y = mask_data['x'], mask_data['y']
        w, h = mask_data.get('width', 512), mask_data.get('height', 512)
        
        # Simple pattern based on prompt keywords
        if 'mesh' in prompt.lower():
            # Create mesh pattern
            for i in range(x, x + w, 10):
                draw.line([(i, y), (i, y + h)], fill=(120, 120, 120), width=1)
            for i in range(y, y + h, 10):
                draw.line([(x, i), (x + w, i)], fill=(120, 120, 120), width=1)
        else:
            # Default defect pattern
            draw.rectangle([x, y, x + w, y + h], outline=(100, 100, 100), width=2)
    
    return image
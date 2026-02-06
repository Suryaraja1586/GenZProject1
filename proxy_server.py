from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import google.generativeai as genai
import os

app = Flask(__name__)
# Instead of: CORS(app)
# Use specific origins:
CORS(app, resources={
    r"/*": {
        "origins": [
            "http://localhost:8000",
            "https://*.onrender.com",
            "https://fitness-faq-frontend.onrender.com"
        ]
    }
}) # Enable CORS for all routes

# ScaleDown API configuration
SCALEDOWN_API_KEY = '6bUbMBIW352Wzz6J4SJAbXj1wTCda0aug3RxdJ80'
SCALEDOWN_ENDPOINT = 'https://api.scaledown.xyz/compress/raw/'

# Gemini API configuration - USER NEEDS TO SET THIS
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY_HERE')

# Configure Gemini
if GEMINI_API_KEY and GEMINI_API_KEY != 'GEMINI_API_KEY_HERE':
    genai.configure(api_key=GEMINI_API_KEY)
    print(f"✅ Gemini API configured")
else:
    print(f"⚠️ WARNING: Gemini API key not set! Set GEMINI_API_KEY environment variable or update proxy_server.py")

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Two-step AI request:
    1. Use ScaleDown to compress the prompt (save tokens)
    2. Send compressed prompt to Gemini for AI response
    """
    try:
        # Get request data from frontend
        data = request.get_json()
        
        print(f"\n{'='*60}")
        print(f"📥 NEW REQUEST")
        print(f"{'='*60}")
        
        # Extract system prompt and user message
        system_prompt = data.get('system', '')
        messages = data.get('messages', [])
        model = data.get('model', 'gemini-2.5-flash')
        
        # Get the last user message
        user_query = ''
        if messages:
            user_query = messages[-1].get('content', '')
        
        print(f"👤 User query: {user_query[:100]}...")
        print(f"🤖 Target model: {model}")
        
        # IMPORTANT: Separate gym data from instructions
        # ScaleDown will compress the instructions, but we'll keep gym data intact
        # This ensures Gemini gets the specific class/trainer details
        
        # Extract gym data from system prompt if present
        gym_data_section = ""
        instructions_only = system_prompt
        
        if "GYM DATA CONTEXT:" in system_prompt:
            parts = system_prompt.split("GYM DATA CONTEXT:")
            instructions_part1 = parts[0]
            
            if "INSTRUCTIONS:" in parts[1]:
                gym_and_rest = parts[1].split("INSTRUCTIONS:")
                gym_data_section = gym_and_rest[0].strip()
                instructions_part2 = "INSTRUCTIONS:" + gym_and_rest[1]
                instructions_only = instructions_part1 + "\n\n" + instructions_part2
            else:
                gym_data_section = parts[1].strip()
                instructions_only = instructions_part1
        
        print(f"📊 Gym data size: {len(gym_data_section)} chars")
        print(f"📝 Instructions size: {len(instructions_only)} chars")
        
        # STEP 1: Compress ONLY the instructions with ScaleDown (not the gym data)
        print(f"\n{'─'*60}")
        print(f"🗜️  STEP 1: Compressing instructions (preserving gym data)...")
        print(f"{'─'*60}")
        
        scaledown_payload = {
            'context': instructions_only,
            'prompt': user_query,
            'model': model if 'gemini' in model else 'gemini-2.5-flash',
            'scaledown': {
                'rate': 'auto'
            }
        }
        
        compressed_instructions = instructions_only
        original_tokens = 0
        compressed_tokens = 0
        
        try:
            scaledown_response = requests.post(
                SCALEDOWN_ENDPOINT,
                headers={
                    'Content-Type': 'application/json',
                    'x-api-key': SCALEDOWN_API_KEY
                },
                json=scaledown_payload,
                timeout=30
            )
            
            if scaledown_response.ok:
                scaledown_result = scaledown_response.json()
                compressed_instructions = scaledown_result.get('results', {}).get('compressed_prompt', instructions_only)
                
                # Get metadata
                results = scaledown_result.get('results', {})
                original_tokens = results.get('original_prompt_tokens', 0)
                compressed_tokens = results.get('compressed_prompt_tokens', 0)
                
                savings_percent = 0
                if original_tokens > 0:
                    savings_percent = ((original_tokens - compressed_tokens) / original_tokens) * 100
                
                print(f"✅ Compression successful!")
                print(f"   📊 Original instruction tokens: {original_tokens}")
                print(f"   📊 Compressed instruction tokens: {compressed_tokens}")
                print(f"   💰 Token savings: {savings_percent:.1f}%")
                print(f"   ✨ Gym data preserved uncompressed")
            else:
                print(f"⚠️ ScaleDown failed, using original instructions")
        except Exception as e:
            print(f"⚠️ ScaleDown error: {e}, using original instructions")
        
        # Reconstruct full prompt with compressed instructions + full gym data
        if gym_data_section:
            full_prompt_for_gemini = f"{compressed_instructions}\n\nGYM DATA CONTEXT:\n{gym_data_section}\n\nUser Query: {user_query}"
        else:
            full_prompt_for_gemini = f"{compressed_instructions}\n\nUser Query: {user_query}"
        
        # STEP 2: Send to Gemini with FULL gym data
        print(f"\n{'─'*60}")
        print(f"🤖 STEP 2: Getting AI response from Gemini...")
        print(f"{'─'*60}")
        print(f"📝 Sending {len(full_prompt_for_gemini)} chars to Gemini (includes full gym data)")
        
        if not GEMINI_API_KEY or GEMINI_API_KEY == 'GEMINI_API_KEY_HERE':
            savings_percent = ((original_tokens - compressed_tokens) / original_tokens * 100) if original_tokens > 0 else 0
            ai_response = f"⚠️ **Gemini API Key Required**\n\nYour prompt was compressed successfully (saved {savings_percent:.1f}% tokens!), but I need a Gemini API key to generate responses.\n\n**To fix:**\n1. Get a free API key at https://aistudio.google.com/apikey\n2. Set it as environment variable: `GEMINI_API_KEY=your-key`\n3. Or update proxy_server.py line 16\n4. Restart the proxy server"
        else:
            try:
                # Create Gemini model
                gemini_model = genai.GenerativeModel(model)
                
                # Generate response using compressed instructions + full gym data
                print(f"🎯 Calling Gemini API...")
                response = gemini_model.generate_content(full_prompt_for_gemini)
                ai_response = response.text
                
                print(f"✅ Gemini response received!")
                print(f"   📝 Response length: {len(ai_response)} chars")
                print(f"   📝 Preview: {ai_response[:150]}...")
                
            except Exception as e:
                print(f"❌ Gemini API error: {e}")
                import traceback
                traceback.print_exc()
                ai_response = f"⚠️ Gemini API Error: {str(e)}\n\nPlease check your API key and try again."
        
        
        # Calculate final savings
        savings_percent = 0
        if original_tokens > 0:
            savings_percent = ((original_tokens - compressed_tokens) / original_tokens) * 100
        
        # Format response for frontend
        print(f"\n{'='*60}")
        print(f"✅ REQUEST COMPLETE - Gemini received FULL gym data!")
        print(f"{'='*60}\n")
        
        formatted_response = {
            'content': [{
                'text': ai_response
            }],
            'metadata': {
                'scaledown': {
                    'original_tokens': original_tokens,
                    'compressed_tokens': compressed_tokens,
                    'savings_percent': savings_percent if original_tokens > 0 else 0
                },
                'model': model
            }
        }
        
        return jsonify(formatted_response), 200
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return jsonify({
            'error': 'Network request failed',
            'message': str(e)
        }), 500
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    gemini_status = "configured" if GEMINI_API_KEY != 'YOUR_GEMINI_API_KEY_HERE' else "not_configured"
    return jsonify({
        'status': 'ok',
        'service': 'FitBot ScaleDown + Gemini Proxy Server',
        'scaledown': 'ready',
        'gemini': gemini_status
    })

if __name__ == '__main__':
    print('🚀 Starting FitBot ScaleDown + Gemini Proxy Server...')
    print('📡 Server running on http://localhost:5000')
    print('─' * 60)
    print('🗜️  ScaleDown: Compresses prompts to save tokens')
    print('🤖 Gemini: Generates AI responses')
    print('─' * 60)
    print(f'⚙️  ScaleDown API: {"✅ Ready" if SCALEDOWN_API_KEY else "❌ Not configured"}')
    print(f'⚙️  Gemini API: {"✅ Ready" if GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE" else "⚠️  API key required"}')
    print('─' * 60)
    if GEMINI_API_KEY == 'YOUR_GEMINI_API_KEY_HERE':
        print('⚠️  To enable Gemini:')
        print('   1. Get free API key: https://aistudio.google.com/apikey')
        print('   2. Update GEMINI_API_KEY in proxy_server.py')
        print('   3. Restart this server')
        print('─' * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)

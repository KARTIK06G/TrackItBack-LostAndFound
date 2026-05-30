from flask import Blueprint, request, jsonify

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/api/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message', '').lower()

    # Rudimentary NLP / Keyword matching
    if 'hi' in message or 'hello' in message or 'hey' in message:
        reply = "Hello there! How can I help you today? You can ask me how to report a lost item or earn points."
    elif 'point' in message or 'score' in message or 'earn' in message:
        reply = "You can earn points by posting found items. Reporting a found item gives you 5 points! Points increase your Trust Score and unlock new badges."
    elif 'match' in message or 'find' in message:
        reply = "Our AI system matches lost and found items based on text descriptions and image similarity. Go to your dashboard to see your potential matches!"
    elif 'post' in message or 'report' in message:
        reply = "You can post an item by clicking 'Post Item' in the navigation bar. You'll need to specify if it's lost or found, and provide a description and location."
    elif 'location' in message:
        reply = "When posting an item, you can manually type the location or use the 'Use Current Location' button to automatically grab your present coordinates."
    else:
        reply = "I'm not quite sure about that. I am still learning! You can ask me about points, matches, or how to post an item."

    return jsonify({'reply': reply})

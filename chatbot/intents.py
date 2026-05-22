"""
Intents Definition - Centralized definition of all chatbot intents
Maps user messages to response handlers
"""

INTENTS = {
    'greeting': {
        'keywords': ['hello', 'hi', 'hey', 'good morning', 'good evening', 'good afternoon', 'namaste'],
        'responses': [
            "Hello! Welcome to MessMind. How can I help you today?",
            "Hi there! I'm your MessMind assistant. What do you need?",
            "Hey! I'm here to help. What would you like to know?"
        ]
    },
    
    'thanks': {
        'keywords': ['thank', 'thanks', 'thank you', 'appreciate', 'thanks a lot'],
        'responses': [
            "You're welcome! Feel free to ask if you need anything else.",
            "Happy to help! Let me know if you have more questions.",
            "Always here for you!"
        ]
    },
    
    'help': {
        'keywords': ['help', 'assist', 'support', 'what can you do', 'how to', 'guide'],
        'handler': 'handle_help'
    },
    
    'menu': {
        'keywords': ['menu', 'food', 'today', 'meal', 'lunch', 'dinner', 'breakfast', 'available'],
        'handler': 'handle_menu'
    },
    
    'complaints': {
        'keywords': ['complaint', 'complain', 'issue', 'problem', 'report', 'my complaints'],
        'handler': 'handle_complaints'
    },
    
    'polls': {
        'keywords': ['poll', 'vote', 'voting', 'election', 'active polls', 'winner', 'results'],
        'handler': 'handle_polls'
    },
    
    'attendance': {
        'keywords': ['attendance', 'attend', 'present', 'status'],
        'handler': 'handle_attendance'
    },
    
    'notifications': {
        'keywords': ['notification', 'notify', 'message', 'update', 'news'],
        'handler': 'handle_notifications'
    }
}

# Student-specific intents
STUDENT_INTENTS = {k: v for k, v in INTENTS.items() if k not in ['notifications']}

# Manager-specific intents
MANAGER_INTENTS = INTENTS

# Response templates
RESPONSE_TEMPLATES = {
    'greeting': "Hello! I'm MessMind assistant. How can I help you today?",
    'help_student': """
I can help you with:
🍛 **Menu** - What's available today?
📝 **Complaints** - Check your complaints
🗳️ **Polls** - See active polls
📊 **Attendance** - Check attendance
    """,
    'help_manager': """
I can help you with:
📊 **Complaints** - View analytics
🔔 **Notifications** - Check updates
🗳️ **Polls** - Manage polls
📈 **Statistics** - Get statistics
    """
}

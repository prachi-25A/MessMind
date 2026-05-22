"""
Chatbot Engine - Core chatbot logic for answering student and manager queries
Handles intent detection, response generation, and dynamic data retrieval
"""

import json
import datetime
from .utils import (
    fuzzy_match_intent, extract_keywords, count_complaints_today,
    get_complaint_stats, get_most_common_complaint_category,
    count_active_polls, get_total_votes, count_students,
    get_poll_winner, validate_message
)

# Hardcoded menu (same as app.py) for clean conversational responses
MENU = {
    0: {"Breakfast": "Gobhi Prantha with Curd", "Lunch": "Rajma Rice with Rotti", "Dinner": "Aloo Gobhi with Moong Dal", "Sweet": "Jimjam Biscuit"},
    1: {"Breakfast": "Aloo Prantha with Curd", "Lunch": "Black Channe Rice with Rotti", "Dinner": "Sarso ka Saag with Chana Dal", "Sweet": "Munch"},
    2: {"Breakfast": "Macaroni or Sandwich", "Lunch": "Fried Rice with Mah Dal", "Dinner": "Paneer Bhurji with Moong Dal", "Sweet": "Chamcham"},
    3: {"Breakfast": "Methi Prantha with Curd", "Lunch": "Aloo Matar with Dahi and Rice", "Dinner": "Chana Masala with Curd", "Sweet": "Dairy Milk"},
    4: {"Breakfast": "Bread Pakoda or Poha", "Lunch": "Channa Dal with Bhujiya and Rice", "Dinner": "Cheese Chilli with Moong Dal", "Sweet": "Jalebi"},
    5: {"Breakfast": "Aloo Prantha with Curd", "Lunch": "Dal Makhni with Rice", "Dinner": "Aloo Matar Gajar with Masar Dal", "Sweet": "Halwa"},
    6: {"Breakfast": "Paneer Pyaaz Prantha", "Lunch": "Puri with White Channe", "Dinner": "Aloo Sabji with Rice", "Sweet": "Dark Fantasy"}
}

DAY_NAMES = {
    0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday",
    4: "Friday", 5: "Saturday", 6: "Sunday"
}

class MessChatbot:
    """
    AI Chatbot for Smart Mess Management System
    Supports student and manager queries
    """
    
    def __init__(self, user_role='student'):
        self.user_role = user_role
        self.chat_history = []
        self.context = {}
    
    def process_message(self, user_message):
        """Main method to process user message and generate response"""
        is_valid, error = validate_message(user_message)
        if not is_valid:
            return self._error_response(error)
        
        intent = fuzzy_match_intent(user_message)
        keywords = extract_keywords(user_message)
        
        self.chat_history.append({
            'role': 'user',
            'message': user_message,
            'intent': intent,
            'timestamp': datetime.datetime.now().isoformat()
        })
        
        response = self._generate_response(intent, user_message, keywords)
        
        self.chat_history.append({
            'role': 'bot',
            'message': response['message'],
            'timestamp': datetime.datetime.now().isoformat()
        })
        
        return response
    
    def _generate_response(self, intent, user_message, keywords):
        """Generate response based on detected intent"""
        if intent == 'greeting':
            return self._greeting_response()
        if intent == 'thanks':
            return self._thanks_response()
        if intent == 'help':
            return self._help_response()
        
        if self.user_role == 'student':
            if intent == 'menu':
                return self._menu_response()
            elif intent == 'complaints':
                return self._student_complaints_response()
            elif intent == 'polls':
                return self._polls_response()
            elif intent == 'attendance':
                return self._attendance_response()
        elif self.user_role == 'manager':
            if intent == 'complaints':
                return self._manager_complaints_response()
            elif intent == 'notifications':
                return self._notifications_response()
            elif intent == 'polls':
                return self._manager_polls_response()
        
        return self._fallback_response()
    
    # ==================== RESPONSE GENERATORS ====================
    
    def _greeting_response(self):
        """Generate friendly greeting response"""
        import random
        greetings = [
            "Hello! 👋 I'm your MessMind assistant. How can I help you today?",
            "Hi there! 😊 I'm here to help with anything related to the mess. What would you like to know?",
            "Hey! Welcome to MessMind. Feel free to ask me about menus, complaints, polls, or anything else!",
            "Namaste! 🙏 I'm your smart mess assistant. What can I do for you?",
            "Good to see you! I'm here to make your mess experience better. Ask me anything!"
        ]
        return {
            'message': random.choice(greetings),
            'type': 'greeting',
            'success': True
        }
    
    def _thanks_response(self):
        """Generate thanks response"""
        import random
        responses = [
            "You're welcome! 😊 Feel free to ask if you need anything else.",
            "Happy to help! Let me know if you have any more questions.",
            "Always here for you! Is there anything else I can assist with?",
            "Glad I could help! Don't hesitate to reach out anytime."
        ]
        return {
            'message': random.choice(responses),
            'type': 'thanks',
            'success': True
        }
    
    def _help_response(self):
        """Generate clean help response"""
        if self.user_role == 'student':
            help_text = (
                "I can help you with these things:\n\n"
                "🍛 **Today's Menu** — Ask me what's for breakfast, lunch, or dinner today.\n"
                "📝 **Your Complaints** — I'll tell you about your submitted feedback.\n"
                "🗳️ **Polls & Voting** — See which dishes students are voting for.\n"
                "📊 **Attendance** — Check mess attendance details.\n\n"
                "Just type your question naturally! For example:\n"
                "• \"What's today's menu?\"\n"
                "• \"Show my complaints\"\n"
                "• \"Are there any active polls?\""
            )
        else:
            help_text = (
                "I can help you manage the mess efficiently:\n\n"
                "📊 **Complaint Analytics** — See complaint summaries and sentiment trends.\n"
                "🔔 **Notifications** — Check and manage student notifications.\n"
                "🗳️ **Poll Management** — View voting results and popular dishes.\n"
                "📈 **Statistics** — Get an overview of mess operations.\n\n"
                "Just type your question naturally! For example:\n"
                "• \"Show complaint statistics\"\n"
                "• \"What's the most common issue?\"\n"
                "• \"How many active polls are there?\""
            )
        return {
            'message': help_text,
            'type': 'help',
            'success': True
        }
    
    def _menu_response(self):
        """Generate today's menu in clean conversational format"""
        try:
            today_idx = datetime.datetime.now().weekday()
            today_menu = MENU.get(today_idx, MENU[0])
            day_name = DAY_NAMES.get(today_idx, "today")
            
            response = (
                f"Here's the menu for **{day_name}**:\n\n"
                f"🌅 **Breakfast**: {today_menu['Breakfast']}\n"
                f"🍽️ **Lunch**: {today_menu['Lunch']}\n"
                f"🌙 **Dinner**: {today_menu['Dinner']}\n"
                f"🍰 **Sweet**: {today_menu['Sweet']}\n\n"
                f"Enjoy your meals! Let me know if you want to see the full weekly menu."
            )
            return {
                'message': response,
                'type': 'menu',
                'success': True
            }
        except Exception:
            return {
                'message': "I'm having trouble fetching today's menu right now. Please check the Weekly Menu page or contact the mess manager.",
                'type': 'menu',
                'success': False
            }
    
    def _student_complaints_response(self):
        """Generate clean student complaints response"""
        try:
            with open('complaints.json', 'r') as f:
                complaints = json.load(f)
            
            total = len(complaints)
            today_count = count_complaints_today()
            
            if total == 0:
                response = (
                    "You haven't submitted any complaints or feedback yet. 📝\n\n"
                    "If you have any suggestions or issues regarding the mess food, hygiene, "
                    "or services, feel free to share them on the **Feedback** page. "
                    "Your feedback helps us improve!"
                )
            else:
                response = (
                    f"You have submitted a total of **{total}** complaints. "
                    f"{'One' if today_count == 1 else str(today_count) if today_count > 1 else 'No'} "
                    f"of {'them was' if today_count == 1 else 'them were' if today_count > 1 else 'them was'} submitted today.\n\n"
                    "You can view all your feedback on the **Feedback** page. "
                    "Need to report something new? Head over there anytime!"
                )
            return {
                'message': response,
                'type': 'complaints',
                'success': True
            }
        except Exception:
            return {
                'message': "I wasn't able to fetch your complaints right now. Please try again or visit the Feedback page directly.",
                'type': 'complaints',
                'success': False
            }
    
    def _manager_complaints_response(self):
        """Generate clean manager complaint analytics"""
        stats = get_complaint_stats()
        most_common = get_most_common_complaint_category()
        total = stats['total']
        
        if total == 0:
            return {
                'message': (
                    "There are no complaints in the system yet. 📭\n\n"
                    "Once students start submitting feedback, you'll be able to see "
                    "sentiment trends and common issues here. Check back later!"
                ),
                'type': 'complaints',
                'success': True,
                'data': stats
            }
        
        # Build clean response
        response = f"There are **{total}** complaints in the system so far.\n\n"
        response += f"The most common issue students report is **{most_common['category']}**"
        if most_common['count'] > 0:
            response += f", with {most_common['count']} complaints"
        response += ".\n\n"
        
        # Sentiment summary
        sentiments = stats.get('sentiments', {})
        if sentiments:
            response += "Here's the sentiment breakdown:\n"
            for sentiment, count in sorted(sentiments.items(), key=lambda x: x[1], reverse=True):
                emoji = {'Positive': '😊', 'Negative': '😟', 'Neutral': '😐', 'Unknown': '❓'}.get(sentiment, '')
                response += f"• {emoji} **{sentiment}**: {count} complaints\n"
            response += "\n"
        
        response += "For detailed charts and insights, visit the **Complaint Analytics** dashboard."
        
        return {
            'message': response,
            'type': 'complaints',
            'success': True,
            'data': stats
        }
    
    def _polls_response(self):
        """Generate clean student polls response"""
        active_polls = count_active_polls()
        total_votes = get_total_votes()
        
        if active_polls == 0:
            response = (
                "There are no active polls right now. 🗳️\n\n"
                "Want to suggest a dish? Head over to the **Vote on Dishes** page and "
                "add your favorite dish for voting! Your voice matters."
            )
        else:
            response = (
                f"There {'is' if active_polls == 1 else 'are'} currently **{active_polls}** "
                f"active poll{'s' if active_polls != 1 else ''}, with a total of **{total_votes}** "
                f"vote{'s' if total_votes != 1 else ''} cast so far.\n\n"
                "Visit the **Vote on Dishes** page to see the dishes, cast your vote, "
                "or suggest a new one!"
            )
        
        return {
            'message': response,
            'type': 'polls',
            'success': True
        }
    
    def _manager_polls_response(self):
        """Generate clean manager polls response"""
        active_polls = count_active_polls()
        poll_winner = get_poll_winner()
        
        if active_polls == 0:
            response = (
                "There are no polls active at the moment. 📭\n\n"
                "Student voting results will appear here once voting begins. "
                "Check the **Student Voting** page for live activity."
            )
        else:
            response = (
                f"There {'is' if active_polls == 1 else 'are'} **{active_polls}** "
                f"active poll{'s' if active_polls != 1 else ''} right now.\n\n"
            )
            if poll_winner.get('poll_id') and poll_winner.get('votes', 0) > 0:
                response += (
                    f"The leading dish is **{poll_winner['poll_id']}** with "
                    f"**{poll_winner['votes']}** vote{'s' if poll_winner['votes'] != 1 else ''}.\n\n"
                )
            response += "Visit the **Student Voting** page for full results and live activity tracking."
        
        return {
            'message': response,
            'type': 'polls',
            'success': True
        }
    
    def _attendance_response(self):
        """Generate clean attendance response"""
        total_students = count_students()
        
        response = (
            f"There {'is' if total_students == 1 else 'are'} currently **{total_students}** "
            f"registered student{'s' if total_students != 1 else ''} in the mess system. 📊\n\n"
            "To mark your attendance, go to the **Attendance** tab on your dashboard. "
            "Mark yourself as present or away for breakfast, lunch, and dinner."
        )
        
        return {
            'message': response,
            'type': 'attendance',
            'success': True
        }
    
    def _notifications_response(self):
        """Generate clean notifications response"""
        response = (
            "You can send important announcements and updates to all students "
            "from the **Notifications** page. 🔔\n\n"
            "Messages you send will appear on every student's dashboard. "
            "Use this to share food updates, special menu changes, donation drives, "
            "or any other important information.\n\n"
            "Head to the **Notifications** page to compose and send a message!"
        )
        return {
            'message': response,
            'type': 'notifications',
            'success': True
        }
    
    def _fallback_response(self):
        """Generate friendly fallback response for unknown intents"""
        response = (
            "I didn't quite catch that. 🤔\n\n"
            "Here's what I can help you with:\n"
            "• 🍛 Today's menu and meal details\n"
            "• 📝 Your complaints and feedback\n"
            "• 🗳️ Active polls and voting\n"
            "• 📊 Attendance and statistics\n\n"
            "Try asking something like:\n"
            "• \"What's today's menu?\"\n"
            "• \"Show my complaints\"\n"
            "• \"Are there any polls?\"\n"
            "Or just type **help** to see everything I can do!"
        )
        return {
            'message': response,
            'type': 'fallback',
            'success': False
        }
    
    def _error_response(self, error_msg):
        """Generate error response"""
        return {
            'message': f"Oops! Something went wrong: {error_msg}. Please try again.",
            'type': 'error',
            'success': False
        }
    
    def get_chat_history(self):
        """Get chat history"""
        return self.chat_history
    
    def clear_history(self):
        """Clear chat history"""
        self.chat_history = []
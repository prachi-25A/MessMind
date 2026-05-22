"""
Chatbot Utilities - Helper functions for NLP and matching
Provides fuzzy matching, keyword extraction, and intent detection
"""

from fuzzywuzzy import fuzz
import json
from pathlib import Path
from datetime import datetime

# Intent keywords for better matching
INTENTS = {
    'menu': ['menu', 'food', 'today', 'meal', 'lunch', 'dinner', 'breakfast', 'what to eat', 'available'],
    'complaints': ['complaint', 'complain', 'complaining', 'issue', 'problem', 'report', 'my complaints'],
    'polls': ['poll', 'vote', 'voting', 'election', 'active polls', 'winner', 'results'],
    'attendance': ['attendance', 'attend', 'present', 'present today', 'status'],
    'notifications': ['notification', 'notify', 'message', 'update', 'news'],
    'help': ['help', 'assist', 'support', 'information', 'how to', 'guide', 'what can you do'],
    'greeting': ['hello', 'hi', 'hey', 'good morning', 'good evening', 'good afternoon'],
    'thanks': ['thank', 'thanks', 'appreciate', 'thank you'],
}

def fuzzy_match_intent(user_text, threshold=70):
    """
    Match user text to intents using fuzzy matching
    
    Args:
        user_text (str): User message
        threshold (int): Minimum match score
        
    Returns:
        str: Matched intent or 'unknown'
    """
    user_text = user_text.lower().strip()
    best_intent = 'unknown'
    best_score = 0
    
    for intent, keywords in INTENTS.items():
        for keyword in keywords:
            score = fuzz.token_set_ratio(user_text, keyword)
            if score > best_score:
                best_score = score
                best_intent = intent
    
    return best_intent if best_score >= threshold else 'unknown'

def extract_keywords(text):
    """
    Extract important keywords from user message
    
    Args:
        text (str): User message
        
    Returns:
        list: List of keywords
    """
    # Simple keyword extraction - can be enhanced with NLTK
    words = text.lower().split()
    stop_words = {'the', 'a', 'is', 'are', 'to', 'of', 'and', 'or', 'in', 'on', 'at', 'for', 'by'}
    keywords = [w for w in words if w not in stop_words and len(w) > 2]
    return keywords

def count_complaints_today(complaints_file='complaints.json'):
    """
    Count complaints from today
    
    Args:
        complaints_file (str): Path to complaints JSON
        
    Returns:
        int: Number of complaints today
    """
    try:
        with open(complaints_file, 'r') as f:
            complaints = json.load(f)
        
        today = datetime.now().strftime('%Y-%m-%d')
        count = sum(1 for c in complaints if c.get('timestamp', '')[:10] == today)
        return count
    except:
        return 0

def get_complaint_stats(complaints_file='complaints.json'):
    """
    Get overall complaint statistics
    
    Args:
        complaints_file (str): Path to complaints JSON
        
    Returns:
        dict: Statistics dictionary
    """
    try:
        with open(complaints_file, 'r') as f:
            complaints = json.load(f)
        
        sentiments = {}
        categories = {}
        
        for complaint in complaints:
            # Count sentiments
            sentiment = complaint.get('sentiment', 'Unknown')
            sentiments[sentiment] = sentiments.get(sentiment, 0) + 1
            
            # Count categories
            category = complaint.get('category', 'Other')
            categories[category] = categories.get(category, 0) + 1
        
        return {
            'total': len(complaints),
            'sentiments': sentiments,
            'categories': categories
        }
    except:
        return {'total': 0, 'sentiments': {}, 'categories': {}}

def get_most_common_complaint_category(complaints_file='complaints.json'):
    """
    Get the most common complaint category
    
    Args:
        complaints_file (str): Path to complaints JSON
        
    Returns:
        dict: Category and count
    """
    stats = get_complaint_stats(complaints_file)
    if stats['categories']:
        most_common = max(stats['categories'].items(), key=lambda x: x[1])
        return {'category': most_common[0], 'count': most_common[1]}
    return {'category': 'Unknown', 'count': 0}

def count_active_polls(polls_file='polls.json'):
    """
    Count active polls
    
    Args:
        polls_file (str): Path to polls JSON
        
    Returns:
        int: Number of active polls
    """
    try:
        with open(polls_file, 'r') as f:
            polls = json.load(f)
        return len(polls)
    except:
        return 0

def get_total_votes(votes_file='votes.json'):
    """
    Get total number of votes cast
    
    Args:
        votes_file (str): Path to votes JSON
        
    Returns:
        int: Total vote count
    """
    try:
        with open(votes_file, 'r') as f:
            votes = json.load(f)

        # Support multiple storage formats:
        # - list of vote objects -> return len(list)
        # - dict mapping user_id -> {dish: True, ...} -> sum of all values
        # - dict mapping dish -> {votes: int, voters: [...] } -> sum of votes
        if isinstance(votes, list):
            return len(votes)
        if isinstance(votes, dict):
            # If values are dicts with boolean flags per user
            total = 0
            for v in votes.values():
                if isinstance(v, dict):
                    # case: user_votes mapping user -> {dish: True}
                    # or polls mapping dish -> {votes: int, voters: [...]}
                    if 'votes' in v and isinstance(v.get('votes'), int):
                        total += v.get('votes', 0)
                    else:
                        # count how many dishes/users entries
                        total += len(v)
                else:
                    # fallback: count as single vote
                    total += 1
            return total

        return 0
    except:
        return 0

def count_students(users_file='users.json'):
    """
    Count total students
    
    Args:
        users_file (str): Path to users JSON
        
    Returns:
        int: Number of students
    """
    try:
        with open(users_file, 'r') as f:
            users_data = json.load(f)
        
        # Count only students (users.json is a dictionary with user_id as key)
        if isinstance(users_data, dict):
            students = [user for user in users_data.values() if user.get('role', '').lower() == 'student']
        else:
            students = [u for u in users_data if u.get('role', '').lower() == 'student']
        
        return len(students)
    except:
        return 0

def get_poll_winner(polls_file='polls.json', votes_file='votes.json'):
    """
    Get the poll with most votes
    
    Args:
        polls_file (str): Path to polls JSON
        votes_file (str): Path to votes JSON
        
    Returns:
        dict: Poll info and vote count
    """
    try:
        # Prefer polls file if it contains vote counts
        if Path(polls_file).exists():
            with open(polls_file, 'r') as f:
                polls = json.load(f)
            # polls expected format: {dish_name: {'votes': int, 'voters': [...]}}
            if isinstance(polls, dict) and polls:
                best = None
                best_votes = 0
                for k, v in polls.items():
                    if isinstance(v, dict) and 'votes' in v:
                        cnt = int(v.get('votes', 0))
                    elif isinstance(v, dict) and 'voters' in v:
                        cnt = len(v.get('voters', []))
                    else:
                        # fallback: if value is int
                        try:
                            cnt = int(v)
                        except:
                            cnt = 0
                    if cnt > best_votes:
                        best_votes = cnt
                        best = k
                return {'poll_id': best, 'votes': best_votes}

        # Fallback: check votes file (list or dict)
        if Path(votes_file).exists():
            with open(votes_file, 'r') as f:
                votes = json.load(f)

            # If it's a list of vote objects with poll_id
            if isinstance(votes, list):
                poll_counts = {}
                for vote in votes:
                    poll_id = vote.get('poll_id')
                    poll_counts[poll_id] = poll_counts.get(poll_id, 0) + 1
                if poll_counts:
                    winner_id = max(poll_counts.items(), key=lambda x: x[1])
                    return {'poll_id': winner_id[0], 'votes': winner_id[1]}

            # If it's a dict of user_votes mapping user -> {dish: True}
            if isinstance(votes, dict):
                counts = {}
                for user_votes in votes.values():
                    if isinstance(user_votes, dict):
                        for dish in user_votes.keys():
                            counts[dish] = counts.get(dish, 0) + 1
                if counts:
                    winner = max(counts.items(), key=lambda x: x[1])
                    return {'poll_id': winner[0], 'votes': winner[1]}

        return {'poll_id': None, 'votes': 0}
    except:
        return {'poll_id': None, 'votes': 0}

def validate_message(text, min_length=2):
    """
    Validate user message
    
    Args:
        text (str): User message
        min_length (int): Minimum message length
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not text or len(text.strip()) < min_length:
        return False, "Message too short. Please provide more details."
    
    if len(text) > 1000:
        return False, "Message too long. Please keep it under 1000 characters."
    
    return True, None

import json, joblib

# Load models
sentiment_model = joblib.load('models/sentiment_model.pkl')
sentiment_vectorizer = joblib.load('models/sentiment_vectorizer.pkl')
category_model = joblib.load('models/category_model.pkl')
category_vectorizer = joblib.load('models/category_vectorizer.pkl')

with open('complaints.json', 'r') as f:
    complaints = json.load(f)

for c in complaints:
    if 'sentiment' not in c or 'category' not in c:
        text = c.get('description', c.get('text', ''))
        if text:
            c['sentiment'] = sentiment_model.predict(sentiment_vectorizer.transform([text]))[0]
            c['category'] = category_model.predict(category_vectorizer.transform([text]))[0]
        else:
            c['sentiment'] = 'Neutral'
            c['category'] = 'Other'

with open('complaints.json', 'w') as f:
    json.dump(complaints, f, indent=2)

print('Updated complaints:')
for c in complaints:
    print(f"  {c['user_name']}: sentiment={c.get('sentiment','?')}, category={c.get('category','?')}")
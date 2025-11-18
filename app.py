# app.py - Final Public Practice Portal (No Admin Login, Only Quiz Logic)

from flask import Flask, render_template, request, redirect, url_for, jsonify, session
import sqlite3
import os
import datetime
import random
from functools import wraps

# --- कॉन्फ़िगरेशन ---
DB_FILE = 'ccc_practice.db'
SECRET_KEY = 'ccc_secret_key_final_version' # इसे ज़रूर बदलें

app = Flask(__name__)
app.secret_key = SECRET_KEY

# ---------- DB हेल्पर ----------
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# ---------- मुख्य पेज (Routes) ----------
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/take/<int:quiz_id>')
def take_quiz(quiz_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT title FROM quizzes WHERE id=?', (quiz_id,))
    quiz = c.fetchone()
    conn.close()
    if not quiz:
        return "Quiz not found", 404
    return render_template('take_quiz.html', quiz_id=quiz_id, quiz_title=quiz['title'])

@app.route('/about')
def about():
    return render_template('about.html')


# ---------- API एंडपॉइंट्स ----------

@app.route('/api/quizzes')
def api_quizzes():
    # Filter by category (Multi-course logic)
    category = request.args.get('category')
    
    conn = get_db()
    c = conn.cursor()
    
    if category:
        c.execute('SELECT id, title, description FROM quizzes WHERE category = ? ORDER BY id', (category,))
    else:
        # Default: return all categories for flexibility
        c.execute('SELECT id, title, description, category FROM quizzes ORDER BY category, id')
        
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({'quizzes': rows})


@app.route('/api/quiz_details/<int:quiz_id>')
def api_quiz_details(quiz_id):
    conn = get_db()
    c = conn.cursor()
    
    # Get questions
    c.execute('SELECT id, question, option0, option1, option2, option3, correct FROM questions WHERE quiz_id=?', (quiz_id,))
    rows = c.fetchall()
    conn.close()
    
    if not rows:
        return jsonify({'ok': False, 'error': 'No questions found'}), 404

    qlist = []
    for r in rows:
        qlist.append({
            'id': r['id'], 
            'question': r['question'], 
            'options': [r['option0'], r['option1'], r['option2'], r['option3']],
            'correct': r['correct'] 
        })
    
    random.shuffle(qlist)
    return jsonify({'ok': True, 'questions': qlist})


@app.route('/api/submit_practice', methods=['POST'])
def api_submit_practice():
    # Scoring logic remains the same (Anonymous)
    data = request.json
    quiz_id = data.get('quiz_id')
    answers = data.get('answers', {}) 
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, correct FROM questions WHERE quiz_id=?', (quiz_id,))
    rows = c.fetchall()
    qmap = {r['id']: r['correct'] for r in rows}
    total = len(rows)
    score = 0
    
    for qid_str, sel in answers.items():
        try:
            qid = int(qid_str)
            if qmap.get(qid) == int(sel):
                score += 1
        except:
            pass
            
    percent = round((score/total)*100, 2) if total > 0 else 0
    
    # Log attempt for analytics
    c.execute('INSERT INTO attempts (student_name, quiz_id, score, total, percentage, taken_at) VALUES (?,?,?,?,?,?)',
              ("Anonymous Practice", quiz_id, score, total, percent, datetime.datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    return jsonify({'ok': True, 'score': score, 'total': total, 'percent': percent})

if __name__ == '__main__':
    app.run(debug=True)
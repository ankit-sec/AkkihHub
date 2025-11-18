# init_db.py - Multi-Course Database Setup

import sqlite3
import os
import datetime

DB_FILE = 'ccc_practice.db'

# पुराने DB को हटाकर फ्रेश स्टार्ट करें
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)
    print("Purana database hata diya gaya. Naya setup shuru...")

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

# --- Tables ---
# Note: 'quizzes' table me ab 'category' column add kiya hai
c.execute('''CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL,  -- New Column: CCC, DCA, ADCA, OLEVEL
    created_at TEXT NOT NULL
)''')

c.execute('''CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    option0 TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    correct INTEGER,
    FOREIGN KEY(quiz_id) REFERENCES quizzes(id)
)''')

c.execute('''CREATE TABLE IF NOT EXISTS attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT, 
    quiz_id INTEGER NOT NULL,
    score INTEGER,
    total INTEGER,
    percentage REAL,
    taken_at TEXT
)''')

# --- Content for All Courses ---
all_courses = {
    "CCC": [
        ("CCC Chapter 1: Introduction to Computer", "History, Generations, Memory", 
         [("Computer ka dimaag kise kahte hai?", ["Monitor", "CPU", "Mouse", "UPS"], 1),
          ("1 KB kiske barabar hai?", ["1000 Bytes", "1024 Bytes", "1024 MB", "1000 Bits"], 1)]),
        ("CCC Chapter 2: Operating Systems", "Windows, Linux, Ubuntu",
         [("Linux kya hai?", ["Browser", "OS", "Game", "Hardware"], 1)])
    ],
    
    "DCA": [
        ("DCA Sem 1: PC Packages", "MS Word, Excel, PowerPoint",
         [("MS Word me default extension kya hai?", [".txt", ".docx", ".ppt", ".xls"], 1),
          ("Undo ki shortcut key kya hai?", ["Ctrl+Z", "Ctrl+Y", "Ctrl+C", "Ctrl+X"], 0)]),
        ("DCA Sem 2: Database Using Access", "Tables, Queries, Forms",
         [("DBMS ka pura naam kya hai?", ["Data Base Mgt System", "Database Manage System", "Database Management System", "None"], 2)])
    ],

    "ADCA": [
        ("ADCA: Advanced Excel", "VLOOKUP, HLOOKUP, Pivot Table",
         [("Excel me formula kis se shuru hota hai?", ["#", "@", "=", "$"], 2)]),
        ("ADCA: Graphic Design (Photoshop)", "Layers, Tools, Editing",
         [("Photoshop ka extension kya hai?", [".psd", ".cdr", ".ai", ".jpg"], 0)]),
        ("ADCA: Tally Prime", "Accounting, Vouchers, GST",
         [("Tally me 'Receipt Voucher' ki key kya hai?", ["F4", "F5", "F6", "F8"], 2)])
    ],

    "OLEVEL": [
        ("M1-R5: IT Tools & Network Basics", "Computer Basics, LibreOffice",
         [("LibreOffice Writer ka extension kya hai?", [".odt", ".docx", ".txt", ".rtf"], 0)]),
        ("M2-R5: Web Designing & Publishing", "HTML, CSS, JS, Angular",
         [("HTML tag kis bracket me hote hai?", ["{}", "[]", "<>", "()"], 2),
          ("CSS ka pura naam kya hai?", ["Cascading Style Sheet", "Creative Style Sheet", "Computer Style Sheet", "None"], 0)]),
        ("M3-R5: Programming in Python", "Variables, Loops, Functions",
         [("Python me output ke liye kaunsa function use hota hai?", ["cin>>", "printf()", "print()", "cout<<"], 2)]),
        ("M4-R5: IoT (Internet of Things)", "Sensors, Arduino, Protocols",
         [("Arduino UNO me microcontroller kaunsa hota hai?", ["ATmega328P", "Intel i7", "Raspberry Pi", "None"], 0)])
    ]
}

# --- Data Insert karna ---
now = datetime.datetime.now().isoformat()

print("Courses add kiye ja rahe hai...")

for category, chapters in all_courses.items():
    print(f"-> Adding {category}...")
    for title, desc, questions in chapters:
        # 1. Quiz create karein (Category ke sath)
        c.execute('INSERT INTO quizzes (title, description, category, created_at) VALUES (?,?,?,?)', 
                  (title, desc, category, now))
        quiz_id = c.lastrowid
        
        # 2. Questions add karein
        for q_text, opts, ans in questions:
            c.execute('''INSERT INTO questions (quiz_id, question, option0, option1, option2, option3, correct) 
                         VALUES (?,?,?,?,?,?,?)''',
                      (quiz_id, q_text, opts[0], opts[1], opts[2], opts[3], ans))

conn.commit()
conn.close()
print("\nSuccess! CCC, DCA, ADCA, aur O Level ka data set ho gaya.")
print("Ab 'python app.py' run karein.")
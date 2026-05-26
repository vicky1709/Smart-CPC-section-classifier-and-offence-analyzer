import streamlit as st
import pickle
import re
import pandas as pd
import sqlite3
import hashlib
import streamlit.components.v1 as components

st.set_page_config(page_title="CPC Section Predictor", page_icon="⚖️", layout="wide")

# -------------------------------------------------
# Database Initialization
# -------------------------------------------------
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            complaint TEXT NOT NULL,
            predicted_section TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (username) REFERENCES users (username)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# -------------------------------------------------
# Load Model
# -------------------------------------------------
@st.cache(allow_output_mutation=True)
def load_model():
    try:
        with open("legal_model_ultra_high_accuracy.pkl", "rb") as f:
            data = pickle.load(f)
        return data
    except:
        return None

data = load_model()

if data is not None:
    model = data["model"]
    tfidf = data["tfidf"]
    label_encoder = data["label_encoder"]
    df = data["df"]
else:
    model = None
    tfidf = None
    label_encoder = None
    df = pd.DataFrame()

# -------------------------------------------------
# Text Cleaning
# -------------------------------------------------
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# -------------------------------------------------
# Login / Sign Up Page
# -------------------------------------------------
def login():

    st.title("🔐 CPC Section Analyzer")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        st.subheader("Login")
        
        with st.form("login_form", clear_on_submit=False):
            login_username = st.text_input("Username", key="login_user")
            login_password = st.text_input("Password", type="password", key="login_pass")
            submit_login = st.form_submit_button("Login")

        if submit_login:
            if login_username and login_password:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                c.execute('SELECT password FROM users WHERE username=?', (login_username,))
                result = c.fetchone()
                conn.close()

                if result and result[0] == hash_password(login_password):
                    st.session_state.logged_in = True
                    st.session_state.username = login_username
                    st.success("Login Successful")
                    st.rerun() if hasattr(st, "rerun") else st.experimental_rerun()
                elif login_username == "admin" and login_password == "admin123":
                    # Fallback default admin
                    st.session_state.logged_in = True
                    st.session_state.username = "admin"
                    st.success("Login Successful")
                    st.rerun() if hasattr(st, "rerun") else st.experimental_rerun()
                else:
                    st.error("Invalid Username or Password")
            else:
                st.warning("Please enter both username and password")

    with tab2:
        st.subheader("Sign Up")
        
        with st.form("signup_form", clear_on_submit=True):
            signup_username = st.text_input("New Username", key="signup_user")
            signup_password = st.text_input("New Password", type="password", key="signup_pass")
            submit_signup = st.form_submit_button("Sign Up")

        if submit_signup:
            if signup_username and signup_password:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                try:
                    c.execute('INSERT INTO users (username, password) VALUES (?, ?)', 
                              (signup_username, hash_password(signup_password)))
                    conn.commit()
                    st.success("Account created successfully! You can now log in.")
                except sqlite3.IntegrityError:
                    st.error("Username already exists. Please choose a different one.")
                finally:
                    conn.close()
            else:
                st.warning("Please enter both username and password")

    # Add custom JS to handle Enter key navigation resilient to Streamlit unmounting
    components.html(
        """
        <script>
        const doc = window.parent.document;
        
        // Remove existing listener if any to avoid duplicates on re-render
        if (doc.enterKeyListener) {
            doc.removeEventListener('keydown', doc.enterKeyListener);
        }
        
        doc.enterKeyListener = function(event) {
            if (event.key === 'Enter') {
                const activeObj = doc.activeElement;
                
                if (activeObj && activeObj.tagName === 'INPUT' && (activeObj.type === 'text' || activeObj.type === 'password')) {
                    const form = activeObj.closest('[data-testid="stForm"]');
                    
                    if (form) {
                        const inputs = Array.from(form.querySelectorAll('input[type="text"], input[type="password"]'));
                        const index = inputs.indexOf(activeObj);
                        
                        // Username field (first input)
                        if (index === 0 && inputs.length > 1) {
                            event.preventDefault();
                            inputs[1].focus();
                        } 
                        // Password field (last input)
                        else if (index === inputs.length - 1) {
                            event.preventDefault();
                            const submitContainer = form.querySelector('[data-testid="stFormSubmitButton"]');
                            const submitBtn = submitContainer ? submitContainer.querySelector('button') : form.querySelector('button');
                            if (submitBtn) {
                                submitBtn.click();
                            }
                        }
                    }
                }
            }
        };
        
        doc.addEventListener('keydown', doc.enterKeyListener);
        </script>
        """,
        height=0, width=0,
    )

# -------------------------------------------------
# Main App
# -------------------------------------------------
def main_app():

    menu = st.radio(
        "\u200B",
        ["Home", "Analyse Case", "Prediction History", "About Project", "Logout"],
        horizontal=True
    )
    
    st.write("---")

    # -------------------------
    # Home
    # -------------------------
    if menu == "Home":

        st.title("⚖ CPC / Legal Section Predictor")

        st.info(
            "Enter your complaint and the system will predict the most relevant CPC Section."
        )

    # -------------------------
    # Analyse Case
    # -------------------------
    elif menu == "Analyse Case":

        st.header("📝 Case / Complaint Analysis")

        complaint = st.text_area("Enter Complaint", height=200)

        if st.button("🔍 Analyze Complaint"):

            if complaint.strip() == "":
                st.warning("Please enter complaint text.")
                return

            if model is None:
                st.error("Model file not found.")
                return

            cleaned = clean_text(complaint)

            vector = tfidf.transform([cleaned])

            pred = model.predict(vector)

            section = label_encoder.inverse_transform(pred)[0]

            st.success("Analysis Completed")

            st.subheader("Prediction Result")

            st.write(f"### 📌 Section Number: **{section}**")

            if not df.empty and "Section_Number" in df.columns:

                row = df[df["Section_Number"] == section]

                if not row.empty:

                    row = row.iloc[0]

                    if "Section_Name" in row:
                        st.write(f"**Section Name:** {row['Section_Name']}")

                    if "Explanation" in row:
                        st.write(f"**Explanation:** {row['Explanation']}")

                    if "Remedies_Outcome" in row:
                        st.write(f"**Remedies:** {row['Remedies_Outcome']}")

                    if "Jurisdiction" in row:
                        st.write(f"**Jurisdiction:** {row['Jurisdiction']}")

                    if "Filing_Procedure" in row:
                        st.write(f"**Filing Procedure:** {row['Filing_Procedure']}")

                    if "Filing_Documents" in row:
                        st.write(f"**Filing Documents:** {row['Filing_Documents']}")

                    if "Related_Sections" in row:
                        st.write(f"**Related Sections:** {row['Related_Sections']}")

                    if "Typical_Case_Type" in row:
                        st.write(f"**Typical Case Type:** {row['Typical_Case_Type']}")

                    if "Notes_Comments" in row:
                        st.write(f"**Notes:** {row['Notes_Comments']}")

                else:
                    st.warning("Section details not found.")

            # Save history to Database
            if "username" in st.session_state:
                conn = sqlite3.connect('users.db')
                c = conn.cursor()
                c.execute('INSERT INTO history (username, complaint, predicted_section) VALUES (?, ?, ?)',
                          (st.session_state.username, complaint, section))
                conn.commit()
                conn.close()

    # -------------------------
    # Prediction History
    # -------------------------
    elif menu == "Prediction History":

        st.header("📊 Prediction History")

        if "username" in st.session_state:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute('SELECT complaint, predicted_section, timestamp FROM history WHERE username=? ORDER BY timestamp DESC', 
                      (st.session_state.username,))
            user_history = c.fetchall()
            conn.close()

            if user_history and len(user_history) > 0:
                for i, row in enumerate(user_history):
                    complaint_text = row[0]
                    predicted_sec = row[1]
                    timestamp = row[2]
                    
                    complaint_snippet = complaint_text[:60] + "..." if len(complaint_text) > 60 else complaint_text
                    
                    with st.expander(f"Prediction {len(user_history) - i}: {predicted_sec} - {complaint_snippet}"):
                        st.write(f"**Section Predicted:** {predicted_sec}")
                        st.write(f"**Date:** {timestamp}")
                        st.write(f"**Full Complaint Document:**")
                        st.info(complaint_text)
            else:
                st.info("No predictions yet.")
        else:
            st.warning("Please log in to view history.")

    # -------------------------
    # About
    # -------------------------
    elif menu == "About Project":

        st.title("📘 Project Information")

        st.write(
            """
CPC Section & Offence Analyzer is an AI based legal assistant that predicts
the relevant Civil Procedure Code section from user complaints using
Natural Language Processing and Machine Learning.
"""
        )

        st.subheader("Technology Used")

        st.write("• Machine Learning Model")
        st.write("• TF-IDF Vectorization")
        st.write("• Streamlit Web App")
        st.write("• Python NLP")

        st.subheader("Developer")

        st.write("Rajavignesh J, Sasikumar M, Vimal G")
        st.write("B.Tech CSE - Data Science & Artificial Intelligence")
        st.write("Final Year Project - 2026")

    # -------------------------
    # Logout
    # -------------------------
    elif menu == "Logout":

        st.session_state.logged_in = False
        st.success("Logged out successfully")
        st.rerun() if hasattr(st, "rerun") else st.experimental_rerun()

# -------------------------------------------------
# Controller
# -------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    main_app()
else:
    login()
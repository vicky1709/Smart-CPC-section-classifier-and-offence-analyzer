# ⚖️ CPC Section & Offence Analyzer

An AI-powered legal assistant that predicts the relevant **Civil Procedure Code (CPC) Section** from user-submitted complaints using Natural Language Processing (NLP) and Machine Learning.

---

## 📌 Project Overview

This web application helps users identify the applicable CPC section for a given legal complaint. By entering a complaint description, the system analyzes the text and predicts the most relevant CPC section — along with its explanation, remedies, jurisdiction, filing procedure, and related documents.

**Developed by:**
- Rajavignesh J
- Sasikumar M
- Vimal G

> B.Tech CSE – Data Science & Artificial Intelligence | Final Year Project – 2026

---

## 🗂️ Project Structure

```
CPC/
├── app.py                              # Main Streamlit web application
├── train_model.py                      # Model training script
├── dataset2_with_cases.xlsx            # Dataset with CPC sections and case descriptions
├── legal_model_ultra_high_accuracy.pkl # Trained ML model (pickle file)
└── users.db                            # SQLite database for user accounts & history
```

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| Scikit-learn | Machine learning (LinearSVC) |
| TF-IDF Vectorizer | Text feature extraction |
| SQLite | User authentication & prediction history |
| Pandas | Data manipulation |
| Pickle | Model serialization |

---

## ⚙️ Prerequisites

Make sure you have **Python 3.9+** installed.

Install required dependencies:

```bash
pip install streamlit scikit-learn pandas openpyxl
```

---

## 🚀 How to Run the Application

### Step 1 – Clone or Extract the Project

Extract the `CPC.zip` file to a folder on your computer.

```
CPC/
├── app.py
├── dataset2_with_cases.xlsx
├── legal_model_ultra_high_accuracy.pkl
├── train_model.py
└── users.db
```

### Step 2 – Navigate to the Project Folder

```bash
cd path/to/CPC
```

### Step 3 – Run the Streamlit App

```bash
streamlit run app.py
```

### Step 4 – Open in Browser

After running, Streamlit will display a local URL. Open it in your browser:

```
http://localhost:8501
```

---

## 🔐 Login & Sign Up

When you open the app, you will see a **Login / Sign Up** page.

- **Sign Up** – Create a new account with a username and password.
- **Login** – Log in with your registered credentials.

> **Default Admin Account:**
> - Username: `admin`
> - Password: `admin123`

---

## 🖥️ Application Features

### 1. 🏠 Home
- Welcome screen with a brief description of the tool.

### 2. 📝 Analyse Case
- Enter a complaint or case description in the text box.
- Click **"Analyze Complaint"** to get the prediction.
- The app will display:
  - **Predicted CPC Section Number**
  - Section Name
  - Explanation of the section
  - Remedies / Outcome
  - Jurisdiction
  - Filing Procedure
  - Required Filing Documents
  - Related Sections
  - Typical Case Type
  - Notes & Comments

### 3. 📊 Prediction History
- View all your past complaint analyses.
- Each entry shows the predicted section, date, and full complaint text.

### 4. 📘 About Project
- Information about the project, technology stack, and developers.

### 5. 🚪 Logout
- Securely log out of your account.

---

## 🤖 How the Model Works

1. **Text Cleaning** – The complaint text is cleaned (lowercased, URLs and special characters removed).
2. **TF-IDF Vectorization** – The cleaned text is converted into a numerical feature vector using TF-IDF (up to 30,000 features, unigrams to trigrams).
3. **LinearSVC Prediction** – A trained Linear Support Vector Classifier predicts the most relevant CPC section.
4. **Label Decoding** – The predicted label is decoded back to the actual CPC section number using a LabelEncoder.

---

## 🏋️ Retraining the Model (Optional)

If you want to retrain the model with updated data:

### Step 1 – Update the Dataset

Edit `dataset2_with_cases.xlsx` with new case descriptions and section numbers.

### Step 2 – Update the Dataset Path in `train_model.py`

Open `train_model.py` and update line 10:

```python
df = pd.read_excel("dataset2_with_cases.xlsx")  # Use relative path
```

### Step 3 – Run the Training Script

```bash
python train_model.py
```

This will:
- Train a new LinearSVC model on your dataset
- Print the model accuracy in the terminal
- Save the new model as `legal_model_ultra_high_accuracy.pkl`

### Step 4 – Restart the App

```bash
streamlit run app.py
```

---

## 🗄️ Database Details

The app uses a local **SQLite database** (`users.db`) with two tables:

| Table | Columns | Purpose |
|---|---|---|
| `users` | username, password (SHA-256 hashed) | User authentication |
| `history` | id, username, complaint, predicted_section, timestamp | Prediction history |

The database is automatically created on first run.

---

## ⚠️ Common Issues & Fixes

| Issue | Fix |
|---|---|
| `Model file not found` error | Make sure `legal_model_ultra_high_accuracy.pkl` is in the same folder as `app.py` |
| `ModuleNotFoundError` | Run `pip install streamlit scikit-learn pandas openpyxl` |
| App not opening in browser | Manually open `http://localhost:8501` |
| `@st.cache` deprecation warning | Update to `@st.cache_resource` for Streamlit v1.18+ |
| Login not working | Use default admin credentials: `admin` / `admin123` |

---

## 📄 License

This project is developed for academic purposes as part of a Final Year B.Tech project. Not intended for commercial use.

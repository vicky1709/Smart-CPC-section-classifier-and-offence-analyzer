import pandas as pd
import pickle
import re

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score

# 1️⃣ Load Dataset
df = pd.read_excel(r"D:\my projects\cpc\5\dataset2_with_cases.xlsx")
df.fillna("", inplace=True)

# 2️⃣ Text Cleaning
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

df["clean_statement"] = df["Statement (Complaint / Case Description)"].apply(clean_text)

# 3️⃣ Encode Section Number
label_encoder = LabelEncoder()
df["Section_Encoded"] = label_encoder.fit_transform(df["Section_Number"])

# Filter classes with only one sample
class_counts = df['Section_Encoded'].value_counts()
single_sample_classes = class_counts[class_counts == 1].index
df_filtered = df[~df['Section_Encoded'].isin(single_sample_classes)].copy()

# 4️⃣ X and y
X = df_filtered["clean_statement"]
y = df_filtered["Section_Encoded"]

# 5️⃣ TF-IDF
tfidf = TfidfVectorizer(
    stop_words="english",
    max_features=30000,
    ngram_range=(1, 3),
    min_df=1,
    sublinear_tf=True
)

X_tfidf = tfidf.fit_transform(X)

# 6️⃣ Split
X_train, X_test, y_train, y_test = train_test_split(
    X_tfidf, y, test_size=0.2, random_state=42, stratify=y
)

# 7️⃣ Train Model
model = LinearSVC(class_weight="balanced", C=2.0, max_iter=5000)
model.fit(X_train, y_train)

# 8️⃣ Accuracy
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print("\n🔥 HIGH ACCURACY:", round(accuracy * 100, 2), "%")

# 9️⃣ Save model + tfidf + encoder + df
with open("legal_model_ultra_high_accuracy.pkl", "wb") as f:
    pickle.dump({
        "model": model,
        "tfidf": tfidf,
        "label_encoder": label_encoder,
        "df": df   # ✅ needed in streamlit to fetch explanation
    }, f)

print("✅ Model saved as legal_model_ultra_high_accuracy.pkl")

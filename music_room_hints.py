# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import time
import requests
from io import BytesIO

# --- הגדרת תצורת העמוד ---
st.set_page_config(page_title="משחק בריחה - המוזיקה שלנו", page_icon="🎵", layout="centered")

# --- הגדרות עיצוב RTL (מימין לשמאל) ---
st.markdown("""
    <style>
    /* יישור האפליקציה כולה */
    body, .stApp, [data-testid="stAppViewContainer"] {
        direction: RTL !important;
        text-align: right !important;
        background-color: white;
    }
    /* יישור טקסטים, כותרות ורשימות */
    h1, h2, h3, h4, h5, h6, p, label, blockquote, div {
        direction: RTL !important;
        text-align: right !important;
    }
    /* התאמת כפתורים ליישור ימין קבוע */
    .stButton>button {
        width: 100%;
        font-size: 18px !important;
        padding: 10px !important;
        direction: RTL !important;
        text-align: center !important; /* שהטקסט בתוך הכפתור יהיה באמצע, אבל הכפתור יתנהג ימין */
    }
    /* יישור בלוקים של תמונות לימין */
    [data-testid="stImage"] {
        direction: RTL !important;
        text-align: right !important;
        display: flex;
        justify-content: flex-start; /* מצמיד את התמונה/שועל לימין */
    }
    </style>
""", unsafe_allow_html=True)

# --- פונקציה לטעינת נתונים (תואמת לשרת ענן) ---
@st.cache_data
def load_data():
    """טוען את קובץ ה-Excel. הקובץ חייב להיות באותה תיקייה ב-GitHub."""
    file_path = "riddles.xlsx"
    try:
        df = pd.read_excel(file_path, header=None)
        return df
    except FileNotFoundError:
        st.error(f"שגיאה: קובץ האקסל 'riddles.xlsx' לא נמצא בתיקיית ה-GitHub.")
        return None
    except Exception as e:
        st.error(f"שגיאה בטעינת הנתונים: {e}")
        return None

# --- פונקציה לטעינת הלוגו מכתובת אינטרנט ---
def get_logo_from_url(url):
    """טוען תמונה מכתובת URL ומחזיר אותה כקובץ תמונה עבור streamlit."""
    try:
        response = requests.get(url)
        # ודא שהבקשה הצליחה
        response.raise_for_status()
        return BytesIO(response.content)
    except requests.exceptions.RequestException as e:
        st.error(f"שגיאה בטעינת הלוגו: {e}")
        return None

# --- טעינת נתונים ולוגו ---
df = load_data()

# כתובת URL ציבורית עבור השועל המקורי
from PIL import Image

logo_image = Image.open("logo.PNG")

# --- רשימת שמות החידות המדויקת ---
riddle_names = {
    1: "שירי ארץ ישראל שלי",
    2: "שירי ילדות",
    3: "החידה המשולשת",
    4: "שירים במספרים",
    5: "ערב שירי ירושלים במתחם",
    6: "ארוויזיון !Here I come",
    7: "איך שיר נולד?",
}

# --- ניהול מצב האפליקציה (Session State) ---
if "page" not in st.session_state:
    st.session_state.page = "home"
if "current_row" not in st.session_state:
    st.session_state.current_row = None
if "current_col" not in st.session_state:
    st.session_state.current_col = 2 # מתחיל מעמודה C
if "last_activity" not in st.session_state:
    st.session_state.last_activity = time.time()

# --- מנגנון הגבלת זמן (5 דקות ללא פעילות) ---
# מופעל רק כאשר נמצאים בתוך חידה
if st.session_state.page == "game":
    current_time = time.time()
    if current_time - st.session_state.last_activity > 5 * 60:
        st.session_state.page = "home"
        st.session_state.current_row = None
        st.rerun()
    else:
        st.session_state.last_activity = current_time

# --- פונקציות ניווט ---
def start_riddle(riddle_idx):
    st.session_state.current_row = riddle_idx
    st.session_state.current_col = 2  # מתחיל מעמודה C
    st.session_state.page = "game"
    st.session_state.last_activity = time.time()

def go_home():
    st.session_state.page = "home"
    st.session_state.current_row = None

def is_next_empty(col_idx):
    if df is None or col_idx >= len(df.columns):
        return True
    val = df.iloc[st.session_state.current_row, col_idx]
    return pd.isna(val) or str(val).strip() == ""

# --- תצוגת מסך הבית ---
if st.session_state.page == "home":
    st.title("משחק בריחה – המוזיקה שלנו")
    st.write("---")
    
    st.subheader("בחרו חידה כדי להתחיל:")
    
    # יצירת כפתורים מעוצבים לכל חידה
    for idx, name in riddle_names.items():
        if st.button(f"{idx}. {name}", key=f"riddle_{idx}"):
            start_riddle(idx)
            st.rerun()
            
    # הצגת לוגו בתחתית (טעינה מהכתובת הציבורית)
    st.write("---")
    if logo_image:
        st.image(logo_image, width=150)
    else:
        st.markdown("<p style='color:#d9381e; font-weight:bold; text-align:center;'>SEEK<br>יצאת. שמח.</p>", unsafe_allow_html=True)

# --- תצוגת מסך המשחק ---
elif st.session_state.page == "game" and df is not None:
    riddle_title = riddle_names.get(st.session_state.current_row, f"חידה {st.session_state.current_row}")
    st.title(riddle_title)
    st.write("---")
    
    # שליפת הערך מהאקסל
    cell_value = df.iloc[st.session_state.current_row, st.session_state.current_col]
    
    if pd.isna(cell_value) or str(cell_value).strip() == "":
        st.warning("הגעת לסוף השורה עבור חידה זו!")
        if st.button("חזרה לתפריט הראשי"):
            go_home()
            st.rerun()
    else:
        # הצגת תוכן הרמז/פתרון - כאן העברית תראה מושלם!
        st.markdown(f"### {cell_value}")
        st.write("---")
        
        # בדיקה האם השלב הבא הוא התא האחרון (הפתרון)
        next_col = st.session_state.current_col + 1
        if not is_next_empty(next_col) and is_next_empty(next_col + 1):
            # אם השלב הבא הוא הפתרון, נשאל לפני שמציגים אותו
            col1, col2 = st.columns(2)
            with col1:
                if st.button("רוצה לראות את הפתרון המלא?"):
                    st.session_state.current_col = next_col
                    st.session_state.last_activity = time.time()
                    st.rerun()
            with col2:
                if st.button("חזרה לתפריט ללא פתרון"):
                    go_home()
                    st.rerun()
        else:
            # שלב רגיל בדרך
            if is_next_empty(next_col):
                if st.button("סיום וחזרה לתפריט"):
                    go_home()
                    st.rerun()
            else:
                if st.button("הבא"):
                    st.session_state.current_col = next_col
                    st.session_state.last_activity = time.time()
                    st.rerun()
                    
    if st.button("⬅️ חזרה לתפריט הראשי", key="back_home_btn"):
        go_home()
        st.rerun()
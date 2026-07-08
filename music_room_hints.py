# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import os
import time

# הגדרת תצורת העמוד
st.set_page_config(page_title="משחק בריחה - המוזיקה שלנו", page_icon="🎵", layout="centered")

# הזרקת עיצוב CSS כדי להכריח את כל האתר לעבוד מימין לשמאל (RTL) בצורה מושלמת
st.markdown("""
    <style>
    body, .stApp {
        direction: RTL;
        text-align: right;
        background-color: white;
    }
    .stButton>button {
        width: 100%;
        font-size: 18px !important;
        padding: 10px !important;
        background-color: white !important;
        color: black !important;
        border: 1px solid #cccccc !important;
    }
    .stButton>button:hover {
        background-color: #f0f0f0 !important;
    }
    </style>
""", unsafe_allow_html=True)

# פונקציה לטעינת נתונים
@st.cache_data
def load_data():
    try:
        return pd.read_excel("riddles.xlsx", header=None)
    except Exception as e:
        st.error(f"שגיאה בקריאת קובץ האקסל: {e}")
        return None

df = load_data()

# רשימת שמות החידות המדויקת
riddle_names = {
    1: "שירי ארץ ישראל שלי",
    2: "שירי ילדות",
    3: "החידה המשולשת",
    4: "שירים במספרים",
    5: "ערב שירי ירושלים במתחם",
    6: "ארוויזיון !Here I come",
    7: "איך שיר נולד?",
}

# ניהול מצב האפליקציה (Session State)
if "page" not in st.session_state:
    st.session_state.page = "home"
if "current_row" not in st.session_state:
    st.session_state.current_row = None
if "current_col" not in st.session_state:
    st.session_state.current_col = 2
if "last_activity" not in st.session_state:
    st.session_state.last_activity = time.time()

# מנגנון הגבלת זמן (5 דקות ללא פעילות)
if st.session_state.page == "game":
    current_time = time.time()
    if current_time - st.session_state.last_activity > 5 * 60:
        st.session_state.page = "home"
        st.session_state.current_row = None
        st.rerun()
    else:
        st.session_state.last_activity = current_time

def start_riddle(riddle_idx):
    st.session_state.current_row = riddle_idx
    st.session_state.current_col = 2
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
    st.markdown("<h1 style='text-align: center; color: black;'>משחק בריחה - המוזיקה שלנו</h1>", unsafe_allow_html=True)
    st.write("")
    st.write("")
    
    # יצירת כפתורים ממורכזים לכל חידה
    for idx, name in riddle_names.items():
        if st.button(f"{idx}   {name}", key=f"riddle_{idx}"):
            start_riddle(idx)
            st.rerun()
            
    # הצגת לוגו בתחתית
    st.write("---")
    if os.path.exists("logo.png"):
        st.image("logo.png", width=150)
    else:
        st.markdown("<div style='text-align: center; color: #d9381e; font-weight: bold; font-size: 20px;'>SEEK<br><span style='font-size: 14px;'>יצאת. שמח.</span></div>", unsafe_allow_html=True)

# --- תצוגת מסך המשחק ---
elif st.session_state.page == "game" and df is not None:
    riddle_title = riddle_names.get(st.session_state.current_row, f"חידה {st.session_state.current_row}")
    st.markdown(f"<h1 style='text-align: center; color: black;'>{riddle_title}</h1>", unsafe_allow_html=True)
    st.write("---")
    
    cell_value = df.iloc[st.session_state.current_row, st.session_state.current_col]
    
    if pd.isna(cell_value) or str(cell_value).strip() == "":
        st.warning("הגעת לסוף השורה עבור חידה זו!")
        if st.button("חזרה לתפריט הראשי"):
            go_home()
            st.rerun()
    else:
        # הצגת תוכן התא (שימוש ב-st.info ששומר על סימני פיסוק תקינים בעברית)
        st.info(str(cell_value))
        st.write("")
        
        next_col = st.session_state.current_col + 1
        if not is_next_empty(next_col) and is_next_empty(next_col + 1):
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
            if is_next_empty(next_col):
                if st.button("סיום וחזרה לתפריט"):
                    go_home()
                    st.rerun()
            else:
                if st.button("הבא"):
                    st.session_state.current_col = next_col
                    st.session_state.last_activity = time.time()
                    st.rerun()
                    
    st.write("")
    if st.button("חזרה לתפריט הראשי", key="back_home_btn"):
        go_home()
        st.rerun()
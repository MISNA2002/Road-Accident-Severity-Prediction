import streamlit as st
import pandas as pd
import pickle
import base64
from datetime import datetime
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash

# Email sending function
def send_email(name, email, message):
    """
    Send an email using SMTP
    
    Args:
        name (str): Sender's name
        email (str): Sender's email address
        message (str): Message content
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        # Email configuration (replace with your actual SMTP settings)
        smtp_server = "smtp.gmail.com"
        smtp_port = 587  # TLS port
        sender_email = st.secrets["email"]["address"]
        sender_password = st.secrets["email"]["password"]


        # Create message
        email_message = MIMEMultipart()
        email_message['From'] = sender_email
        email_message['To'] = sender_email  # Sending to yourself
        email_message['Subject'] = f"New Contact Form Submission from {name}"

        # Email body
        body = f"""
        New message from Road Accident Severity Predictor Contact Form:

        Name: {name}
        Email: {email}

        Message:
        {message}
        """
        email_message.attach(MIMEText(body, 'plain'))

        # Create SMTP session
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()  # Enable security
            server.login(sender_email, sender_password)
            
            # Send email
            server.send_message(email_message)
        
        return True
    except Exception as e:
        st.error(f"Failed to send email: {str(e)}")
        return False

# Set page configuration
st.set_page_config(
    page_title="Road Accident Severity Predictor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database setup
conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
""")
conn.commit()

# User authentication functions
def register_user(username, password):
    hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
        conn.commit()
        return True
    except:
        return False

def authenticate_user(username, password):
    cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if user and check_password_hash(user[0], password):
        return True
    return False

# Initialize session states
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "Login"
if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []
if "prediction_made" not in st.session_state:
    st.session_state.prediction_made = False
if "prediction_result" not in st.session_state:
    st.session_state.prediction_result = None

# Navigation bar for non-logged in users
def display_nav_bar():
    st.markdown("<hr>", unsafe_allow_html=True)

# Set background image function
def set_bg(image_file):
    try:
        with open(image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        st.markdown(f"""
            <style>
                .stApp {{
                    background-image: url("data:image/png;base64,{encoded}");
                    background-size: cover;
                    background-position: center;
                    background-attachment: fixed;
                }}
            </style>
        """, unsafe_allow_html=True)
        return True
    except:
        return False

# Login page - UPDATED with "Create account" button NEXT TO the text
def login_page():
    display_nav_bar()
    
    st.markdown("<h1 style='text-align: center;'> Login</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
        
        if submit:
            if authenticate_user(username, password):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.page = "Home"
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")
        
        # "Create account" option NEXT TO the text using columns
        col_a, col_b = st.columns([0.6, 0.4])
        with col_a:
            st.markdown("<div style='text-align: right; padding-top: 8px;'>Don't have an account?</div>", unsafe_allow_html=True)
        with col_b:
            if st.button("Create an account"):
                st.session_state.page = "Register"
                st.rerun()

# Register page - UPDATED with "Login here" button NEXT TO the text
def register_page():
    display_nav_bar()
    
    st.markdown("<h1 style='text-align: center;'> Register</h1>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            submit = st.form_submit_button("Register")
            
        if submit:
            if not new_username or not new_password:
                st.error("Username and password are required")
            elif new_password != confirm_password:
                st.error("Passwords do not match")
            elif register_user(new_username, new_password):
                st.success("Registration successful! Please log in.")
                st.session_state.page = "Login"
                st.rerun()
            else:
                st.error("Username already taken. Try a different one.")
        
        # "Already have an account" option NEXT TO the text using columns
        col_a, col_b = st.columns([0.6, 0.4])
        with col_a:
            st.markdown("<div style='text-align: right; padding-top: 8px;'>Already have an account?</div>", unsafe_allow_html=True)
        with col_b:
            if st.button("Login here"):
                st.session_state.page = "Login"
                st.rerun()

# About page
def about_page():
    display_nav_bar()
    
    st.title("ℹ About Road Accident Severity Predictor")
    st.write("""
    This application uses machine learning to predict the severity of road accidents based on various features related to the 
    accident circumstances, vehicle types, and road conditions.
    
    ## Purpose
    The goal of this tool is to help transportation departments, safety officials, and researchers:
    - Identify key risk factors for severe accidents
    - Develop targeted interventions to reduce accident severity
    - Improve emergency response planning by understanding potential severity factors
    
    ## Model Information
    The prediction model was trained on historical accident data and can classify accidents into three severity categories:
    - Fatal: Accidents resulting in one or more deaths
    - Serious Injury: Accidents resulting in hospitalization or severe injuries
    - Slight Injury: Accidents resulting in minor injuries
    
    The model takes into account factors like driving experience, vehicle type, road and weather conditions, 
    and the cause of the accident to make its predictions.
    """)

# Contact page
def contact_page():
    display_nav_bar()
    
    st.title("📞 Contact Us")
    st.write("""
    Have questions or feedback about the Road Accident Severity Predictor? We'd love to hear from you!
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Send us a message")
        with st.form("contact_form", clear_on_submit=True):
            name = st.text_input("Name", key="contact_name")
            email = st.text_input("Email", key="contact_email")
            message = st.text_area("Message", key="contact_message")
            submit_button = st.form_submit_button("Send Message")
            
            if submit_button:
                # Validate inputs
                if not name or not email or not message:
                    st.error("Please fill in all fields")
                elif not "@" in email:
                    st.error("Please enter a valid email address")
                else:
                    # Attempt to send email
                    if send_email(name, email, message):
                        st.success("Your message has been sent successfully!")
                    else:
                        st.error("Failed to send message. Please try again later.")
            
    with col2:
        st.subheader("Contact Information")
        st.markdown("""
        Email: roadaccidentsseveritysystem@gmail.com
        
        ### Important Notes
        - Please ensure all fields are filled
        - We aim to respond within 2-3 business days
        - Your privacy is important to us
        """)

# Load trained model
MODEL_PATH = 'trained_model.pkl'

@st.cache_resource
def load_model():
    with open(MODEL_PATH, 'rb') as file:
        model = pickle.load(file)
    return model

try:
    model = load_model()
    model_loaded = True
except:
    model_loaded = False

# Define categorical mappings based on dataset
mappings = {
    "Driving_experience": {0: "1-2yr", 1: "Above 10yr", 2: "5-10yr", 3: "2-5yr", 4: "No Licence", 5: "Below 1yr", 6: "unknown"},
    "Type_of_vehicle": {0: "Automobile", 1: "Public (> 45 seats)", 2: "Lorry (41?100Q)", 3: "Public (13?45 seats)", 4: "Lorry (11?40Q)",
                          5: "Long lorry", 6: "Public (12 seats)", 7: "Taxi", 8: "Pick up upto 10Q", 9: "Stationwagen", 10: "Ridden horse",
                          11: "Other", 12: "Bajaj", 13: "Turbo", 14: "Motorcycle", 15: "Special vehicle", 16: "Bicycle"},
    "Lanes_or_Medians": {0: "Undivided Two way", 1: "other", 2: "Double carriageway (median)", 3: "One way",
                           4: "Two-way (divided with solid lines road marking)", 5: "Two-way (divided with broken lines road marking)", 6: "Unknown"},
    "Road_surface_conditions": {0: "Dry", 1: "Wet or damp", 2: "Snow", 3: "Flood over 3cm. deep"},
    "Light_conditions": {0: "Daylight", 1: "Darkness - lights lit", 2: "Darkness - no lighting", 3: "Darkness - lights unlit"},
    "Weather_conditions": {0: "Normal", 1: "Raining", 2: "Raining and Windy", 3: "Cloudy", 4: "Other", 5: "Windy", 6: "Snow", 7: "Unknown", 8: "Fog or mist"},
    "Type_of_collision": {0: "Collision with roadside-parked vehicles", 1: "Vehicle with vehicle collision", 2: "Collision with roadside objects",
                           3: "Collision with animals", 4: "Other", 5: "Rollover", 6: "Fall from vehicles", 7: "Collision with pedestrians",
                           8: "With Train", 9: "Unknown"},
    "Cause_of_accident": {0: "Moving Backward", 1: "Overtaking", 2: "Changing lane to the left", 3: "Changing lane to the right",
                           4: "Overloading", 5: "Other", 6: "No priority to vehicle", 7: "No priority to pedestrian", 8: "No distancing",
                           9: "Getting off the vehicle improperly", 10: "Improper parking", 11: "Overspeed", 12: "Driving carelessly",
                           13: "Driving at high speed", 14: "Driving to the left", 15: "Unknown", 16: "Overturning", 17: "Turnover",
                           18: "Driving under the influence of drugs", 19: "Drunk driving"}
}

# Target column decoding
severity_mapping = {
    0: "Fatal",
    1: "Serious Injury",
    2: "Slight Injury"
}

# Severity descriptions
severity_descriptions = {
    "Fatal": "The accident led to one or more deaths, making it the most severe classification.",
    "Serious Injury": "The accident caused severe injuries that required urgent medical attention and likely hospitalization.",
    "Slight Injury": "The accident resulted in minor injuries that may not require extensive medical treatment."
}

# Function to encode categorical features
def encode_features(inputs):
    for feature, mapping in mappings.items():
        if feature in inputs:
            reversed_mapping = {v: k for k, v in mapping.items()}
            inputs[feature] = reversed_mapping.get(inputs[feature], inputs[feature])
    return inputs
# Simple CSS for styling
st.markdown("""
<style>
    .prediction-box {
        padding: 20px;
        border-radius: 10px;
        margin-top: 20px;
        text-align: center;
    }
    .fatal {
        background-color: #FEE2E2;
        border: 2px solid #DC2626;
    }
    .serious_injury {
        background-color: #FEF3C7;
        border: 2px solid #F59E0B;
    }
    .slight_injury {
        background-color: #D1FAE5;
        border: 2px solid #10B981;
    }
    .navbar {
        display: flex;
        justify-content: space-between;
        padding: 10px;
        background-color: rgba(255, 255, 255, 0.8);
        border-radius: 5px;
        margin-bottom: 20px;
    }
    .logout-btn {
        position: absolute;
        top: 10px;
        right: 10px;
    }
    /* Updated styles for login/register forms */
    form {
        background-color: rgba(255, 255, 255, 0.8);
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    /* Style for account options */
    .account-option {
        text-align: center;
        margin-top: 10px;
        font-size: 0.9rem;
    }
    /* Compact prediction form */
    .compact-form .stSelectbox, .compact-form .stSlider {
        margin-bottom: 10px;
    }
    /* Custom styles for the account text and button alignment */
    .stButton > button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar for logged-in users
def show_sidebar():
    with st.sidebar:
        st.write(f"Logged in as: {st.session_state.username}")
        st.markdown("---")
        
        if st.button("Home", key="home_btn"):
            st.session_state.page = "Home"
            st.rerun()
        
        if st.button("Make Prediction", key="pred_btn"):
            st.session_state.page = "Prediction"
            st.rerun()
        
        if st.button("About", key="about_btn"):
            st.session_state.page = "About"
            st.rerun()
            
        if st.button("Contact", key="contact_btn"):
            st.session_state.page = "Contact"
            st.rerun()
        
        st.markdown("---")
        
        # Added logout button to sidebar below Contact
        if st.button("Logout", key="sidebar_logout_btn"):
            st.session_state.logged_in = False
            st.session_state.page = "Login"
            st.rerun()
        
        st.markdown("---")
        st.markdown("### Recent Predictions")
        
        if st.session_state.prediction_history:
            for i, (time, result) in enumerate(st.session_state.prediction_history[-5:]):
                if result == "Fatal":
                    emoji = "⚠"
                    color = "#DC2626"
                elif result == "Serious Injury":
                    emoji = "⚠"
                    color = "#F59E0B"
                else:
                    emoji = "ℹ"
                    color = "#10B981"
                
                st.markdown(f"""<div style='padding:5px;margin-bottom:5px;border-radius:5px;
                            background-color:rgba(255,255,255,0.7);'><span style='color:{color};
                            font-weight:bold;'>{emoji} {result}</span><br><small>{time}</small></div>""", unsafe_allow_html=True)
        else:
            st.markdown("<small>No predictions yet</small>", unsafe_allow_html=True)
# Home page
def home_page():
    # Try to set background image
    bg_set = set_bg("ROAD ACCIDENT.jpg")
    if not bg_set:
        st.warning("Background image not found. Please place an image file named 'ROAD ACCIDENT.jpg' in the app directory.")
    
    # DIRECT HTML approach for main header
    st.markdown("<h1 style='text-align:center; color:white; font-size:2.5rem;'>Road Accident Severity Prediction</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # DIRECT HTML approach for home page content
        st.markdown("""
        <h3 style='color:white; font-size:1.5rem;'>🚨 Predict the severity of road accidents</h3>
        
        <p style='color:white;'>This application uses machine learning to predict the likely severity of a road accident based on various factors including:</p>
        
        <ul style='color:white;'>
            <li>🚗 Vehicle type</li>
            <li>🛣 Road conditions</li>
            <li>🌦 Weather conditions</li>
            <li>💡 Lighting conditions</li>
            <li>👤 Driver experience</li>
        </ul>
        
        <p style='color:white;'>This will help to understand risk factors and improve road safety awareness.</p>
        """, unsafe_allow_html=True)
        
        if st.button("Get Started", key="get_started"):
            st.session_state.page = "Prediction"
            st.rerun()

# Prediction page - UPDATED for more compact layout
def prediction_page():
    if not model_loaded:
        st.error("⚠ Model could not be loaded. Please ensure 'trained_model.pkl' is in the app directory.")
    else:
        # Direct HTML approach for subheader
        st.markdown("<h2 style='text-align:center; color:#3B82F6; font-size:1.8rem;'>Enter accident details</h2>", unsafe_allow_html=True)
        
        # Create 3 columns instead of 2 for more compact layout
        with st.form("prediction_form"):
            col1, col2, col3 = st.columns(3)
            
            user_inputs = {}
            
            # Split inputs across three columns
            with col1:
                user_inputs["Driving_experience"] = st.selectbox("👤 Driving Experience", list(mappings["Driving_experience"].values()))
                user_inputs["Type_of_vehicle"] = st.selectbox("🚗 Vehicle Type", list(mappings["Type_of_vehicle"].values()))
                user_inputs["Number_of_vehicles_involved"] = st.slider("🚙 Vehicles Involved", min_value=0, max_value=5, value=2, step=1)
            
            with col2:
                user_inputs["Lanes_or_Medians"] = st.selectbox("🛣 Lanes/Medians", list(mappings["Lanes_or_Medians"].values()))
                user_inputs["Road_surface_conditions"] = st.selectbox("🌧 Road Surface", list(mappings["Road_surface_conditions"].values()))
                user_inputs["Light_conditions"] = st.selectbox("💡 Light Conditions", list(mappings["Light_conditions"].values()))
            
            with col3:
                user_inputs["Weather_conditions"] = st.selectbox("🌦 Weather", list(mappings["Weather_conditions"].values()))
                user_inputs["Type_of_collision"] = st.selectbox("💥 Collision Type", list(mappings["Type_of_collision"].values()))
                user_inputs["Cause_of_accident"] = st.selectbox("❓ Accident Cause", list(mappings["Cause_of_accident"].values()))
            
            # Center the submit button
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                submit_button = st.form_submit_button("Predict Severity")
        
        if submit_button:
            # Encode categorical inputs
            user_inputs = encode_features(user_inputs)

            # Create DataFrame and match order
            input_df = pd.DataFrame([user_inputs])

            # Ensure column order matches training order
            column_order = ['Driving_experience', 'Type_of_vehicle', 'Lanes_or_Medians', 
                           'Road_surface_conditions', 'Light_conditions', 'Weather_conditions', 
                           'Type_of_collision', 'Number_of_vehicles_involved', 'Cause_of_accident']
            
            input_df = input_df[column_order]  # Reorder columns to match training order
            
            # Prediction
            predicted_class = model.predict(input_df)[0]

            # Decode the predicted severity
            severity_label = severity_mapping.get(predicted_class, "Unknown Severity")
            
            # Store prediction result
            current_time = datetime.now().strftime("%H:%M:%S")
            st.session_state.prediction_history.append((current_time, severity_label))
            st.session_state.prediction_made = True
            st.session_state.prediction_result = severity_label
            
            # Display result with different styling based on severity
            severity_class = severity_label.lower().replace(' ', '_')
            
            st.markdown(f"""
            <div class='prediction-box {severity_class}'>
                <h2>Predicted Accident Severity: {severity_label}</h2>
                <p>{severity_descriptions.get(severity_label, "")}</p>
            </div>
            """, unsafe_allow_html=True)

# Main app flow
if st.session_state.logged_in:
    # Display sidebar for logged-in users
    show_sidebar()
    
    # Display the appropriate page based on session state
    if st.session_state.page == "Home":
        home_page()
    elif st.session_state.page == "Prediction":
        prediction_page()
    elif st.session_state.page == "About":
        about_page()
    elif st.session_state.page == "Contact":
        contact_page()
else:
    # Display login/register/about/contact pages for non-logged-in users
    if st.session_state.page == "Login":
        login_page()
    elif st.session_state.page == "Register":
        register_page()
    elif st.session_state.page == "About":
        about_page()
    elif st.session_state.page == "Contact":
        contact_page()
    else:
        # Default to login page
        st.session_state.page = "Login"
        st.rerun()
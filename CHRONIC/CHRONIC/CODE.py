import streamlit as st
import pandas as pd
import pickle
import joblib 
import smtplib
from email.message import EmailMessage
from auth import login_page, register_page, logout
# Handle Authentication
query_params = st.experimental_get_query_params()
current_page = query_params.get("page", ["login"])[0]
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
if not st.session_state.logged_in:
    if current_page == "register":
        register_page()
    else:
        login_page()
    st.stop()

# Logout button
st.sidebar.button("Logout", on_click=logout)

# Set background image function
def set_background(image_url):
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("{image_url}");
            background-size: cover;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# Set background for the main page
set_background("https://img.freepik.com/premium-photo/medical-kidney-model-stethoscope-yellow-background_955834-41315.jpg")

# Function to load the model
@st.cache_data
def load_model():
    with open('kidney_disease_model', 'rb') as file:
        loaded_model = joblib.load(file)
    return loaded_model

# Load your model
loaded_model = load_model()

# Function to create the input dataframe
def create_input_df(user_inputs, category_map):
    # Transform categorical inputs using category_map
    for category in category_map:
        if category in user_inputs:
            user_inputs[category] = category_map[category].get(user_inputs[category], -1)  # -1 or other value for missing/unknown categories
    input_df = pd.DataFrame([user_inputs])
    return input_df

# Define your category_map
category_map = {
    'red_blood_cells': {'normal': 0, 'abnormal': 1},
    'pus_cell': {'normal': 0, 'abnormal': 1},
    'pus_cell_clumps': {'notpresent': 0, 'present': 1},
    'bacteria': {'notpresent': 0, 'present': 1},
    'hypertension': {'no': 0, 'yes': 1},
    'diabetes_mellitus': {'no': 0, 'yes': 1},
    'coronary_artery_disease': {'no': 0, 'yes': 1},
    'appetite': {'poor': 0, 'good': 1},
    'pedal_edema': {'no': 0, 'yes': 1},
    'anemia': {'no': 0, 'yes': 1}
}

# Sidebar for navigation
st.sidebar.title('Navigation')
options = st.sidebar.selectbox('Select a page:', ['Prediction'])

# Email Function
def send_email_notification(username, user_email):
    sender_email = "your_email@gmail.com"  # <<< change
    sender_password = "your_app_password_here"   # <<< change
    admin_email = "recipient_email@gmail.com"        # <<< change

    # Admin notification
    subject_admin = "🚨 New Doctor Consultation Form Submission"
    body_admin = f"""
    Hello Admin,

    A new patient has submitted the consultation form.

    Username: {username}
    Email: {user_email}

    Check the Google Form for full details.
    """

    msg_admin = EmailMessage()
    msg_admin.set_content(body_admin)
    msg_admin['Subject'] = subject_admin
    msg_admin['From'] = sender_email
    msg_admin['To'] = admin_email

    # User confirmation
    subject_user = "✅ Consultation Form Received - Thank You!"
    body_user = f"""
    Hello {username},

    Thank you for filling the Doctor Consultation Form.
    Our team will contact you soon.

    Stay healthy! 🌟

    Regards,
    HealthCare Team
    """

    msg_user = EmailMessage()
    msg_user.set_content(body_user)
    msg_user['Subject'] = subject_user
    msg_user['From'] = sender_email
    msg_user['To'] = user_email

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, sender_password)
            smtp.send_message(msg_admin)
            smtp.send_message(msg_user)
        st.success("📩 Email notifications sent successfully!")
    except Exception as e:
        st.error(f"❌ Failed to send email: {e}")

# Prediction page
if options == 'Prediction':
    st.title('Chronic Kidney Disease Prediction')

    # categorical input
    red_blood_cells = st.radio('Red Blood Cells', ('normal', 'abnormal'))
    pus_cell = st.radio('Pus Cell', ('normal', 'abnormal'))
    pus_cell_clumps = st.radio('Pus Cell Clumps', ('notpresent', 'present'))
    bacteria = st.radio('Bacteria', ('notpresent', 'present'))
    hypertension = st.radio('Hypertension', ('no', 'yes'))
    diabetes_mellitus = st.radio('Diabetes Mellitus', ('no', 'yes'))
    coronary_artery_disease = st.radio('Coronary Artery Disease', ('no', 'yes'))
    appetite = st.radio('Appetite', ('poor', 'good'))
    pedal_edema = st.radio('Pedal Edema', ('no', 'yes'))
    anemia = st.radio('Anemia', ('no', 'yes'))

    # numerical input
    age = st.slider('Age', 0, 100, 0)
    blood_pressure = st.slider('Blood Pressure', 0, 180, 0)
    specific_gravity = st.slider('Specific Gravity', 0.0, 2.0, 0.0)
    albumin = st.slider('Albumin', 0, 5, 0)
    sugar = st.slider('Sugar', 0, 5, 0)
    blood_glucose_random = st.slider('Blood Glucose Random', 0, 500, 0)
    blood_urea = st.slider('Blood Urea', 0, 200, 0)
    serum_creatinine = st.slider('Serum Creatinine', 0.0, 10.0, 0.0)
    sodium = st.slider('Sodium', 0, 200, 0)
    potassium = st.slider('Potassium', 0, 10, 0)
    hemoglobin = st.slider('Hemoglobin', 0, 20, 0)
    packed_cell_volume = st.slider('Packed Cell Volume', 0, 100, 0)
    white_blood_cell_count = st.slider('White Blood Cell Count', 0, 20000, 0)
    red_blood_cell_count = st.slider('Red Blood Cell Count', 0, 10, 0)

    # User inputs
    user_inputs = {
        'age': age, 
        'blood_pressure': blood_pressure, 
        'specific_gravity': specific_gravity, 
        'albumin': albumin, 
        'sugar': sugar,
        'red_blood_cells': red_blood_cells, 
        'pus_cell': pus_cell, 
        'pus_cell_clumps': pus_cell_clumps, 
        'bacteria': bacteria,
        'blood_glucose_random': blood_glucose_random, 
        'blood_urea': blood_urea, 
        'serum_creatinine': serum_creatinine, 
        'sodium': sodium,
        'potassium': potassium, 
        'hemoglobin': hemoglobin, 
        'packed_cell_volume': packed_cell_volume,
        'white_blood_cell_count': white_blood_cell_count, 
        'red_blood_cell_count': red_blood_cell_count, 
        'hypertension': hypertension,
        'diabetes_mellitus': diabetes_mellitus, 
        'coronary_artery_disease': coronary_artery_disease, 
        'appetite': appetite,
        'pedal_edema': pedal_edema, 
        'anemia': anemia
    }

if st.button('Predict'):
    input_df = create_input_df(user_inputs, category_map)
    prediction = loaded_model.predict(input_df)

    if prediction[0] == 0:
        st.write('The patient is likely to have Chronic Kidney Disease.')
        st.write('**Recommendation:** Follow a **kidney-friendly diet** (low sodium, low potassium, moderate protein), stay hydrated but avoid excessive fluid intake, engage in **mild exercise** (walking, yoga), avoid smoking, alcohol, and high-protein diets, consult a **nephrologist** for a personalized treatment plan, and monitor blood pressure and blood sugar regularly.')
        
        # 🩺 Add Google Form button
        form_link = "https://docs.google.com/forms/d/e/1FAIpQLSfvRwH9roQvKSa5OU7kONJMqnXXJGjNceMlNCBy_IY9UXpeyA/viewform"  # Replace with your actual link
        st.markdown("### 🩺 Book a Consultation with a Doctor")
        st.markdown(f"""
            <a href="{form_link}" target="_blank">
                <button style="background-color:#1976D2; color:white; padding:10px 24px; font-size:16px; border:none; border-radius:8px; cursor:pointer;">
                    📄 Fill Doctor Consultation Form
                </button>
            </a>
        """, unsafe_allow_html=True)

    else:
        st.write('The patient is likely to not have Chronic Kidney Disease.')
        st.write('**Recommendation:** Continue maintaining a healthy lifestyle with balanced nutrition and regular health check-ups.🎉 Maintain a **healthy lifestyle**  .🥗 Eat a **balanced diet** (fruits, vegetables, lean protein)  .🏃‍♂️ Exercise regularly to keep your kidneys healthy .💧 Stay **hydrated** but avoid excessive salt and sugar .️ Regular **kidney check-ups** are recommended  ')
   
        st.write('--'*50)

    with st.expander("Show more details"):
        st.write("Details of the prediction:")
        st.json(loaded_model.get_params())

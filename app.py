import streamlit as st
import numpy as np
import pickle
import mysql.connector

# Load model
model = pickle.load(open("build.pkl", "rb"))

# Database connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="loan_db"
)
cursor = conn.cursor()

# Title
st.title("Bank Loan Prediction")

# -------- INPUTS -------- #

age = st.number_input("Age", 18, 100)

gender = st.selectbox("Gender", ["Male", "Female"])
married = st.selectbox("Married", ["Yes", "No"])
dependents = st.selectbox("Dependents", ["0", "1", "2", "3+"])
education = st.selectbox("Education", ["Graduate", "Not Graduate"])
self_employed = st.selectbox("Self Employed", ["Yes", "No"])

income = st.number_input("Applicant Income")
loan_amount = st.number_input("Loan Amount")

previous_loan = st.selectbox("Previous Loan Taken", ["Yes", "No"])
cibil = st.number_input("CIBIL Score", 300, 900)

property_area = st.selectbox("Property Area", ["Urban", "Semiurban", "Rural"])
tenure = st.number_input("Loan Tenure (months)")

# -------- ENCODING -------- #

def encode():
    return [
        age,
        1 if gender == "Male" else 0,
        1 if married == "Yes" else 0,
        3 if dependents == "3+" else int(dependents),
        1 if education == "Graduate" else 0,
        1 if self_employed == "Yes" else 0,
        income,
        loan_amount,
        1 if previous_loan == "Yes" else 0,
        cibil,
        {"Urban": 2, "Semiurban": 1, "Rural": 0}[property_area],
        tenure
    ]

# -------- PREDICTION -------- #

if st.button("Predict"):

    features = np.array([encode()])
    prediction = model.predict(features)[0]

    result = "Approved" if prediction == 1 else "Rejected"

    # Probability (important)
    try:
        prob = model.predict_proba(features)[0][1]
        st.write(f"Approval Probability: {prob:.2f}")
    except:
        pass

    # Store in DB
    try:
        query = """
        INSERT INTO predictions 
        (age, gender, married, dependents, education, self_employed,
        income, loan_amount, previous_loan, cibil, property_area, tenure, result)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            age, gender, married, dependents, education, self_employed,
            income, loan_amount, previous_loan, cibil, property_area, tenure, result
        )

        cursor.execute(query, values)
        conn.commit()

    except Exception as e:
        st.error(f"Database error: {e}")

    st.success(f"Loan is {result}")
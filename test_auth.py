
import streamlit as st

st.set_page_config(page_title="Test Google Login")

st.title("Google Authentication Test")

st.write("Streamlit version:", st.__version__)

st.write("Is logged in:", st.user.is_logged_in)

if not st.user.is_logged_in:
    if st.button("Sign in with Google"):
        st.login()
    st.stop()

st.success("Google Login Successful!")

st.write("Name:", st.user.name)
st.write("Email:", st.user.email)

if st.button("Logout"):
    st.logout()

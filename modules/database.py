import pyodbc
import streamlit as st
import logging


def get_connection():

    server = st.secrets["database"]["server"]
    database = st.secrets["database"]["database"]

    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
    )

    return pyodbc.connect(connection_string)
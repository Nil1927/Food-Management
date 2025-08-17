import pandas as pd
import numpy as np
import streamlit as st
import psycopg2
import psycopg2.extras
from psycopg2.extras import RealDictCursor

st.header("Food Data Analysis")



# Database connection parameters
conn = psycopg2.connect(
    dbname="waste_food.db",
    user="postgres",
    password="Nil@2015",
    host="localhost",
    port="5432"
)

# Using a cursor
with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
    cur.execute("SELECT * FROM providers_data LIMIT 5;")
    rows = cur.fetchall()
    

# Function to fetch provider data

def fetch_provider_data():
    query = """
        SELECT 
            provider_type,
            COUNT(DISTINCT food_id) AS total_providers,
            ROUND(
                (COUNT(DISTINCT food_id)::numeric / 
                 (SELECT COUNT(DISTINCT food_id) FROM food_listing_data)
                ) * 100, 
                2
            ) AS pct_of_total
        FROM food_listing_data
        GROUP BY provider_type
        ORDER BY total_providers DESC;
    """
    
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query)
        results = cur.fetchall()

    # ✅ this return is inside the function
    return pd.DataFrame(results)

### procider type function ###

def fetch_provider_type_contribution():
    query = """
        SELECT 
    provider_type,
    COUNT(DISTINCT food_id) AS total_providers,
    ROUND(
        (COUNT(DISTINCT food_id)::numeric / 
         (SELECT COUNT(DISTINCT food_id) FROM food_listing_data)
        ) * 100, 
        2
    ) AS pct_of_total
FROM food_listing_data
GROUP BY provider_type
ORDER BY total_providers DESC;
    """
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query)
        results = cur.fetchall()
    
    # Convert results to DataFrame
    return pd.DataFrame(results)

###  contact information function ###

def contact_information():
    query = """
        SELECT 
	city,
	provider_name,
	contact
FROM
	providers_data
ORDER BY 1;
    """
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query)
        results = cur.fetchall()
    
    # Convert results to DataFrame
    return pd.DataFrame(results)
    


# Location list
locations_df = pd.read_sql("SELECT DISTINCT city FROM providers_data", conn)
locations = ["All"] + locations_df['city'].tolist()

# Provider list
providers_df = pd.read_sql("SELECT DISTINCT provider_name FROM providers_data", conn)
providers = ["All"] + providers_df['provider_name'].tolist()

# Food type list
food_types_df = pd.read_sql("SELECT DISTINCT food_type FROM food_listing_data", conn)
food_types = ["All"] + food_types_df['food_type'].tolist()

# Streamlit UI
location = st.selectbox("Select Location", locations)
provider = st.selectbox("Select Provider", providers)
food_type = st.selectbox("Select Food Type", food_types)


if st.button("Submit"):
    query ="""
        SELECT f.* 
    FROM food_listing_data f
    JOIN providers_data p ON f.provider_id::int = p.provider_id
        WHERE 1=1
"""
    params = [location, provider, food_type]
    if location != "All":
        query += " AND p.city = %s"
        params.append(location)
    
    if provider != "All":
        query += " AND p.provider_name = %s"
        params.append(provider)

    if food_type != "All":
        query += " AND f.food_type = %s"
        params.append(food_type)
    
    
    results_df = pd.read_sql(query, conn, params=params)
    
    st.dataframe(results_df)

    ### ### ################### #################################

    

# Fetch data
data = fetch_provider_data()

# Display data in table
st.subheader("Provider Type Summary")
st.dataframe(data)


selected_option = st.selectbox("Choose report", ["Select...", "Provider Summary"])

# Submit button
if st.button("Submit", key="provider_summary_submit"):
    if selected_option == "Provider Summary":
        df = fetch_provider_data()
        st.subheader("Provider Type Summary")
        st.dataframe(df)
    else:
        st.warning("Please choose a valid option.")

#### ########## sidebar for provider summary ############### ######################## 
# Sidebar elements

st.sidebar.header("Reports Menu")
selected_option = st.sidebar.selectbox("Choose report", ["Select...", "Provider Summary","Provider Type Contribution","Provider cotact number"])
submit_button = st.sidebar.button("Submit", key="sidebar_submit_button")

# Only run when user clicks the sidebar Submit
if submit_button:
    if selected_option == "Provider Summary":
        df = fetch_provider_data()
        st.subheader("Provider Type Summary")
        st.dataframe(df)

    elif selected_option == "Provider Type Contribution":
        df = fetch_provider_type_contribution()
        st.subheader("Provider Type Contribution")
        st.dataframe(df)

    elif selected_option == "Provider cotact number":
        df = contact_information()
        st.subheader("Cotact Information")
        st.dataframe(df)
    else:
        st.warning("Please choose a valid option.")
    
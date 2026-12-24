
import streamlit as st
import pandas as pd

from datetime import date
from database.db import create_tables
from modules.pantry.inventory import (
    add_food,
    get_food_items,
    delete_food, update_food
)
from modules.pantry.expiry import get_expiry_status


# 1. Configure the application
st.set_page_config(
    page_title="FreshCheck AI",
    page_icon="🥗",
    layout="wide"
)


# 2. Initialize the database
create_tables()


# 3. Application heading
st.title("🥗 FreshCheck AI")
st.subheader("Your Intelligent Kitchen Assistant")

st.write(
    "Manage your food inventory, track expiry dates "
    "and reduce household food waste."
)

st.divider()


# 4. Add food to pantry
st.header("➕ Add Food to Pantry")

with st.form("food_form"):

    name = st.text_input("Food Name")

    category = st.selectbox(
        "Category",
        ["Vegetables", "Fruits", "Dairy", "Grains", "Other"]
    )

    quantity = st.number_input(
        "Quantity",
        min_value=0.1,
        value=1.0
    )

    unit = st.selectbox(
        "Unit",
        ["kg", "g", "litres", "pieces", "packets"]
    )

    expiry_date = st.date_input("Expiry Date")

    submitted = st.form_submit_button("Add Food")

    if submitted:
        if name.strip():

         added = add_food(
            name,
            category,
            quantity,
            unit,
            expiry_date.isoformat()
         )

         if added:
            st.success(f"{name} added successfully!")
            st.rerun()

         else:
            st.warning(
                "This food entry already exists!"
            )

        else:
         st.warning("Please enter a food name.")


st.divider()


# 5. Display pantry inventory
st.header("🧺 Your Pantry")

items = get_food_items()

if items:

    df = pd.DataFrame(
        items,
        columns=[
            "ID",
            "Food",
            "Category",
            "Quantity",
            "Unit",
            "Expiry Date"
        ]
    )

    # 6. Calculate expiry status
    df["Status"] = df["Expiry Date"].apply(
        get_expiry_status
    )
    # FOOD IMAGE UPLOAD

st.divider()

st.header("📸 AI Food Recognition")

st.write(
    "Upload a food image to begin the recognition process."
)

uploaded_image = st.file_uploader(
    "Choose a food image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_image is not None:

    st.success("Image uploaded successfully!")

    st.image(
        uploaded_image,
        caption="Your uploaded food image",
        use_container_width=True
    )

    st.info(
        "Image received! AI recognition will be connected next."
    )
    # 7. Display inventory
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # 8. Display expiry summary
    expired = len(df[df["Status"] == "Expired"])

    expiring = len(
        df[df["Status"] == "Expiring Soon"]
    )

    safe_date_range = len(
        df[df["Status"] == "Within Date"]
    )
    
    st.divider()

    st.subheader("✏️ Edit Food Item")

    food_to_edit = st.selectbox(
        "Choose food to edit",
        items,
        format_func=lambda item: f"{item[1]} (ID: {item[0]})",
        key="edit_food_select"
    )

    with st.form("edit_food_form"):

        new_name = st.text_input(
            "Food Name",
            value=food_to_edit[1]
        )

        categories = [
            "Vegetables", "Fruits", "Dairy",
            "Grains", "Other"
        ]

        new_category = st.selectbox(
            "Category",
            categories,
            index=categories.index(food_to_edit[2])
            if food_to_edit[2] in categories else 0
        )

        new_quantity = st.number_input(
            "Quantity",
            min_value=0.1,
            value=float(food_to_edit[3])
        )

        units = ["kg", "g", "litres", "pieces", "packets"]

        new_unit = st.selectbox(
            "Unit",
            units,
            index=units.index(food_to_edit[4])
            if food_to_edit[4] in units else 0
        )

        new_expiry = st.date_input(
            "Expiry Date",
            value=date.fromisoformat(food_to_edit[5])
        )

        update_button = st.form_submit_button("Save Changes")

        if update_button:

            if new_name.strip():

                updated = update_food(
                    food_to_edit[0],
                    new_name,
                    new_category,
                    new_quantity,
                    new_unit,
                    new_expiry.isoformat()
                )

                if updated:
                    st.success("Food item updated!")
                    st.rerun()

            else:
                st.warning("Food name cannot be empty.")

    st.subheader("🗑️ Remove Food Item")

    food_options = {
        item[0]: f"{item[1]} (ID: {item[0]})"
        for item in items
    }

    selected_id = st.selectbox(
        "Select food to remove",
        options=list(food_options.keys()),
        format_func=lambda food_id: food_options[food_id]
    )

    if st.button("Delete Selected Item", type="secondary"):

        deleted = delete_food(selected_id)

        if deleted:
            st.success("Food item removed successfully!")
            st.rerun()

    st.subheader("📊 Pantry Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Expired Items", expired)
    col2.metric("Expiring Soon", expiring)
    col3.metric("Within Date", safe_date_range)

else:

    st.info(
        "Your pantry is empty. "
        "Add your first food item above!"
    )

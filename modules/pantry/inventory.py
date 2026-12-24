
from database.db import connect_db


# Check whether the same food entry already exists
def food_exists(name, category, expiry_date):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id FROM food_items
        WHERE LOWER(name) = LOWER(?)
        AND category = ?
        AND expiry_date = ?
    """, (name.strip(), category, expiry_date))

    result = cursor.fetchone()
    conn.close()

    return result is not None


# Add food to the database
def add_food(name, category, quantity, unit, expiry_date):

    if food_exists(name, category, expiry_date):
        return False

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO food_items
        (name, category, quantity, unit, expiry_date)
        VALUES (?, ?, ?, ?, ?)
    """, (name.strip(), category, quantity, unit, expiry_date))

    conn.commit()
    conn.close()

    return True


# Retrieve all food items
def get_food_items():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM food_items")

    items = cursor.fetchall()

    conn.close()

    return items


# Delete a food item using its ID
def delete_food(food_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM food_items WHERE id = ?",
        (food_id,)
    )

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted

def update_food(food_id, name, category, quantity, unit, expiry_date):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE food_items
        SET name = ?,
            category = ?,
            quantity = ?,
            unit = ?,
            expiry_date = ?
        WHERE id = ?
    """, (
        name.strip(),
        category,
        quantity,
        unit,
        expiry_date,
        food_id
    ))

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    return updated

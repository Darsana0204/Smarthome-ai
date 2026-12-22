
# SmartHome AI - Interactive Pantry

print("Welcome to SmartHome AI!")

food_name = input("Enter food name: ")
quantity = int(input("Enter food quantity: "))
price = float(input("Enter price per item: "))

total_price = quantity * price

print("\n----- FOOD DETAILS -----")

print(f"Food: {food_name}")
print(f"Quantity: {quantity}")
print(f"Price per item: Rs. {price}")
print(f"Total value: Rs. {total_price}")

# Example data builder for user registration
def build_user_data(username_prefix="testuser"):
    import random
    return {
        "username": f"{username_prefix}{random.randint(1000,9999)}",
        "password": "Test@1234",
        "email": f"{username_prefix}{random.randint(1000,9999)}@example.com"
    }

# Add more data builders as needed for other features

"""
Authentication Module (User Roles & Access Control)
==================================================

This module manages user roles (ADMIN, CUSTOMER), login verification,
and session context.

Roles & Permissions:
- ADMIN: Access to inventory management (Add/Update/Delete Products, Stock Restock, System Stats).
- CUSTOMER: Access to shopping flow (Browse catalog, Search, Sort, Add/Remove Cart, Checkout, Undo).

Time Complexity:
- Login Verification: O(1) dictionary lookup.
- Registration: O(1) hash table insertion.
"""

from typing import Dict, Optional, Tuple


class User:
    """
    Represents a system user.
    """
    def __init__(self, username: str, role: str, full_name: str = ""):
        self.username = username
        self.role = role.upper()  # 'ADMIN' or 'CUSTOMER'
        self.full_name = full_name or username.capitalize()
        self.favorites = []  # List of product IDs favorited by customer

    def is_admin(self) -> bool:
        return self.role == "ADMIN"


class AuthManager:
    """
    Manages user authentication and session states.
    """

    def __init__(self):
        # Default accounts: {username: {"password": str, "role": str, "full_name": str}}
        self.users: Dict[str, Dict[str, str]] = {
            "admin": {
                "password": "admin123",
                "role": "ADMIN",
                "full_name": "Store Administrator"
            },
            "customer": {
                "password": "cust123",
                "role": "CUSTOMER",
                "full_name": "Valued Customer"
            },
            "guest": {
                "password": "guest",
                "role": "CUSTOMER",
                "full_name": "Guest User"
            }
        }
        self.current_user: Optional[User] = None

    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[User]]:
        """
        Authenticate user credentials.

        Time Complexity: O(1)
        """
        username = username.strip().lower()
        if username not in self.users:
            return False, "Username not found.", None

        user_data = self.users[username]
        if user_data["password"] != password:
            return False, "Incorrect password.", None

        self.current_user = User(
            username=username,
            role=user_data["role"],
            full_name=user_data["full_name"]
        )
        return True, f"Welcome back, {self.current_user.full_name}!", self.current_user

    def register(self, username: str, password: str, full_name: str = "", role: str = "CUSTOMER") -> Tuple[bool, str]:
        """
        Register a new user account.

        Time Complexity: O(1)
        """
        username = username.strip().lower()
        if not username:
            return False, "Username cannot be empty."
        if username in self.users:
            return False, "Username already exists."
        if len(password) < 4:
            return False, "Password must be at least 4 characters long."

        self.users[username] = {
            "password": password,
            "role": role.upper(),
            "full_name": full_name or username.capitalize()
        }
        return True, f"Account '{username}' created successfully! You can now log in."

    def logout(self):
        """
        End current user session.

        Time Complexity: O(1)
        """
        user = self.current_user
        self.current_user = None
        return user

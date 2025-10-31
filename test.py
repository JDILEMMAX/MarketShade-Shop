class User:
    def __init__(self, username):
        self.username = username

    def __str__(self):
        return self.username

user1 = User("john_doe")

print(user1)

# class SiteUser:
#     def __init__(self, username):
#         self.username = username

# # Create a new user
# user = SiteUser(username='john_doe')

# # Print the user object
# print(user)

from django.forms import ModelForm
from .models import *
from django.contrib.auth.forms import UserCreationForm

class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = '__all__'
        exclude = ('seller', )

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'profile_picture', )  # Add any fields from your CustomUser model. Not needed btw, since I have no custom fields to pass in the form.
                     # The default fields from the default form will be used if no custom ones are added. i.e username and password. 
                     # Add username because after an error is thrown during registration, the username field disappears. (Glitch) . Also if you do not add the username field, 
                     # any newly created user will not have a username. The username field in the database will be empty.
                     # The email field exists natively in the CustomUser model but I can't use both email and username fields for auth, 
                     # instead I can swap email and username and use email instead for auth by altering the email field(email = models.EmailField(unique=True)) and overriding the username field by defining the 
                     # USERNAME_FIELD = 'email' in the CustomUser model to give email auth capabilities. This works for switching out how the admin signs in too. Email/Username, not both. 
                     # If not configured in the form, django will still accept logins using usernames despite switching to emails since it sees emails as a unique username value.

class UserUpdateForm(ModelForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'profile_picture', )

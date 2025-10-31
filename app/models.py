from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.db.models import Q

# Create your models here.

# Validator to enforce phone numbers in the format +254XXXXXXXXX
phone_validator = RegexValidator(
    regex=r'^\+254\d{9}$',
    message="Phone number must be in the format '+254XXXXXXXXX' and contain exactly 9 digits after '+254'."
)

# Custom User model with role-based access and additional fields
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='buyer')
    phone_number = models.CharField(
        max_length=13,
        validators=[phone_validator],
        blank=False
    )
    address = models.TextField(blank=False, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, default='avatar.svg')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Explicitly define relationships to avoid conflicts
    groups = models.ManyToManyField(Group, related_name='custom_user_set', blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name='custom_user_set', blank=True)

    REQUIRED_FIELDS = []

    def __str__(self):
        return self.username


class Seller(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='seller_profile')
    business_name = models.CharField(max_length=100)
    business_description = models.TextField()
    business_address = models.TextField(blank=False, null=True) # made the business address not to be blank
    business_email = models.EmailField(blank=True, null=True)  # Allow blank email addresses since it is optional

    business_contact_phone = models.CharField(
        max_length=13,
        validators=[phone_validator],
        blank=False
    )
    subscription_plan = models.CharField(
        max_length=20,
        choices=[
            ('Basic', 'Basic'),
            ('Alpha', 'Alpha'),
            ('Beta', 'Beta'),
            ('Omega', 'Omega'),
        ],
    )
    subscription_start_date = models.DateField()
    subscription_end_date = models.DateField()
    rating = models.IntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(5)
        ]
    )  # Ratings between 0 and 5
    total_reviews = models.IntegerField(default=0, validators=[MinValueValidator(0)])  # Ensuring that there is  no negative reviews
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.business_name} ({self.user.username})"


    def __str__(self):
        return self.business_name


class ProductCategory(models.Model):
    category_name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.category_name


class SubCategory(models.Model):
    subcategory_name = models.CharField(max_length=100)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, related_name='subcategories')

    def __str__(self):
        return self.subcategory_name
    

class Product(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, related_name='products')
    subcategory = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, related_name='products')
    product_images = models.JSONField()  
    product_videos = models.FileField(upload_to='product_videos/', blank=True, null=True)  # Added field for videos
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at', '-created_at']

    def __str__(self):
        return self.name
    
    # Calculating the average rating based on ProductReview model
    @property
    def average_rating(self):
        reviews = self.reviews.all()  # Get all reviews related to this product
        if reviews.exists():  # If there are reviews
            total_rating = sum(review.rating for review in reviews)
            return total_rating / reviews.count()  # Return the average rating
        return 0  # Return 0 if there are no reviews

    # Calculating the total count of reviews for this product
    @property
    def review_count(self):
        return self.reviews.count()  # Return the count of reviews related to this product


class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])  # Rating out of 5 (or another scale)
    review_text = models.TextField(blank=True, null=True)  # Review content (optional)
    likes_count = models.IntegerField(default=0)
    dislikes_count = models.IntegerField(default=0)
    images = models.JSONField(blank=True, null=True)  # We will store image URLs as JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ('user', 'product')
    
    def __str__(self):
        return f'Review for {self.product.name} by {self.user.username}'
    

class ReviewReaction(models.Model):
    LIKE = 'like'
    DISLIKE = 'dislike'
    
    REACTION_CHOICES = [
        (LIKE, 'Like'),
        (DISLIKE, 'Dislike'),
    ]
    
    review = models.ForeignKey(ProductReview, on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='review_reactions')
    reaction_type = models.CharField(max_length=10, choices=REACTION_CHOICES)
    
    class Meta:
        unique_together = ('review', 'user')  # Each user can react to a review only once btw.
    
    def __str__(self):
        return f"{self.user.username} reacted {self.reaction_type} to review {self.review.id}"


class Order(models.Model):
    buyer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='orders')
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    order_status = models.CharField(
        max_length=20,
        choices=[
            ('Pending', 'Pending'),
            ('Shipped', 'Shipped'),
            ('Completed', 'Completed'),
            ('Cancelled', 'Cancelled'),
        ],
        default='Pending',
    )
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ('Paid', 'Paid'),
            ('Unpaid', 'Unpaid'),
        ],
        default='Unpaid',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} by {self.buyer.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} of {self.product.name}"

    def has_purchased_product(buyer, product):
        # """
        # Check if a buyer has purchased a specific product.
        # """
        return OrderItem.objects.filter(
            order__buyer=buyer,
            product=product,
            order__order_status='Completed',  # Ensure the order is completed
            order__payment_status='Paid'      # Ensure the payment was successful
        ).exists()


class Wishlist(models.Model):
    buyer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='wishlists')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.buyer.username}'s wishlist"


class Cart(models.Model):
    buyer = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='carts')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def cart_total(self):
        """Calculate total cost for the cart."""
        return sum(item.quantity * item.product.price for item in self.buyer.carts.all())

    def __str__(self):
        return f"{self.buyer.username}'s cart"


class Transaction(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='transactions')
    payment_method = models.CharField(
        max_length=50,
        choices=[
            ('Mpesa', 'Mpesa'),
            ('Credit Card', 'Credit Card'),
            ('Other', 'Other'),
        ],
    )
    transaction_status = models.CharField(
        max_length=20,
        choices=[
            ('Successful', 'Successful'),
            ('Failed', 'Failed'),
        ],
    )
    transaction_reference = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Transaction {self.id} for Order {self.order.id}"


class ShadeWallet(models.Model):
    buyer = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='wallet')
    earned_points = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    redeemed_points = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.buyer.username}'s Wallet"


class Log(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField()

    def __str__(self):
        return f"Log {self.id} - {self.action}"

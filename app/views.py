from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
# from django.contrib.auth.models import User - Use if default User Model provided by Django was used.
from django.contrib.auth import get_user_model # Use if you used AbstractUser/CustomUser such as in this case.
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import F
from django.db.models import Q
from .models import *
from .forms import *

# Create your views here.

# products = [
#     {'id': 1, 'name': 'Banana'},
#     {'id': 2, 'name': 'Mango'},
#     {'id': 3, 'name': 'Orange'},
# ]

User = get_user_model()

def loginPage(request):

    page = 'login'

    if request.user.is_authenticated:
        return redirect ('home')

    if request.method == 'POST':
        username = request.POST.get('username').lower()
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, 'User does not exist')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect ('home')
        else:
            messages.error(request, 'Username or Password Does Not Exist')
            
    context = {'page': page}
    return render(request, 'app/login_register.html', context)

def logoutUser(request):
    logout(request)
    return redirect('home')

def registerPage(request):
    form = CustomUserCreationForm() # Use CustomUserCreationForm in the view since no longer using default auth.User but instead CustomUser model. 
                              # Using it in the template in this case and not the default one since I require some custom fields in the template-form. 
                              # If not, could've used the default form, usercreationform. But always use the same form when rendering and processing the data.
                              # I can get by with the default form back in the template, but only the default fields can be rendered. This means the custom form can process the data, 
                              # since it extends the default fields given by the default form, vice-versa won't work because if I use the custom form and render custom fields like profile_picture, 
                              # processing the retrieved data using the default form will cause errors since it has no way of dealing with custom fields because the fields are unknown to it. 
                              # If the form processing the data also has fields that the one rendering in the remplate doesn't, the form will redirect to the same page and reveal the fields for you to fill first. (Glitch)
    if request.user.is_authenticated:
        return redirect ('home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES,)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'An Error Occurred During Registration!')
            
    return render(request, 'app/login_register.html', {'form': form}) # Passing the default form in the context dictionary to be used in the template. Not passing the custom form because it requires thta you pass additional fields, 
                                                                      # maybe custom, aside from username. (password field is added by default)
def userProfile(request, pk):
    user = User.objects.get(id=pk)
    product = user.seller_profile.products.all()
    reviews = user.productreview_set.all() # You can use '_set' as long as there is no reverse relationship connecting the user model to the productreview model. Reverse relationships are declared by defining a related_name btw. 
                                           # They can be used to access data from child models. Query downwards.

    subcategory = SubCategory.objects.all() # Querying works different in this variable because we are not retrieving related objects like above. Use of this general query won't filter down related objects. It will retrieve all data regardless.

    context = {'user': user, 'products': product, 'reviews': reviews, 'subcategories':subcategory}
    return render(request, 'app/profile.html', context)

@login_required(login_url='login')
def updateProfile(request):
    user = request.user
    form = UserUpdateForm(instance=user)

    if request.method == 'POST':
        print("POST request received")
        form = UserUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            print("Form is valid")
            form.save()
            print("Form saved, redirecting")
            login(request, user)
            messages.success(request, "Profile updated and you are now logged in.")
            return redirect('user-profile', pk=user.id)
        else:
            print("Form is not valid")
            print(form.errors)  # Log form validation errors

    context = {'form': form}
    return render(request, "app/update-user.html", context)

def home(request):
    q = request.GET.get('q') if request.GET.get('q') != None else '' 
    #The above if statement just ensures that an error isn't thrown when there is absence of a query set, i.e q in our case (?..). Will revert to empty string - redirect back to home.
    products = Product.objects.filter(
        Q(subcategory__subcategory_name__icontains = q) |
        Q(name__icontains = q) |
        Q(description__icontains = q)
        )
    #contains will help us return all products in the absence of a query set. Adding an 'i' makes the query case insensitive. Positive matches without uppercase or lowercase characters as contained in the database.
    #Helps us also return positive matches in case we do not type in the whole value, i.e Tech.. not Technology
    product_count = products.count()
    subcategory = SubCategory.objects.all()[0:5]
    reviews = ProductReview.objects.filter(Q(product__subcategory__subcategory_name__icontains = q))

    context = {'products':products, 'subcategories':subcategory, 
               'product_count':product_count, 'reviews':reviews}
    return render(request, "app/home.html", context)

def product(request, pk):
    product = Product.objects.get(id=pk)
    reviews = product.reviews.all()

    if request.method == 'POST':
        # Has the user already reviewed the product?
        if ProductReview.objects.filter(user=request.user, product=product).exists():
            messages.error(request, "You have already reviewed this product.")
        else:
            # We'll create a new review
            review = ProductReview.objects.create(
                user=request.user,
                product=product,
                review_text=request.POST.get('review_text')
            )
            messages.success(request, "Your review has been submitted.")
        return redirect('product', pk=product.id)

    context = {'product': product, 'reviews': reviews}
    return render(request, "app/product.html", context)


# def product_detail(request, pk):
#     product = Product.objects.get(id=pk)  # Retrieve the product

#     # Access the average rating and review count
#     average_rating = product.average_rating
#     review_count = product.review_count
    
#     context = {'product': product, 'average_rating': average_rating, 'review_count': review_count,}
#     return render(request, 'product_detail.html', context)

@login_required(login_url='login')
def createProduct(request):
    form = ProductForm()
    product = Product.objects.all()

    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user.seller_profile
            product.save()

            return redirect('home')
    context = {'form': form, 'products': product}
    return render(request, 'app/product_form.html', context)

@login_required(login_url='login')
def updateProduct(request, pk):
    product = Product.objects.get(id=pk)
    form = ProductForm(instance=product)

    if request.user != product.seller.user:
        return HttpResponse('You are not allowed here!')

    if request.method == 'POST':
            form = ProductForm(request.POST, instance=product)
            if form.is_valid():
             form.save()
            return redirect('home')
    context = {'form': form}
    return render(request, 'app/product_form.html', context)

@login_required(login_url='login')
def deleteProduct(request, pk):
    product = Product.objects.get(id=pk)

    if request.user != product.seller.user:
        return HttpResponse('You are not allowed here!')

    if request.method == 'POST':
        product.delete()
        return redirect('home') 
    return render(request, 'app/delete.html', {'obj': product})

@login_required(login_url='login')
def deleteReview(request, pk):
    review = ProductReview.objects.get(id=pk)

    if request.user != review.user:
        return HttpResponse('You are not allowed here!')

    if request.method == 'POST':
        review.delete()
        return redirect('home') 
    return render(request, 'app/delete.html', {'obj': review})

@login_required(login_url='login')
def reviewProduct(request, pk):
    product = Product.objects.get(id=pk)
    
    if not OrderItem.has_purchased_product(request.user, product):
        # If the user hasn't bought the product, show an error or restrict review submission
        return HttpResponse("You must purchase this product before reviewing it.")
    
    # If the user has bought the product, allow them to submit a review
    if request.method == 'POST':
        # Handle review submission logic here
        review_text = request.POST.get('review_text')
        rating = int(request.POST.get('rating'))
        
        # Create and save the review
        ProductReview.objects.create(
            product=product,
            user=request.user,
            review_text=review_text,
            rating=rating,
        )
        
        return HttpResponse("Review submitted successfully.")
    
    return render(request, 'submit_review.html', {'product': product})

def react_to_review(request, review_id, reaction_type):
    review = ProductReview.objects.get(id=review_id)
    
    # Prevent the user from reacting to their own review
    if review.user == request.user:
        return HttpResponse("You cannot like or dislike your own review.", status=403)
    
    # Ensure the reaction type is valid
    if reaction_type not in ['like', 'dislike']:
        return HttpResponse("Invalid reaction type.", status=400)
    
    # Check if the user has already reacted
    existing_reaction = ReviewReaction.objects.filter(review=review, user=request.user).first()
    
    if existing_reaction:
        # If the user has already reacted, update their reaction
        if existing_reaction.reaction_type == reaction_type:
            return HttpResponse(f"You've already {reaction_type}d this review.", status=400)
        else:
            # Remove the old reaction and update the count
            if existing_reaction.reaction_type == 'like':
                review.likes_count = F('likes_count') - 1
            else:
                review.dislikes_count = F('dislikes_count') - 1

            # Add the new reaction
            existing_reaction.reaction_type = reaction_type
            existing_reaction.save()

            # Update the review's like/dislike count
            if reaction_type == 'like':
                review.likes_count = F('likes_count') + 1
            else:
                review.dislikes_count = F('dislikes_count') + 1

    else:
        # Create a new reaction
        ReviewReaction.objects.create(review=review, user=request.user, reaction_type=reaction_type)
        
        # Update the like/dislike count
        if reaction_type == 'like':
            review.likes_count = F('likes_count') + 1
        else:
            review.dislikes_count = F('dislikes_count') + 1
    
    # Save the review object to apply the changes to the counts
    review.save()

    return HttpResponse(f"Review {reaction_type}d successfully.")

def subcategoryPage(request):
    q = request.GET.get('q') if request.GET.get('q') != None else '' 
    subcategory = SubCategory.objects.filter(subcategory_name__icontains = q)

    return render(request, 'app/subcategory.html', {'subcategories': subcategory})

def activityPage(request):
    review = ProductReview.objects.all()

    return render(request, 'app/activity.html', {'reviews': review})
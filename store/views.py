from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import SignupForm, MedicineForm
from .models import Medicine
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm




from django.shortcuts import render

def home_view(request):
    return render(request, 'home.html')




def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'signup.html', {'form': form})





def custom_login_view(request):
    form = AuthenticationForm()  # default form

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('medicine_list')
        else:
            messages.error(request, "User does not exist. Please sign up first.")

    return render(request, 'login.html', {'form': form})





from django.contrib.auth import logout
from django.shortcuts import redirect

def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def medicine_list(request):
    search_query = request.GET.get('q', '')
    medicines = Medicine.objects.filter(user=request.user)

    if search_query:
        medicines = medicines.filter(Q(name__icontains=search_query))

    paginator = Paginator(medicines.order_by('-added_time'), 1)
    page = request.GET.get('page')
    medicines = paginator.get_page(page)

    return render(request, 'medicine_list.html', {'medicines': medicines})



@login_required
def add_medicine(request):
  
    user_medicine_count = Medicine.objects.filter(user=request.user).count()

    if user_medicine_count >= 5:
        messages.error(request, "You can only add up to 5 medicines.")
        return redirect('medicine_list')  

    if request.method == "POST":
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save(commit=False)
            medicine.user = request.user  # Assign logged-in user
            medicine.save()
            messages.success(request, "Medicine added successfully!")
            return redirect('medicine_list')
    else:
        form = MedicineForm()

    return render(request, 'add_medicine.html', {"form": form})

@login_required
def edit_medicine(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            return redirect('medicine_list')
    else:
        form = MedicineForm(instance=medicine)
    return render(request, 'edit_medicine.html', {'form': form})

@login_required
def delete_medicine(request, pk):
    medicine = get_object_or_404(Medicine, pk=pk, user=request.user)

    if request.method == 'POST':
        medicine.delete()
        messages.success(request, "Medicine deleted successfully.")
        return redirect('medicine_list')

    return render(request, 'delete_medicine.html', {'medicine': medicine})
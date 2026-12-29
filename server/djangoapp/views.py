
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from .models import CarMake, CarModel
from .populate import initiate
from .restapis import get_request, analyze_review_sentiments, post_review
from urllib.parse import quote
import logging
import json

logger = logging.getLogger(__name__)


# Login user
@csrf_exempt
def login_user(request):
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']

    user = authenticate(username=username, password=password)
    response = {"userName": username}

    if user is not None:
        login(request, user)
        response = {"userName": username, "status": "Authenticated"}

    return JsonResponse(response)


# Logout user
def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})


# Register user
@csrf_exempt
def registration(request):
    data = json.loads(request.body)

    username = data['userName']
    password = data['password']
    first_name = data['firstName']
    last_name = data['lastName']
    email = data['email']

    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "Already Registered"})

    user = User.objects.create_user(
        username=username,
        password=password,
        first_name=first_name,
        last_name=last_name,
        email=email
    )

    login(request, user)

    return JsonResponse({
        "userName": username,
        "status": "Authenticated"
    })


# Get all car models and manufacturers
def get_cars(request):
    if CarMake.objects.count() == 0:
        initiate()

    car_models = CarModel.objects.select_related('car_make')

    cars = [
        {
            "CarModel": car.name,
            "CarMake": car.car_make.name
        }
        for car in car_models
    ]

    return JsonResponse({"CarModels": cars})


# Get dealerships (all or by state)
def get_dealerships(request, state="All"):
    if state == "All":
        endpoint = "/fetchDealers"
    else:
        endpoint = "/fetchDealers/" + quote(state, safe="")

    dealerships = get_request(endpoint)

    return JsonResponse({
        "status": 200,
        "dealers": dealerships
    })


# Get individual dealership details
def get_dealer_details(request, dealer_id):
    if dealer_id:
        endpoint = "/fetchDealer/" + str(dealer_id)
        dealer = get_request(endpoint)

        return JsonResponse({
            "status": 200,
            "dealer": dealer
        })

    return JsonResponse({
        "status": 400,
        "message": "Bad Request"
    })


# Get dealership reviews and analyze sentiments
def get_dealer_reviews(request, dealer_id):
    if dealer_id:
        endpoint = "/fetchReviews/dealer/" + str(dealer_id)
        reviews = get_request(endpoint)

        if reviews is None:
            return JsonResponse({
                "status": 502,
                "message": "Unable to retrieve reviews"
            }, status=502)

        for review_detail in reviews:
            response = analyze_review_sentiments(
                quote(str(review_detail['review']), safe='')
            )

            print(response)

            if response and 'sentiment' in response:
                review_detail['sentiment'] = response['sentiment']
            else:
                review_detail['sentiment'] = 'unknown'

        return JsonResponse({
            "status": 200,
            "reviews": reviews
        })

    return JsonResponse({
        "status": 400,
        "message": "Bad Request"
    })


# Add a dealer review
def add_review(request):
    if request.user.is_anonymous == False:
        data = json.loads(request.body)

        try:
            response = post_review(data)
            print(response)

            return JsonResponse({
                "status": 200,
                "message": "Review posted successfully"
            })

        except Exception as error:
            print("Error posting review:", error)

            return JsonResponse({
                "status": 401,
                "message": "Error in posting review"
            })

    else:
        return JsonResponse({
            "status": 403,
            "message": "Unauthorized"
        })


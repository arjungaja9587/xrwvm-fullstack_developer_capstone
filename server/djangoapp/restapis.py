import requests
import os
from dotenv import load_dotenv

load_dotenv()

backend_url = os.getenv(
    'backend_url',
    default="http://localhost:3030"
)

sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/"
)


# Function to get data from backend
def get_request(endpoint, **kwargs):
    request_url = backend_url.rstrip('/') + '/' + endpoint.lstrip('/')

    print("GET from {} ".format(request_url))

    try:
        response = requests.get(
            request_url,
            params=kwargs,
            timeout=15
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        print("Network exception occurred:", error)
        return None

    except ValueError as error:
        print("Invalid JSON response:", error)
        return None


# Analyze review sentiments
def analyze_review_sentiments(text):
    request_url = sentiment_analyzer_url + "analyze/" + text

    try:
        response = requests.get(request_url, timeout=15)
        response.raise_for_status()
        return response.json()

    except Exception as err:
        print(f"Unexpected {err=}, {type(err)=}")
        print("Network exception occurred")
        return None


# Post review

# Post a dealer review
def post_review(data_dict):
    request_url = backend_url + "/insert_review"

    try:
        response = requests.post(
            request_url,
            json=data_dict,
            timeout=15
        )
        response.raise_for_status()
        print(response.json())
        return response.json()

    except Exception as error:
        print("Network exception occurred:", error)
        raise

# Will be implemented in the next lab step.

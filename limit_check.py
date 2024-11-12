import requests

def send_request():
    response = requests.get(
        url="https://app.scrapingbee.com/api/v1/usage",
        params={
            "api_key": "Q5TJ3KD23CC70O12NOI8TQ28GBFJZR3Z6AM7WCFY4ULMIAOSA29XNUWW26BZ4V4Z8M6ZZI349E1UJA4F",
        },

    )
    print('Response HTTP Status Code: ', response.status_code)
    print('Response HTTP Response Body: ', response.content)
send_request()
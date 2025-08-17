import requests
from bs4 import BeautifulSoup

def check_website_and_content(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, timeout=5, headers=headers)
        if response.status_code == 404:
            return 'not_exist', {}
        elif response.status_code >= 400:
            return 'error', {}
        elif response.status_code == 200:
            html = response.text.lower()
            soup = BeautifulSoup(html, 'html.parser')

            keywords = ['verify', 'login', 'password', 'urgent', 'account', 'reset', 'bank']
            suspicious_keyword_count = sum(html.count(word) for word in keywords)

            password_fields = len(soup.find_all('input', {'type': 'password'}))

            content_features = {
                'suspicious_keyword_count': suspicious_keyword_count,
                'password_field_count': password_fields
            }
            return 'exists', content_features
        else:
            return 'error', {}
    except requests.exceptions.RequestException:
        # Could not connect
        return 'not_exist', {}

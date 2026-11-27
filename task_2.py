import json
import logging
import requests

# Setup simple logging with timestamps
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

API_URL = "https://jsonplaceholder.typicode.com/posts"

# Fallback data used if the API fails or there is no internet
FALLBACK_DOCS = [
    {
        "doc_id": 101,
        "title": "Sample Offline Document 1",
        "content": "This fallback document is returned when the API request fails.",
        "word_count": 11
    },
    {
        "doc_id": 102,
        "title": "Sample Offline Document 2",
        "content": "Keeping a fallback ensures the pipeline keeps running smoothly.",
        "word_count": 10
    }
]


def format_post(post):
    """Convert one API post into the required dictionary structure."""
    title = post["title"].strip()
    body = post["body"].replace("\n", " ").strip()
    word_count = len(post["body"].split())

    return {
        "doc_id": post["id"],
        "title": title,
        "content": body,
        "word_count": word_count
    }


def fetch_posts(url=API_URL):
    """Fetch first 5 posts from the API, with error handling and fallback."""
    logging.info(f"Sending GET request to {url}...")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raises an error for 4xx or 5xx responses

        posts = response.json()
        first_five = posts[:5]

        result = []
        for post in first_five:
            result.append(format_post(post))

        logging.info(f"Success! Fetched {len(result)} posts.")
        return result

    except requests.exceptions.Timeout:
        logging.error("The request timed out.")
    except requests.exceptions.ConnectionError:
        logging.error("Could not connect to the API (check internet or URL).")
    except requests.exceptions.HTTPError as err:
        logging.error(f"HTTP error occurred: {err}")
    except Exception as err:
        logging.error(f"An unexpected error occurred: {err}")

    logging.warning("Using fallback mock documents instead.")
    return FALLBACK_DOCS


if __name__ == "__main__":
    print("=== Normal API Fetch ===")
    docs = fetch_posts()
    print(json.dumps(docs, indent=2))

    print("\n=== Testing Fallback with Bad URL ===")
    fallback_result = fetch_posts("https://jsonplaceholder.typicode.com/does-not-exist")
    print(json.dumps(fallback_result, indent=2))
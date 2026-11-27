
import json
import os
import string
import re

STOP_WORDS = {
    "the", "is", "on", "and", "do", "i", "my", "to", "from", "or",
    "can", "how", "what", "after", "a", "an", "in", "of", "for", "with",
    "are", "be", "this", "that", "it", "many", "get"
}


def clean_tickets(tickets):
    seen_ids = set()
    cleaned_tickets = []

    for ticket in tickets:
        ticket_id = ticket.get("ticket_id")
        query = ticket.get("query")

        if not ticket_id or ticket_id in seen_ids:
            continue

        seen_ids.add(ticket_id)

        if query is None or not isinstance(query, str):
            continue

        # Remove HTML tags
        clean_query = re.sub(r"<.*?>", " ", query)

        # Remove extra spaces
        clean_query = " ".join(clean_query.split())

        if clean_query == "":
            continue

        new_ticket = {
            "ticket_id": ticket_id,
            "category": ticket.get("category"),
            "status": ticket.get("status"),
            "cleaned_query": clean_query
        }

        cleaned_tickets.append(new_ticket)

    return cleaned_tickets


def preprocess_text(text):
    text = text.lower()

    no_punct = ""

    for char in text:
        if char in string.punctuation:
            no_punct += " "
        else:
            no_punct += char

    words = no_punct.split()

    tokens = []

    for word in words:
        if word not in STOP_WORDS:
            tokens.append(word)

    return tokens


def analyze_tickets(cleaned_tickets, output_file):
    category_counts = {}
    word_counts = {}

    for ticket in cleaned_tickets:
        category = ticket["category"]

        if category in category_counts:
            category_counts[category] += 1
        else:
            category_counts[category] = 1

        tokens = preprocess_text(ticket["cleaned_query"])
        ticket["tokens"] = tokens

        for word in tokens:
            if word in word_counts:
                word_counts[word] += 1
            else:
                word_counts[word] = 1

    print("Valid tickets per category:")
    print(category_counts)

    sorted_words = sorted(
        word_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )

    print("\nTop 5 most frequent keywords:")
    print(sorted_words[:5])

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(cleaned_tickets, f, indent=4)

    print(f"\nSaved cleaned tickets to {output_file}")


def main():
    input_file = "data/support_tickets.json"
    output_file = "data/cleaned_tickets.json"

    with open(input_file, "r", encoding="utf-8") as f:
        tickets = json.load(f)

    cleaned = clean_tickets(tickets)
    analyze_tickets(cleaned, output_file)


if __name__ == "__main__":
    main()

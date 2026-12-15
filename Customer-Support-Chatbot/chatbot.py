import json
import re
import os
from difflib import SequenceMatcher


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAQ_FILE = os.path.join(BASE_DIR, "sample_faq.json")
EXIT_COMMANDS = ["bye", "goodbye", "exit", "quit", "stop"]
THANKS_WORDS = ["thanks", "thank you", "thx"]
MATCH_THRESHOLD = 0.35

def load_faq_data():
    try:
        with open(FAQ_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("JSON root must be an object.")

        greetings = data.get("greetings", [])
        faqs = data.get("faqs", [])

        if not isinstance(greetings, list):
            raise ValueError("'greetings' must be a list.")

        if not isinstance(faqs, list):
            raise ValueError("'faqs' must be a list.")

        valid_faqs = []

        for faq in faqs:
            if not isinstance(faq, dict):
                continue

            question = faq.get("question")
            answer = faq.get("answer")

            if isinstance(question, str) and isinstance(answer, str):
                valid_faqs.append({
                    "question": question,
                    "answer": answer
                })

        greetings = [
            greeting.strip().lower()
            for greeting in greetings
            if isinstance(greeting, str) and greeting.strip()
        ]

        print("\nFAQ database loaded successfully!")
        print(f"Total FAQs: {len(valid_faqs)}")
        return greetings, valid_faqs

    except FileNotFoundError:
        print("\nError: sample_faq.json file not found!")
        return [], []

    except (json.JSONDecodeError, ValueError, OSError) as error:
        print(f"\nError loading FAQ file: {error}")
        return [], []

def normalize_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def detect_greeting(message, greetings):
    message = normalize_text(message)
    for greeting in greetings:
        greeting = normalize_text(greeting)
        pattern = r"\b" + re.escape(greeting) + r"\b"

        if re.search(pattern, message):
            return True
    return False

def detect_exit(message):
    message = normalize_text(message)

    for command in EXIT_COMMANDS:
        if message == command:
            return True
    return False

def detect_thanks(message):
    message = normalize_text(message)
    patterns = [
        r"\bthanks\b",
        r"\bthank you\b",
        r"\bthx\b"
    ]

    return any(
        re.search(pattern, message)
        for pattern in patterns
    )

def extract_keywords(text):
    text = normalize_text(text)

    stop_words = {
        "what", "are", "is", "the", "a", "an",
        "how", "do", "i", "my", "me", "you",
        "your", "can", "could", "would", "will",
        "when", "where", "please", "to", "of",
        "for", "and", "in", "on", "does", "be",
        "have", "has", "about", "tell"
    }

    words = text.split()
    keywords = [
        word for word in words
        if word not in stop_words
    ]
    return keywords

def calculate_similarity(user_question, faq_question):
    user_keywords = set(extract_keywords(user_question))
    faq_keywords = set(extract_keywords(faq_question))

    if not user_keywords or not faq_keywords:
        return 0

    common_words = user_keywords.intersection(faq_keywords)
    keyword_score = (
        len(common_words) / len(user_keywords.union(faq_keywords))
    )

    text_score = SequenceMatcher(
        None,
        normalize_text(user_question),
        normalize_text(faq_question)
    ).ratio()

    final_score = (keyword_score * 0.7) + (text_score * 0.3)
    return final_score

def find_best_faq(message, faqs):
    best_match = None
    best_score = 0

    for faq in faqs:
        question = faq["question"]
        score = calculate_similarity(message, question)

        if score > best_score:
            best_score = score
            best_match = faq

    if best_score >= MATCH_THRESHOLD:
        return best_match, best_score

    return None, best_score

def find_multiple_faqs(message, faqs):
    detected_faqs = []
    parts = re.split(
        r"\b(?:and|also|plus)\b|[?;]",
        message,
        flags=re.IGNORECASE
    )

    for part in parts:
        part = part.strip()

        if not part:
            continue
        faq, score = find_best_faq(part, faqs)

        if faq and faq not in detected_faqs:
            detected_faqs.append(faq)

    if not detected_faqs:
        faq, score = find_best_faq(message, faqs)

        if faq:
            detected_faqs.append(faq)
    return detected_faqs

def generate_response(message, greetings, faqs):
    message = normalize_text(message)

    if not message:
        return "Please enter a valid message."

    if detect_greeting(message, greetings):
        return (
            "Hello! Welcome to Customer Support.\n"
            "How can I help you today?"
        )

    if detect_thanks(message):
        return (
            "You're welcome!\n"
            "I'm happy to help. Let me know if you "
            "have any other questions."
        )

    matched_faqs = find_multiple_faqs(message, faqs)
    if matched_faqs:
        responses = []

        for faq in matched_faqs:
            response = faq["answer"]
            if response not in responses:
                responses.append(response)

        return "\n\n".join(responses)

    return (
        "I'm sorry, I couldn't find an answer to your question.\n\n"
        "You can try asking about:\n"
        "- Business hours\n"
        "- Internship project submission\n"
        "- Certificate issuance\n\n"
        "You can also rephrase your question."
    )

def chatbot():
    greetings, faqs = load_faq_data()

    if not faqs:
        print("\nUnable to start chatbot.")
        print("Please check your JSON FAQ file.")
        return

    print("\n" + "=" * 55)
    print("             CUSTOMER SUPPORT BOT")
    print("=" * 55)
    print("\nBot: Hello! Welcome to Customer Support.")
    print("Bot: How can I assist you today?")
    print("\nAvailable commands:")
    print("- Type 'bye' to exit")
    print("- Type 'help' to see available topics")

    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                print("Bot: Please enter something.")
                continue

            message = normalize_text(user_input)

            if detect_exit(message):
                print("\nBot: Thank you for contacting us!")
                print("Bot: Have a great day. Goodbye!")
                break

            if message == "help":
                print("\nBot: I can help you with:")

                for faq in faqs:
                    print(f"- {faq['question']}")
                continue

            response = generate_response(
                message,
                greetings,
                faqs
            )
            print(f"\nBot: {response}")

        except KeyboardInterrupt:
            print("\n\nBot: Chat interrupted. Goodbye!")
            break

        except EOFError:
            print("\n\nBot: Chat session ended. Goodbye!")
            break

        except Exception as error:
            print(f"\nBot: An unexpected error occurred: {error}")

if __name__ == "__main__":
    chatbot()

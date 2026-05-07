import re
import random
from datetime import datetime, timezone, timedelta
import colorama
from colorama import Fore, Style

colorama.init(autoreset=True)

conversation_history = []

WEATHER_DATA = {
    "mumbai":    ("30°C", "Humid and partly cloudy"),
    "delhi":     ("38°C", "Hot and sunny"),
    "london":    ("14°C", "Rainy and overcast"),
    "new york":  ("22°C", "Clear skies"),
    "tokyo":     ("25°C", "Mild and breezy"),
    "paris":     ("18°C", "Cloudy with light showers"),
    "sydney":    ("20°C", "Sunny with a gentle breeze"),
    "dubai":     ("42°C", "Very hot and dry"),
}

NEWS_HEADLINES = [
    "Scientists discover new species in the Amazon rainforest.",
    "Global markets surge as tech stocks rally.",
    "New AI model breaks records in language understanding.",
    "Climate summit reaches landmark agreement on emissions.",
    "Space agency announces crewed mission to Mars in 2028.",
    "Renewable energy now powers 40 % of Europe's grid.",
    "Major earthquake strikes the Pacific Rim; tsunami warnings issued.",
]

CITY_OFFSETS = {
    "mumbai": 5.5,  "delhi": 5.5,   "kolkata": 5.5,
    "london": 0,    "new york": -5,  "los angeles": -8,
    "tokyo": 9,     "sydney": 10,    "paris": 1,     "dubai": 4,
    "berlin": 1,    "singapore": 8,  "cairo": 2,
}

def get_weather(city: str) -> str:
    city = city.lower().strip()
    if city in WEATHER_DATA:
        temp, desc = WEATHER_DATA[city]
        return f"Weather in {city.title()}: {temp}, {desc}."
    return f"Sorry, I don't have weather data for '{city}'. Try: mumbai, delhi, london, new york, tokyo, paris, sydney, dubai."


def get_news() -> str:
    picks = random.sample(NEWS_HEADLINES, min(3, len(NEWS_HEADLINES)))
    lines = "\n".join(f"  {i+1}. {h}" for i, h in enumerate(picks))
    return f"Today's top headlines:\n{lines}"


def get_time(city: str) -> str:
    city = city.lower().strip()
    if city in CITY_OFFSETS:
        off = timedelta(hours=CITY_OFFSETS[city])
        local_time = datetime.now(timezone(off)).strftime("%I:%M %p")
        return f"Current time in {city.title()}: {local_time}."
    return (f"Sorry, I don't have timezone info for '{city}'. "
            "Try: mumbai, london, new york, tokyo, paris, sydney, dubai.")


def save_history(path: str = "chat_history.txt") -> None:
    with open(path, "w", encoding="utf-8") as f:
        for role, msg in conversation_history:
            f.write(f"{role}: {msg}\n")
    print(Fore.YELLOW + f"[History saved to {path}]")


def load_history(path: str = "chat_history.txt") -> None:
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
        if lines:
            print(Fore.YELLOW + "── Previous conversation ──────────────")
            for line in lines:
                print(Fore.YELLOW + line.rstrip())
            print(Fore.YELLOW + "───────────────────────────────────────\n")
    except FileNotFoundError:
        pass


def get_response(user_input: str) -> str:
    text = user_input.lower().strip()

    if re.search(r"\b(hi|hello|hey|howdy|hiya)\b", text):
        return Fore.GREEN + "Hello! How can I help you today? (Type 'help' for options.)"

    if re.search(r"\b(bye|goodbye|exit|quit|see you)\b", text):
        save_history()
        return Fore.GREEN + "Goodbye! Chat history saved. See you next time! 👋"

    m = re.search(r"weather\s+(?:in\s+|for\s+)?([a-z ]+?)(?:\?|$)", text)
    if m:
        return Fore.CYAN + get_weather(m.group(1))

    m = re.search(r"time\s+(?:in\s+|at\s+)?([a-z ]+?)(?:\?|$)", text)
    if m:
        return Fore.CYAN + get_time(m.group(1))

    if re.search(r"\b(news|headlines|latest|updates)\b", text):
        return Fore.CYAN + get_news()

    if re.search(r"\b(your name|who are you|what are you)\b", text):
        return Fore.GREEN + "I'm a rule-based chatbot built in Python! Ask me about weather, news, or city times."

    if re.search(r"\bhow are you\b", text):
        return Fore.GREEN + "I'm just a program, but everything is running smoothly. How about you?"

    if re.search(r"\b(i('m| am) (fine|good|great|okay|ok|doing well))\b", text):
        return Fore.GREEN + "That's great to hear!"

    if re.search(r"\b(thanks|thank you|thx|cheers)\b", text):
        return Fore.GREEN + "You're welcome! 😊"

    if re.search(r"\bhistory\b", text):
        if not conversation_history:
            return Fore.YELLOW + "No conversation history yet in this session."
        lines = [f"  {r}: {m}" for r, m in conversation_history]
        return Fore.YELLOW + "Session history:\n" + "\n".join(lines)

    if re.search(r"\bhelp\b", text):
        return Fore.YELLOW + (
            "Here's what I can do:\n"
            "  • weather in <city>    — simulated weather report\n"
            "  • time in <city>       — local time\n"
            "  • news / headlines     — top news stories\n"
            "  • history              — show this session's chat\n"
            "  • bye                  — save history & exit\n"
            "\nCities supported for weather: Mumbai, Delhi, London, New York, Tokyo, Paris, Sydney, Dubai\n"
            "Cities supported for time:    Mumbai, Delhi, London, New York, Tokyo, Paris, Sydney, Dubai, Berlin, Singapore, Cairo"
        )

    return Fore.RED + "I'm not sure how to help with that. Type 'help' to see what I can do."


def main() -> None:
    print(Fore.MAGENTA + Style.BRIGHT + "╔══════════════════════════╗")
    print(Fore.MAGENTA + Style.BRIGHT + "║   Python Chatbot v2.0    ║")
    print(Fore.MAGENTA + Style.BRIGHT + "╚══════════════════════════╝")
    print(Fore.MAGENTA + "Type 'help' for commands, 'bye' to exit.\n")

    load_history()

    while True:
        try:
            user_input = input(Fore.WHITE + Style.BRIGHT + "You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            save_history()
            break

        if not user_input:
            continue

        conversation_history.append(("You", user_input))

        response = get_response(user_input)
        print(f"Bot: {response}")

        plain = re.sub(r"\x1b\[[0-9;]*m", "", response)
        conversation_history.append(("Bot", plain))

        if re.search(r"\b(bye|goodbye|exit|quit|see you)\b", user_input.lower()):
            break


if __name__ == "__main__":
    main()
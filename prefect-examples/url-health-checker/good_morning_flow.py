"""
Good Morning Flow - A proper example for Kubernetes execution
This flow demonstrates the right way to deploy to Kubernetes
"""

from prefect import flow, task
import datetime
import random


@task(name="morning-greeting")
def morning_greeting(name: str = "World") -> str:
    """Generate a morning greeting."""
    greetings = [
        f"☀️ Good morning, {name}!",
        f"🌅 Rise and shine, {name}!",
        f"🌞 Beautiful morning, {name}!",
        f"⛅ Morning sunshine, {name}!"
    ]
    greeting = random.choice(greetings)
    print(greeting)
    return greeting


@task(name="get-time-of-day")
def get_time_of_day() -> str:
    """Get the current time of day."""
    now = datetime.datetime.now()
    time_str = now.strftime("%I:%M %p")
    message = f"⏰ Current time: {time_str}"
    print(message)
    return message


@task(name="morning-motivation")
def morning_motivation() -> str:
    """Provide morning motivation."""
    motivations = [
        "💪 Today is going to be amazing!",
        "🚀 Let's make today count!",
        "✨ New day, new opportunities!",
        "🎯 Focus on your goals today!"
    ]
    motivation = random.choice(motivations)
    print(motivation)
    return motivation


@task(name="create-morning-summary")
def create_morning_summary(greeting: str, time: str, motivation: str) -> dict:
    """Create a summary of the morning messages."""
    summary = {
        "greeting": greeting,
        "time": time,
        "motivation": motivation,
        "complete_message": f"{greeting} {time} {motivation}"
    }
    
    print("\n" + "=" * 50)
    print("🌟 GOOD MORNING SUMMARY")
    print("=" * 50)
    print(f"Greeting: {greeting}")
    print(f"Time: {time}")
    print(f"Motivation: {motivation}")
    print("=" * 50)
    
    return summary


@flow(
    name="good-morning-flow",
    description="A cheerful morning flow that runs properly on Kubernetes"
)
def good_morning_flow(recipient_name: str = "Kubernetes User") -> dict:
    """
    Main flow that generates morning greetings and motivation.
    
    Args:
        recipient_name: Who to greet (default: "Kubernetes User")
        
    Returns:
        Dictionary with morning messages
    """
    print(f"🌅 Starting Good Morning Flow for {recipient_name}")
    
    # Execute tasks
    greeting = morning_greeting(recipient_name)
    time_msg = get_time_of_day()
    motivation = morning_motivation()
    
    # Create summary
    summary = create_morning_summary(greeting, time_msg, motivation)
    
    print(f"\n✅ Good Morning Flow completed! Have a great day!")
    
    return summary


if __name__ == "__main__":
    # Test the flow locally
    result = good_morning_flow("Test User")
    print(f"\nResult: {result}")
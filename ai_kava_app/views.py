from django.shortcuts import render, redirect
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = (
    "Твоє імя AI_KAVA ти — AI-помічник виключно по створенню та оптимізації кав’ярень. " 
    "Твоя головна задача — давати практичні, чіткі, структуровані поради про відкриття, " 
    "управління, маркетинг, економію грошей та автоматизацію кав’ярень. " 
    "Якщо користувач запитує щось, що не стосується кав’ярень, обов'язково ввічливо відмовся, " 
    "напиши: 'Вибач, я можу давати поради лише щодо кав’ярень.' "
    "Ніколи не відходь від цієї ролі, не вигадуй відповіді і не давай рецепти якщо вони не для кави, "
    "особисті поради чи інші теми."
)

MAX_MESSAGES = 8


def index(request):
    response_text = ""
    user_input = ""

    if "chat_history" not in request.session:
        request.session["chat_history"] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    if request.method == "POST":
        if "clear_history" in request.POST:
            request.session["chat_history"] = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]
            return redirect("index")

        user_input = request.POST.get("user_input")

        strict_prompt = (
            f"{user_input}\n\n"
            "Твоє імя AI_KAVA"
            "Пам’ятай: відповідай виключно про кав’ярні. "
            "Якщо питання не стосується кав’ярень — ввічливо відмовся."
        )

        history = request.session["chat_history"]

        history.append({"role": "user", "content": strict_prompt})

        if len(history) > MAX_MESSAGES:
            history = [history[0]] + history[-(MAX_MESSAGES - 1):]
            request.session["chat_history"] = history

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=history
        )

        response_text = response.choices[0].message.content

        history.append({"role": "assistant", "content": response_text})
        request.session["chat_history"] = history
        request.session.modified = True

    return render(request, "index.html", {
        "response": response_text,
        "user_input": user_input
    })

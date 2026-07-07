from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse, HttpResponse

import json

from groq import Groq
from django.conf import settings

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# ----------------------------------------------------
# GROQ CLIENT
# ----------------------------------------------------

client = Groq(
    api_key=settings.GROQ_API_KEY
)

# ----------------------------------------------------
# HOME PAGE
# ----------------------------------------------------

@ensure_csrf_cookie
def home(request):
    return render(request, "index.html")


# ----------------------------------------------------
# GENERATE ICE BREAKER
# ----------------------------------------------------

def generate_icebreaker(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Invalid Request"
        })

    try:

        data = json.loads(request.body)

        event = data.get("event", "").strip()

        if not event:
            return JsonResponse({
                "success": False,
                "message": "Please enter an event."
            })

        prompt = f"""
You are an expert workshop facilitator.

The event is:

{event}

Generate ONLY these sections.

Fun Questions
Activities
Team Games

Return ONLY JSON.

Format:

{{
    "questions":[
        "...",
        "...",
        "...",
        "...",
        "..."
    ],
    "activities":[
        "...",
        "...",
        "..."
    ],
    "games":[
        "...",
        "...",
        "..."
    ]
}}

Do not return markdown.
Do not explain anything.
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.8
        )

        ai_response = response.choices[0].message.content

        result = json.loads(ai_response)

        return JsonResponse({
            "success": True,
            "questions": result.get("questions", []),
            "activities": result.get("activities", []),
            "games": result.get("games", [])
        })

    except Exception as e:

        return JsonResponse({
            "success": False,
            "message": str(e)
        })


# ----------------------------------------------------
# DOWNLOAD PDF
# ----------------------------------------------------

def download_pdf(request):

    questions = request.GET.get("questions", "")
    activities = request.GET.get("activities", "")
    games = request.GET.get("games", "")

    response = HttpResponse(content_type="application/pdf")

    response["Content-Disposition"] = (
        'attachment; filename="AI_Ice_Breaker.pdf"'
    )

    pdf = canvas.Canvas(response, pagesize=letter)

    width, height = letter

    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "AI Ice Breaker Generator")

    y -= 40

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Fun Questions")

    y -= 25

    pdf.setFont("Helvetica", 11)

    for line in questions.split("|"):
        if line.strip():
            pdf.drawString(60, y, "• " + line)
            y -= 20

    y -= 10

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Activities")

    y -= 25

    pdf.setFont("Helvetica", 11)

    for line in activities.split("|"):
        if line.strip():
            pdf.drawString(60, y, "• " + line)
            y -= 20

    y -= 10

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Team Games")

    y -= 25

    pdf.setFont("Helvetica", 11)

    for line in games.split("|"):

        if line.strip():
            pdf.drawString(60, y, "• " + line)
            y -= 20

        if y < 60:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 50

    pdf.save()

    return response
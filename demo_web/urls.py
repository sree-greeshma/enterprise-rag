from django import forms
from django.http import FileResponse
from django.shortcuts import render
from django.urls import path
from django.views.decorators.http import require_GET, require_http_methods

from pdf_retrieval import PDF_PATH, answer_question


class QuestionForm(forms.Form):
    question = forms.CharField(
        label="Question",
        max_length=300,
        widget=forms.TextInput(attrs={"placeholder": "What should I check before handover?"}),
    )


@require_http_methods(["GET", "POST"])
def ask(request):
    form = QuestionForm(request.POST if request.method == "POST" else None)
    result = None
    if request.method == "POST" and form.is_valid():
        result = answer_question(form.cleaned_data["question"])
    status = 503 if result and result["status"] == "model_error" else 200
    return render(request, "index.html", {"form": form, "result": result}, status=status)


@require_GET
def source_pdf(request):
    return FileResponse(PDF_PATH.open("rb"), content_type="application/pdf")


urlpatterns = [
    path("", ask, name="ask"),
    path("source/", source_pdf, name="source_pdf"),
]

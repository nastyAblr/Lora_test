from django import forms
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet
from django.forms import inlineformset_factory

from .models import Question, Choice


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ["language", "suite", "order", "cefr_level", "text_ru", "text_fr", "text_en"]
        widgets = {
            "text_ru": forms.Textarea(attrs={"rows": 3}),
            "text_fr": forms.Textarea(attrs={"rows": 3}),
            "text_en": forms.Textarea(attrs={"rows": 3}),
        }

    # Чтобы в админ-редакторе поле языка выбиралось явно,
    # а не чтобы пользователь случайно оставил пустое значение.
    def clean_language(self):
        language = self.cleaned_data.get("language")
        if language not in {c[0] for c in Question.LANGUAGE_CHOICES}:
            raise ValidationError("Некорректный язык.")
        return language


class ChoiceForm(forms.ModelForm):
    class Meta:
        model = Choice
        fields = ["sort_order", "text_ru", "text_fr", "text_en", "is_correct", "tags"]
        widgets = {
            "text_ru": forms.Textarea(attrs={"rows": 2}),
            "text_fr": forms.Textarea(attrs={"rows": 2}),
            "text_en": forms.Textarea(attrs={"rows": 2}),
        }


class BaseChoiceInlineFormSet(BaseInlineFormSet):
    """
    Требования к вариантам:
    - пользователь задаёт 2..5 вариантов (пустые формы не считаем)
    - ровно один вариант должен быть помечен как правильный
    """

    def clean(self):
        super().clean()

        if any(self.errors):
            return

        active_forms = []
        correct_count = 0
        required_count = getattr(self, "required_count", None)

        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue

            if form.cleaned_data.get("DELETE", False):
                continue

            text = (form.cleaned_data.get("text_ru") or "").strip()
            # Пустые формы не считаем "активными" вариантами
            if not text and not form.cleaned_data.get("is_correct", False):
                continue

            active_forms.append(form)
            if form.cleaned_data.get("is_correct", False):
                correct_count += 1

        if required_count is not None:
            if len(active_forms) != required_count:
                raise ValidationError(f"Нужно заполнить ровно {required_count} вариантов ответа.")
        else:
            if len(active_forms) < 2:
                raise ValidationError("Нужно добавить минимум 2 варианта ответа.")
            if len(active_forms) > 5:
                raise ValidationError("Нужно добавить максимум 5 вариантов ответа.")

        if correct_count != 1:
            raise ValidationError("Нужно отметить ровно один правильный вариант ответа.")


ChoiceInlineFormSet = inlineformset_factory(
    Question,
    Choice,
    form=ChoiceForm,
    formset=BaseChoiceInlineFormSet,
    extra=5,      # чтобы можно было выбирать 2..5
    can_delete=True,
    min_num=0,
    max_num=5,
)


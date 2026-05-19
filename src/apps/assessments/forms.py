import datetime

from django import forms

DEFAULT_CHILD_AGE_YEARS = 4


class ChildHeaderForm(forms.Form):
    name = forms.CharField(max_length=200, required=False)
    birthday = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    diagnosis_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, **kwargs)
        today = datetime.datetime.now(tz=datetime.UTC).date()
        self.fields["diagnosis_date"].initial = today.isoformat()
        self.fields["birthday"].initial = today.replace(
            year=today.year - DEFAULT_CHILD_AGE_YEARS
        ).isoformat()


class AgeDatesForm(forms.Form):
    birthday = forms.DateField()
    diagnosis_date = forms.DateField()

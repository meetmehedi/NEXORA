"""Forms for newsletter subscription."""

from django import forms


class NewsletterForm(forms.Form):
    """Newsletter signup form with honeypot spam trap."""

    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(
            attrs={
                "placeholder": "you@organization.org",
                "autocomplete": "email",
                "required": True,
            }
        ),
    )
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}),
    )

    def clean_website(self) -> str:
        value = self.cleaned_data.get("website", "")
        if value:
            raise forms.ValidationError("Bot submission detected.")
        return value

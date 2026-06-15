from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=255)
    email = forms.EmailField()
    phone = forms.CharField(max_length=30)
    shipping_address = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}))

    payment_method = forms.ChoiceField(
        choices=[
            ("cash", "Cash on delivery"),
            ("card", "Card payment mock"),
        ]
    )
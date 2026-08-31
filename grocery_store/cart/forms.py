from django import forms

BASIC_WEIGHT_CHOICES = [
    ('0.1', '100 g'),
    ('0.25', '250 g'),
    ('0.5', '500 g'),
    ('0.75', '750 g'),
    ('1.0', '1 kg'),
]

class CartAddForm(forms.Form):
    basic_weight = forms.ChoiceField(
        choices=BASIC_WEIGHT_CHOICES,
        required=False,
        label="Choose from preset weights"
    )
    custom_weight = forms.DecimalField(
        min_value=0.1,
        max_digits=5,
        decimal_places=2,
        required=False,
        label="Or enter custom weight (in kg)"
    )

    def clean(self):
        cleaned_data = super().clean()
        basic = cleaned_data.get('basic_weight')
        custom = cleaned_data.get('custom_weight')

        if not basic and not custom:
            raise forms.ValidationError("Please select a basic weight or enter a custom weight.")

        if basic and custom:
            raise forms.ValidationError("Please use only one weight option.")

        return cleaned_data
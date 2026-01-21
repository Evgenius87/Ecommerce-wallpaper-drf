# from django import forms
# from django.utils.translation import gettext_lazy as _
# from api.v1.interiors.admin.admin import MultipleFileField
# from api.v1.interiors.models.models import Interiors


# class BulkImageUploadForm(forms.Form):
#     """
#     Form for uploading multiple images and selecting a interiors.
#     """
#     category = forms.ModelChoiceField(
#         queryset=Interiors.objects.all(),
#         label=_("Interiors")
#     )
#     images = MultipleFileField(
#         label=_("Interiors")
#     )
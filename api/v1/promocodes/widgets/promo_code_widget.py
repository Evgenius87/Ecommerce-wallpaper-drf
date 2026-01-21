from django.forms import widgets
from django.utils.safestring import mark_safe
from django.templatetags.static import static


class PromoCodeWidget(widgets.TextInput):
    class Media:
        js = [static('js/promo_code_generator.js')]
        css = {'all': [static('css/promo_code_styles.css')]}

    def render(self, name, value, attrs=None, renderer=None):
        input_field = super().render(name, value, attrs, renderer)

        button = """
        <button type="button" id="generate-promo-code-btn" class="promo-code-button">
            Generate Promo Code
        </button>
        """
        
        container = f"""
        <div class="promo-code-container">
            {input_field}
            {button}
        </div>
        """

        return mark_safe(container)

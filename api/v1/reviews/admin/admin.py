from django.contrib import admin
from django import forms
from django.contrib.admin import SimpleListFilter
from api.v1.reviews.models.models import ReviewEntry


# 🔹 Admin form — робить name, email, rating необов'язковими
class ReviewEntryAdminForm(forms.ModelForm):
    class Meta:
        model = ReviewEntry
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].required = False
        self.fields["email"].required = False
        self.fields["rating"].required = False


# 🔹 Inline відповіді (children) під кожним відгуком
class ReviewReplyInline(admin.TabularInline):
    model = ReviewEntry
    fk_name = "parent"
    extra = 0
    verbose_name = "Reply"
    verbose_name_plural = "Replies"
    fields = ("message", "is_company_reply", "moderation_status", "created_at")
    readonly_fields = ("created_at",)
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False  


# 🔹 Фільтр "Has Replies"
class HasRepliesFilter(SimpleListFilter):
    title = "Has Replies"
    parameter_name = "has_replies"

    def lookups(self, request, model_admin):
        return (
            ("yes", "Has Replies"),
            ("no", "No Replies"),
        )

    def queryset(self, request, queryset):
        if self.value() == "yes":
            return queryset.filter(replies__isnull=False).distinct()
        if self.value() == "no":
            return queryset.filter(replies__isnull=True)
        return queryset


# 🔹 Основна адмін-модель
@admin.register(ReviewEntry)
class ReviewEntryAdmin(admin.ModelAdmin):
    form = ReviewEntryAdminForm
    inlines = [ReviewReplyInline]

    list_display = (
        "id", "name", "email", "city", "rating",
        "moderation_status", "is_company_reply", "parent", "reply_count", "created_at"
    )
    list_filter = (
        "moderation_status",
        "is_company_reply",
        "rating",
        "created_at",
        HasRepliesFilter,
    )
    search_fields = ("name", "email", "message", "city")
    autocomplete_fields = ("parent",)
    filter_horizontal = ("uploaded_images",)
    readonly_fields = ("created_at",)

    fieldsets = (
        (None, {
            "fields": (
                "message", "uploaded_images"
            )
        }),
        ("Optional Info", {
            "fields": (
                "name", "email", "city", "rating"
            )
        }),
        ("Meta", {
            "fields": (
                "moderation_status", "is_company_reply", "parent", "created_at"
            )
        }),
    )

    def reply_count(self, obj):
        return obj.replies.count()
    reply_count.short_description = "Replies"

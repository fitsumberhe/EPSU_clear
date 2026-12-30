from django.contrib.auth.forms import AuthenticationForm


class RoleLoginForm(AuthenticationForm):
    def clean_username(self):
        value = (self.cleaned_data.get("username") or "").strip()
        return value.lower() if value.upper().startswith("EPSU") else value

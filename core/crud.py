"""Small reusable list / add / edit views shared by the modules."""
from django.contrib import messages
from django.views.generic import CreateView, ListView, UpdateView


class TableView(ListView):
    """List page. `columns` is a list of (heading, attribute name)."""

    template_name = "list.html"
    paginate_by = 20
    title = ""
    columns = []
    add_url = edit_url = detail_url = None
    add_label = "Add new"
    search_field = None

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q and self.search_field:
            qs = qs.filter(**{f"{self.search_field}__icontains": q})
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            title=self.title, add_url=self.add_url, add_label=self.add_label,
            edit_url=self.edit_url, detail_url=self.detail_url,
            searchable=bool(self.search_field), q=self.request.GET.get("q", ""),
            headings=[h for h, _ in self.columns],
            rows=[(obj, [getattr(obj, a) for _, a in self.columns])
                  for obj in ctx["object_list"]],
        )
        return ctx


class FormMixin:
    template_name = "form.html"
    title = ""

    def get_context_data(self, **kwargs):
        return super().get_context_data(title=self.title, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, "Saved.")
        return super().form_valid(form)


class AddView(FormMixin, CreateView):
    pass


class EditView(FormMixin, UpdateView):
    pass

from django.db.models.deletion import ProtectedError
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views.generic import DeleteView, DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView


class CrudListView(ListView):
    template_name = 'crud/list.html'
    context_object_name = 'records'
    paginate_by = 20
    title = ''
    description = ''
    create_label = 'Nuevo registro'
    create_url_name = ''
    detail_url_name = ''
    update_url_name = ''
    delete_url_name = ''
    columns = ()
    search_fields = ()
    select_related_fields = ()

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.select_related_fields:
            queryset = queryset.select_related(*self.select_related_fields)
        if not queryset.ordered:
            queryset = queryset.order_by('pk')
        self.search_query = self.request.GET.get('q', '').strip()
        if self.search_query and self.search_fields:
            search = Q()
            for field in self.search_fields:
                search |= Q(**{f'{field}__icontains': self.search_query})
            queryset = queryset.filter(search)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        records = context['records']
        context.update({
            'page_title': self.title,
            'page_description': self.description,
            'create_label': self.create_label,
            'create_url': reverse(self.create_url_name),
            'columns': [label for label, _ in self.columns],
            'search_query': getattr(self, 'search_query', ''),
            'rows': [
                {
                    'cells': [
                        {
                            'value': getattr(record, field),
                            'is_boolean': isinstance(getattr(record, field), bool),
                        }
                        for _, field in self.columns
                    ],
                    'detail_url': reverse(self.detail_url_name, args=[record.pk]),
                    'update_url': reverse(self.update_url_name, args=[record.pk]),
                    'delete_url': reverse(self.delete_url_name, args=[record.pk]),
                }
                for record in records
            ],
        })
        return context


class CrudFormMixin:
    template_name = 'crud/form.html'
    title = ''
    description = ''
    list_url_name = ''

    def get_success_url(self):
        return reverse(self.list_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'page_title': self.title,
            'page_description': self.description,
            'list_url': reverse(self.list_url_name),
            'is_update': self.object is not None,
        })
        return context


class CrudCreateView(CrudFormMixin, CreateView):
    pass


class CrudUpdateView(CrudFormMixin, UpdateView):
    pass


class CrudDetailView(DetailView):
    template_name = 'crud/detail.html'
    title = ''
    description = ''
    list_url_name = ''
    update_url_name = ''
    delete_url_name = ''
    columns = ()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        record = context['object']
        context.update({
            'page_title': self.title,
            'page_description': self.description,
            'list_url': reverse(self.list_url_name),
            'update_url': reverse(self.update_url_name, args=[record.pk]),
            'delete_url': reverse(self.delete_url_name, args=[record.pk]),
            'details': [
                (label, getattr(record, field))
                for label, field in self.columns
            ],
        })
        return context


class ProtectedDeleteView(DeleteView):
    template_name = 'crud/confirm_delete.html'
    title = ''
    description = ''
    list_url_name = ''

    def get_success_url(self):
        return reverse(self.list_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'page_title': self.title,
            'page_description': self.description,
            'list_url': reverse(self.list_url_name),
            'blocked_message': getattr(self, 'blocked_message', ''),
        })
        return context

    def form_valid(self, form):
        self.object = self.get_object()
        try:
            self.object.delete()
        except ProtectedError:
            self.blocked_message = (
                'No se puede eliminar este registro porque otros registros '
                'dependen de él. Elimina o reasigna primero esos registros.'
            )
            return self.render_to_response(
                self.get_context_data(object=self.object),
                status=409,
            )
        return HttpResponseRedirect(self.get_success_url())

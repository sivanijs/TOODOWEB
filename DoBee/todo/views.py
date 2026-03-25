from django.shortcuts import render
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Todo
from .serializers import TodoSerializer


def index(request):
    return render(request, "todo/index.html")


class TodoViewSet(viewsets.ModelViewSet):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        completed = self.request.query_params.get("completed")
        query = self.request.query_params.get("q", "").strip()

        if completed in {"true", "false"}:
            queryset = queryset.filter(completed=(completed == "true"))
        if query:
            queryset = queryset.filter(title__icontains=query)

        return queryset

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        todo = self.get_object()
        todo.completed = not todo.completed
        todo.save(update_fields=["completed"])
        serializer = self.get_serializer(todo)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        queryset = Todo.objects.all()
        total = queryset.count()
        completed = queryset.filter(completed=True).count()
        pending = total - completed
        return Response(
            {"total": total, "completed": completed, "pending": pending},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["delete"], url_path="clear-completed")
    def clear_completed(self, request):
        deleted_count, _ = Todo.objects.filter(completed=True).delete()
        return Response({"deleted": deleted_count}, status=status.HTTP_200_OK)

"""Transactional document, folder, and resource-link writes."""

from django.db import transaction

from documents.models import Document, Folder, ResourceLink


@transaction.atomic
def create_document(**values):
    document = Document(**values)
    try:
        document.save()
    except Exception:
        if document.file and document.file.name:
            document.file.storage.delete(document.file.name)
        raise
    return document


@transaction.atomic
def delete_document(document):
    file_field = document.file
    document.delete()
    transaction.on_commit(lambda: file_field.delete(save=False))


@transaction.atomic
def create_folder(**values):
    return Folder.objects.create(**values)


@transaction.atomic
def rename_folder(folder, name):
    folder.name = name
    folder.save(update_fields=["name", "updated_at"])
    return folder


@transaction.atomic
def delete_folder(folder):
    folder.delete()


@transaction.atomic
def create_resource_link(**values):
    return ResourceLink.objects.create(**values)


@transaction.atomic
def delete_resource_link(resource_link):
    resource_link.delete()

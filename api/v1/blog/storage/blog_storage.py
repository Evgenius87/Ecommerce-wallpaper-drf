
from django.core.files.storage import Storage
from django.utils import timezone
import os
import uuid
from supabase import create_client, Client


class SummerNoteStorage(Storage):

    def _open(self, name, mode="rb"):
        raise NotImplementedError("Opening files is not supported by SummerNoteStorage")

    def _save(self, name, content):
        print(f"_save method --> content: {content}")
        original_extension = os.path.splitext(name)[1]
        new_filename = f"{uuid.uuid4()}{original_extension}"

        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_API_KEY")
        supabase_bucket = os.getenv("SUPABASE_STORAGE_BUCKET")

        supabase = create_client(supabase_url, supabase_key)

        file_content = content.read()

        response = supabase.storage.from_(supabase_bucket).upload(new_filename, file_content)

        if hasattr(response, 'path') and response.path:
            return new_filename

        raise Exception("Failed to upload file to Supabase")

    def get_public_domain(self):
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_bucket = os.getenv("SUPABASE_STORAGE_BUCKET")

        if not supabase_url or not supabase_bucket:
            raise EnvironmentError("SUPABASE_URL або SUPABASE_STORAGE_BUCKET не встановлені.")

        base_domain = supabase_url.replace("https://", "").rstrip("/")

        return f"{base_domain}/storage/v1/object/public/{supabase_bucket}"

    def url(self, name):

        if name:
            public_domain_path = self.get_public_domain()
            # Формуємо повний HTTPS-шлях до файлу
            return f"https://{public_domain_path}/{name}"
        return name

    def exists(self, name):
        return False

    def delete(self, name):
        try:
            supabase_url = os.getenv("SUPABASE_URL")
            supabase_key = os.getenv("SUPABASE_API_KEY")
            supabase_bucket = os.getenv("SUPABASE_STORAGE_BUCKET")
            supabase: Client = create_client(supabase_url, supabase_key)

            supabase.storage.from_(supabase_bucket).remove([name])
            return True
        except Exception:
            return False

    def size(self, name):
        return 0

    def listdir(self, path):
        return [], []

    def get_accessed_time(self, name):
        return timezone.now()

    def get_created_time(self, name):
        return timezone.now()

    def get_modified_time(self, name):
        return timezone.now()

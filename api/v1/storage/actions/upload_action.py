import os
import uuid

from supabase import create_client, Client


def upload_file(file):
    if file:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_API_KEY")
        supabase_bucket = os.getenv("SUPABASE_STORAGE_BUCKET")
        supabase: Client = create_client(supabase_url, supabase_key)

        original_extension = os.path.splitext(file.name)[1]
        new_filename = f"{uuid.uuid4()}{original_extension}"

        file_path = new_filename
        with file.open("rb") as f:
            supabase.storage.from_(supabase_bucket).upload(file_path, f.read())

        file_url = supabase.storage.from_(supabase_bucket).get_public_url(file_path)
    return file_url
import os
from supabase import create_client, Client


def delete_file(obj):
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_API_KEY")
    supabase_bucket = os.getenv("SUPABASE_STORAGE_BUCKET")
    supabase: Client = create_client(supabase_url, supabase_key)

    file_path = obj.url.split(f"{supabase_url}/storage/v1/object/public/{supabase_bucket}/")[-1].split("?")[0]

    try:
        supabase.storage.from_(supabase_bucket).remove([file_path])
    except Exception as e:
        print(f"Failed to delete file from Supabase: {e}")
from __future__ import annotations
from typing import Optional, Dict, Any
from supabase import create_client, Client
from core.config import settings

class SupabaseStore:
    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        self.url = url if url is not None else settings.supabase_url
        self.key = key if key is not None else settings.supabase_service_role_key
        self.client: Optional[Client] = None
        if self.url and self.key:
            self.client = create_client(self.url, self.key)

    def enabled(self) -> bool:
        return self.client is not None

    def insert_report(self, record: Dict[str, Any]) -> Optional[str]:
        if not self.enabled():
            return None
        res = self.client.table("reports").insert(record).execute()
        return res.data[0]["id"] if res.data else None

    def insert_extraction(self, record: Dict[str, Any]) -> None:
        if not self.enabled():
            return
        self.client.table("extractions").insert(record).execute()

    def insert_model_outputs(self, record: Dict[str, Any]) -> None:
        if not self.enabled():
            return
        self.client.table("model_outputs").insert(record).execute()

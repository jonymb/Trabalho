from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.errors import ServerSelectionTimeoutError, DuplicateKeyError
from pymongo import ASCENDING, DESCENDING

Document = Dict[str, Any]
Sort = Sequence[Tuple[str, int]]  # e.g., [("age", ASCENDING)]

class MongoCRUD:
    """Encapsula operações básicas de CRUD usando PyMongo."""

    def __init__(self, uri: str, db_name: str, collection_name: str, *, server_selection_timeout_ms: int = 5000):
        self.uri = uri
        self.db_name = db_name
        self.collection_name = collection_name
        self.client: Optional[MongoClient] = None
        self.collection: Optional[Collection] = None
        self.server_selection_timeout_ms = server_selection_timeout_ms

    def connect(self) -> None:
        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=self.server_selection_timeout_ms)
            # Testa a conexão
            self.client.admin.command("ping")
            db = self.client[self.db_name]
            self.collection = db[self.collection_name]
        except ServerSelectionTimeoutError as e:
            raise RuntimeError(f"Não foi possível conectar ao MongoDB: {e}") from e

    # ---------- CREATE ----------
    def create(self, data: Union[Document, Iterable[Document]]) -> List[Any]:
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")

        try:
            if isinstance(data, dict):
                result = self.collection.insert_one(data)
                return [result.inserted_id]
            else:
                result = self.collection.insert_many(list(data))
                return list(result.inserted_ids)
        except DuplicateKeyError as e:
            # Deixe a exceção propagando para que o chamador decida como tratar
            raise
        except Exception as e:
            raise RuntimeError(f"Erro ao inserir documentos: {e}") from e

    # ---------- READ ----------
    def read(
        self,
        filter: Optional[Document] = None,
        *,
        projection: Optional[Document] = None,
        sort: Optional[Sort] = None,
        limit: Optional[int] = None,
        skip: Optional[int] = None,
    ) -> Iterable[Document]:
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")
        cursor = self.collection.find(filter or {}, projection)
        if sort:
            cursor = cursor.sort(list(sort))
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return cursor

    # ---------- UPDATE ----------
    def update(self, filter: Document, update: Document, *, many: bool = False) -> Dict[str, int]:
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")
        if many:
            result = self.collection.update_many(filter, update)
        else:
            result = self.collection.update_one(filter, update)
        return {"matched": result.matched_count, "modified": result.modified_count}

    # ---------- DELETE ----------
    def delete(self, filter: Document, *, many: bool = False) -> int:
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")
        if many:
            result = self.collection.delete_many(filter)
        else:
            result = self.collection.delete_one(filter)
        return result.deleted_count

    # ---------- UTIL ----------
    def create_indexes(self) -> None:
        """Cria índices úteis para os exemplos (idempotente)."""
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")
        # Índice único por email
        self.collection.create_index([("email", ASCENDING)], unique=True, name="uniq_email")
        # Índice por idade para consultas com ordenação
        self.collection.create_index([("age", ASCENDING)], name="idx_age")

    def drop(self) -> None:
        if self.collection is None:
            raise RuntimeError("Conexão não inicializada. Chame connect().")
        self.collection.drop()

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None
            self.collection = None

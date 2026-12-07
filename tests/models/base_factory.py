from typing import TypeVar

from pymongo import MongoClient

ModelT = TypeVar("ModelT")


class BaseFactory[ModelT]:
    collection_name: str
    model: type[ModelT]

    def __init__(self, db_url: str):
        self._client = MongoClient(db_url)
        self._collection = self._client.get_default_database()[self.collection_name]
        self._created_ids = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self._created_ids:
            self._collection.delete_many({"_id": {"$in": self._created_ids}})
            self._created_ids.clear()
        self._client.close()

    def create(self, **kwargs) -> ModelT:
        obj = self.model(**kwargs)
        result = self._collection.insert_one(obj.to_json())
        self._created_ids.append(result.inserted_id)
        return obj

    def create_x(self, x: int, **kwargs) -> list[ModelT]:
        return [self.create(**kwargs) for _ in range(x)]

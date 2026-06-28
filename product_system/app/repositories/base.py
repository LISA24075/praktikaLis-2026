from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any


class ProductRepository(ABC):
    @abstractmethod
    def create_product(self, data: Dict[str, Any]) -> int:
        pass

    @abstractmethod
    def get_product(self, product_id: int, version: Optional[int] = None) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_all_products(self, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def update_product(self, product_id: int, data: Dict[str, Any]) -> int:
        pass

    @abstractmethod
    def delete_product(self, product_id: int) -> bool:
        pass

    @abstractmethod
    def get_versions(self, product_id: int) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_all_categories(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def create_category(self, data: Dict[str, Any]) -> int:
        pass
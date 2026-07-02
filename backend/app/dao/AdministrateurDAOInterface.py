from abc import ABC, abstractmethod

class AdministrateurDAOInterface(ABC):

    @abstractmethod
    def create(self, administrateur):
        pass

    @abstractmethod
    def get_admin_by_id(self, admin_id):
        pass

    @abstractmethod
    def get_admin_by_user_id(self, user_id):
        pass

    @abstractmethod
    def update(self, administrateur):
        pass

    @abstractmethod
    def delete(self, admin_id):
        pass
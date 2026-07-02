from abc import ABC, abstractmethod


class AgentDAOInterface(ABC):

    @abstractmethod
    def create(self, agent):
        pass

    @abstractmethod
    def get_agent_by_id(self, agent_id):
        pass

    @abstractmethod
    def get_agent_by_user_id(self, user_id):
        pass

    @abstractmethod
    def get_all_agents(self, service_id=None):
        pass

    @abstractmethod
    def update(self, agent):
        pass

    @abstractmethod
    def delete(self, agent_id):
        pass
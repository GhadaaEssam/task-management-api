from abc import ABC, abstractmethod

class TaskRepository(ABC):
    """
    TaskRepository is an abstract base class that defines the interface for a task repository.
    """

    @abstractmethod
    def initialize_database(self): ...

    @abstractmethod
    def insert_task(self, title: str, done:bool =False)-> int: ...
        
    @abstractmethod
    def get_all_tasks(self) -> list[dict]: ...

    @abstractmethod
    def get_task_by_id(self, task_id: int) -> dict | None: ...

    @abstractmethod
    def alter_task(self, task_id: int, title: str | None = None, done: bool | None = None): ...

    @abstractmethod
    def remove_task(self, task_id: int): ...

    @abstractmethod
    def get_filtered_tasks(self, title: str | None, done: bool | None = None) -> list[dict]: ...

    @abstractmethod
    def get_statistics(self) -> dict: ...


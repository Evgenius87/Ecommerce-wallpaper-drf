from api.v1.orders.services.service_design import OrderEventManager, EmailNotificationObserver


class OrderEventManagerSingleton:
    _instance = None
    _manager = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._manager = OrderEventManager()
            cls._manager.attach(EmailNotificationObserver())
        return cls._instance

    @property
    def manager(self) -> OrderEventManager:
        return self._manager


def get_order_event_manager():
    return OrderEventManagerSingleton()

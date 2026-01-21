from abc import ABC, abstractmethod

from api.v1.orders.models.models import Order
from api.v1.mailing.services.mailing_services import get_email_handler
from api.v1.mailing.services.email_content import EmailContentMaker


class OrderSubject(ABC):

    @abstractmethod
    def attach(self, observer) -> None:
        pass

    @abstractmethod
    def detach(self, observer) -> None:
        pass

    @abstractmethod
    def notify(self, order, request, **kwargs) -> None:
        pass


class OrderObserver(ABC):

    @abstractmethod
    def update(self, subject: OrderSubject, order: Order, request) -> None:
        pass


class OrderEventManager(OrderSubject):

    _observers: list[OrderObserver] = []

    def attach(self, observer: OrderObserver) -> None:
        self._observers.append(observer)

    def detach(self, observer) -> None:
        self._observers.remove(observer)

    def notify(self, order: Order, request, **kwargs) -> None:
        for observer in self._observers:
            observer.update(self, order=order, request=request, **kwargs)


class EmailNotificationObserver(OrderObserver):

    email_content_maker = EmailContentMaker
    
    def __init__(self,):
        self.email_handler = get_email_handler()

    def update(self, subject: OrderSubject, order: Order, request, **kwargs) -> None:
        email_content = self.email_content_maker(order=order, request=request).get_content_for_sending()
        self.email_handler.smtp_send_email(email_content)


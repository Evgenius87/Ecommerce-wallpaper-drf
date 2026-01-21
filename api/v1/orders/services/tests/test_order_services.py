from unittest.mock import Mock, patch, MagicMock
from rest_framework.test import APITestCase

from api.v1.orders.services.service_design import (
    OrderEventManager,
    EmailNotificationObserver,
    OrderObserver
)
from api.v1.orders.services.sending_messages import (
    OrderEventManagerSingleton,
    get_order_event_manager
)


class TestOrderEventManager(APITestCase):
    """Test suite for OrderEventManager class"""

    def setUp(self):
        """Set up test fixtures"""
        self.manager = OrderEventManager()
        self.manager._observers = []  # Clear observers
        self.observer = Mock(spec=OrderObserver)

    def test_attach_observer(self):
        """Test that observer can be attached to the manager"""
        self.manager.attach(self.observer)
        self.assertIn(self.observer, self.manager._observers)

    def test_detach_observer(self):
        """Test that observer can be detached from the manager"""
        self.manager.attach(self.observer)
        self.manager.detach(self.observer)
        self.assertNotIn(self.observer, self.manager._observers)

    def test_notify_calls_observer_update(self):
        """Test that notify calls update method on all attached observers"""
        order = Mock()
        request = Mock()

        self.manager.attach(self.observer)
        self.manager.notify(order, request)

        self.observer.update.assert_called_once_with(
            self.manager,
            order=order,
            request=request
        )

    def test_notify_multiple_observers(self):
        """Test that notify calls update on multiple observers"""
        observer1 = Mock(spec=OrderObserver)
        observer2 = Mock(spec=OrderObserver)
        order = Mock()
        request = Mock()

        self.manager.attach(observer1)
        self.manager.attach(observer2)
        self.manager.notify(order, request)

        observer1.update.assert_called_once()
        observer2.update.assert_called_once()

    def test_notify_with_kwargs(self):
        """Test that notify passes additional kwargs to observers"""
        order = Mock()
        request = Mock()
        extra_data = {'key': 'value'}

        self.manager.attach(self.observer)
        self.manager.notify(order, request, **extra_data)

        self.observer.update.assert_called_once_with(
            self.manager,
            order=order,
            request=request,
            key='value'
        )


class TestEmailNotificationObserver(APITestCase):
    """Test suite for EmailNotificationObserver class"""

    @patch('api.v1.orders.services.service_design.get_email_handler')
    def test_email_handler_initialized(self, mock_get_email_handler):
        """Test that email handler is initialized on observer creation"""
        observer = EmailNotificationObserver()

        mock_get_email_handler.assert_called_once()
        self.assertIsNotNone(observer.email_handler)


class TestOrderEventManagerSingleton(APITestCase):
    """Test suite for OrderEventManagerSingleton class"""

    def tearDown(self):
        """Clean up singleton instance after each test"""
        OrderEventManagerSingleton._instance = None
        OrderEventManagerSingleton._manager = None

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_singleton_returns_same_instance(self, mock_observer):
        """Test that singleton returns the same instance"""
        instance1 = OrderEventManagerSingleton()
        instance2 = OrderEventManagerSingleton()

        self.assertIs(instance1, instance2)

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_singleton_has_manager(self, mock_observer):
        """Test that singleton instance has manager property"""
        instance = OrderEventManagerSingleton()

        self.assertIsNotNone(instance.manager)
        self.assertIsInstance(instance.manager, OrderEventManager)

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_singleton_manager_has_email_observer(self, mock_observer):
        """Test that singleton manager has EmailNotificationObserver attached"""
        mock_observer_instance = Mock()
        mock_observer.return_value = mock_observer_instance

        instance = OrderEventManagerSingleton()

        # Verify EmailNotificationObserver was instantiated
        mock_observer.assert_called_once()

        # Verify observer was attached to manager
        self.assertIn(mock_observer_instance, instance.manager._observers)

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_get_order_event_manager_returns_singleton(self, mock_observer):
        """Test that get_order_event_manager returns singleton instance"""
        instance1 = get_order_event_manager()
        instance2 = get_order_event_manager()

        self.assertIs(instance1, instance2)
        self.assertIsInstance(instance1, OrderEventManagerSingleton)

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_manager_property_returns_same_manager(self, mock_observer):
        """Test that manager property consistently returns the same manager"""
        instance = OrderEventManagerSingleton()
        manager1 = instance.manager
        manager2 = instance.manager

        self.assertIs(manager1, manager2)

    @patch('api.v1.orders.services.sending_messages.EmailNotificationObserver')
    def test_singleton_initializes_only_once(self, mock_observer):
        """Test that singleton initialization happens only once"""
        instance1 = OrderEventManagerSingleton()
        instance2 = OrderEventManagerSingleton()
        instance3 = OrderEventManagerSingleton()

        # EmailNotificationObserver should be called only once
        self.assertEqual(mock_observer.call_count, 1)
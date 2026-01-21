import factory


class MailingFactory(factory.Factory):
    """
    MailingFactory is a factory class for creating mock email data
    using the Factory Boy library. It generates fake email addresses
    for testing purposes. The generated objects are of type 'dict' by default.
    """
    class Meta:
        # Specify that the generated object should be a dictionary.
        model = dict

    # Use Faker to generate a random email address.
    email = factory.Faker('email')


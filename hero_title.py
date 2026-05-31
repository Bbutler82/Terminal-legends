class HeroTitle:
    """
    Represents a hero title that could be used in Terminal Legends.
    This class demonstrates a protected attribute with a property,
    getter, and setter.
    """

    def __init__(self, title):
        self._title = title

    @property
    def title(self):
        """Getter method for the protected _title attribute."""
        return self._title

    @title.setter
    def title(self, new_title):
        """Setter method for the protected _title attribute."""
        if new_title.strip() == "":
            self._title = "Unknown Hero"
        else:
            self._title = new_title

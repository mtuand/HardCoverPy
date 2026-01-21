# models/__init__.py
from .books import BookModel
from .contributions import ContributionModel
from .characters import CharacterModel
# etc.

# Resolve all forward references once at the package level
BookModel.model_rebuild()
ContributionModel.model_rebuild()
CharacterModel.model_rebuild()
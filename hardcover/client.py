from hardcover.transport import TransportLayer
from hardcover.query.queryspec import QuerySpec
from hardcover.query.builder import QueryBuilder
from hardcover.models.users import UserModel
from hardcover.models.characters import CharacterModel
from hardcover.models.book_characters import BookCharactersModel
from hardcover.models.authors import AuthorModel
from hardcover.models.contributions import ContributionModel
from hardcover.models.editions import EditionsModel
from hardcover.models.books import BookModel
from hardcover.models.user_books import UserBooksModel

class HardCoverClient:
    def __init__(self):
        self.transporter = TransportLayer()
        self.query = QueryBuilder()

        me = self.get_me()
        self.user_id = me.id

    def get_me(self):
                # --- Step 1: Build QuerySpec ---
        spec = QuerySpec(
            name="MeQuery",
            root="me",  # adjust root if needed
            entity="users",  # e.g., "user" -> "User" for validation
            fields=["id"],
            filters=None,
            limit=None,
            offset=None
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        user = UserModel.model_validate(result[spec.root][0])
        return user
    
    def get_users(self, filters=None, fields=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryUser",
            root="users",  # adjust root if needed
            entity="users",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            limit=limit,
            offset=offset
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        users = [UserModel.model_validate(r) for r in result[spec.root]]
        return users
    
    def get_books(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryBooks",
            root="books",  # adjust root if needed
            entity="books",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        books = [BookModel.model_validate(r) for r in result[spec.root]]
        return books
    
    def get_user_books(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        if ("user_id", "_eq", self.user_id) not in filters:
            filters.append(("user_id", "_eq", self.user_id))
        spec = QuerySpec(
            name="QueryUserBooks",
            root="user_books",  # adjust root if needed
            entity="user_books",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        user_books = [UserBooksModel.model_validate(r) for r in result[spec.root]]
        return user_books
    
    def get_authors(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryAuthors",
            root="authors",  # adjust root if needed
            entity="authors",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        authors = [AuthorModel.model_validate(r) for r in result[spec.root]]
        return authors
    
    def get_contributions(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryContributions",
            root="contributions",  # adjust root if needed
            entity="contributions",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        # --- Step 2: Compile query using your QueryBuilder ---
        q, v = self.query.compile(spec)
        # --- Step 3: Execute query ---
        result = self.transporter.execute(q, v)
        contributions = [ContributionModel.model_validate(r) for r in result[spec.root]]
        return contributions
    
    def get_editions(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryEditions",
            root="editions",  # adjust root if needed
            entity="editions",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )

        q, v = self.query.compile(spec)
        result = self.transporter.execute(q,v)
        editions = [EditionsModel.model_validate(r) for r in result[spec.root]]
        return editions
    
    def get_characters(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryCharacters",
            root="characters",  # adjust root if needed
            entity="characters",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        q, v = self.query.compile(spec)
        result = self.transporter.execute(q,v)
        characters = [CharacterModel.model_validate(r) for r in result[spec.root]]
        return characters
    
    def get_book_characters(self, filters=None, fields=None, order_by=None, distinct_on=None, limit=None, offset=None):
        spec = QuerySpec(
            name="QueryBookCharacters",
            root="book_characters",  # adjust root if needed
            entity="book_characters",  # e.g., "user" -> "User" for validation
            fields=fields,
            filters=filters,
            distinct_on=distinct_on,
            order_by=order_by,
            limit=limit,
            offset=offset
        )
        q, v = self.query.compile(spec)
        result = self.transporter.execute(q,v)
        book_characters = [BookCharactersModel.model_validate(r) for r in result[spec.root]]
        return book_characters
        